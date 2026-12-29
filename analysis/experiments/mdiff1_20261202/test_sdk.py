"""Networkless exact-ZIP interface test using a scripted model and real SDK tools."""
import asyncio
import json
import os
import re
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from typing import ClassVar
from zipfile import ZipFile

from adk_submission import ModelRegistry, compile_submission
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from swegemma.budget import EvaluationBudget, HarnessLimits
from swegemma.context import SwegemmaContext
from swegemma.sandbox.subprocess import SubprocessManager

from build import EDIT, MEMBERS, ORIGINAL, PARENT_SHA

MODEL = 'gemma-4-31b-it-qat-w4a16-ct'
TOOLS = ['run_command','read_file','write_file','get_status','submit_patch','get_code_neighbors','search_similar_code','get_code_subgraph']
ARCHIVE = Path('/candidate.zip')


class Scripted(BaseLlm):
    command: ClassVar[str]
    observed: ClassVar[bool] = False

    async def generate_content_async(self, request, stream=False):
        if not self.observed:
            names = [d.name for t in request.config.tools for d in t.function_declarations]
            assert set(names) == set(TOOLS) and len(names) == len(TOOLS)
            assert EDIT in request.config.system_instruction
            type(self).observed = True
            part = types.Part(function_call=types.FunctionCall(name='run_command',args={'command':self.command}))
        else:
            part = types.Part(text='Fixture finished.')
        yield LlmResponse(content=types.Content(role='model',parts=[part]))


def git(ws,*args):
    return subprocess.check_output(['git',*args],cwd=ws,stderr=subprocess.PIPE)


async def scenario(root, directory, script, conflict):
    manager = SubprocessManager(base_dir=root)
    ident = manager.start()
    try:
        ws = manager.sandboxes[ident]['workspace']
        initial = {'options.py': b'MODE = "old"\n', 'handler.py': b'MODE = "stale"\n' if conflict else b'MODE = "old"\n'}
        for name, text in initial.items():
            (ws/name).write_bytes(text)
        git(ws,'init','-q'); git(ws,'add','.')
        git(ws,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','baseline')
        head, index = git(ws,'rev-parse','HEAD'), git(ws,'ls-files','--stage')
        registry = ModelRegistry(); registry.register(MODEL,Scripted(model=MODEL))
        ctx = SwegemmaContext(docker_manager=manager,container_id=ident,repo='test/mock_repo',budget=EvaluationBudget(time_minutes=8,tool_calls=40,turns=80),harness=HarnessLimits(command_timeout_seconds=240,max_stdout_chars=5000))
        agent = compile_submission(submission_dir=directory,tool_registry=ctx.create_tools(),model_registry=registry)
        assert [getattr(t,'name',getattr(t,'__name__','')) for t in agent.tools] == TOOLS
        sessions = InMemorySessionService(); session = await sessions.create_session(app_name='mdiff',user_id='fixture',state={'problem_description':'Update both production modules in the fixture.', 'hints':''})
        runner = Runner(agent=agent,app_name='mdiff',session_service=sessions)
        Scripted.command, Scripted.observed = script, False
        responses = []
        async for event in runner.run_async(user_id='fixture',session_id=session.id,new_message=types.Content(role='user',parts=[types.Part(text='Update both production modules in the fixture.')])):
            for part in (event.content.parts if event.content else []) or []:
                if part.function_response:
                    responses.append(part.function_response.response)
        reply, = responses
        assert Scripted.observed and reply['status'] == ('error' if conflict else 'ok')
        if conflict:
            assert 'handler.py' in reply['details']['stderr'] and 'options.py' not in reply['details']['stderr']
        after = {n:(ws/n).read_bytes() for n in initial}
        assert after == (initial if conflict else dict.fromkeys(initial,b'MODE = "new"\n'))
        assert git(ws,'rev-parse','HEAD') == head and git(ws,'ls-files','--stage') == index
        assert git(ws,'status','--porcelain','--untracked-files=all').splitlines() == ([] if conflict else [b' M handler.py',b' M options.py'])
        return {'scenario':'second_hunk_conflict' if conflict else 'both_match','tool_status':reply['status'],'written_files':sum(initial[n]!=after[n] for n in initial),'index_and_head_unchanged':True}
    finally:
        manager.stop(ident)


async def main():
    assert sha256(Path('/parent.zip').read_bytes()).hexdigest() == PARENT_SHA
    with tempfile.TemporaryDirectory() as tmp, ZipFile('/parent.zip') as parent, ZipFile(ARCHIVE) as candidate:
        assert candidate.testzip() is None and parent.testzip() is None and len(candidate.namelist()) == 4 and set(candidate.namelist()) == MEMBERS
        assert {m for m in MEMBERS if parent.read(m) != candidate.read(m)} == {'agent.yaml','prompts/system.md'}
        assert candidate.read('agent.yaml') == parent.read('agent.yaml').replace(b'  - edit_file\n',b'')
        prompt = candidate.read('prompts/system.md').decode()
        assert prompt == parent.read('prompts/system.md').decode().replace(ORIGINAL,EDIT)
        script, = re.findall(r'```sh\n(.*?)\n```',EDIT,re.S)
        patch = '\n'.join(f'diff --git a/{n} b/{n}\n--- a/{n}\n+++ b/{n}\n@@ -1 +1 @@\n-MODE = "old"\n+MODE = "new"' for n in ['options.py','handler.py'])
        script = script.replace('[replace this line with the complete unified diff, using a/ and b/ paths]',patch)
        base = Path(tmp); directory = base/'submission'; candidate.extractall(directory)
        rows = [await scenario(base/f'sandbox-{i}',directory,script,i==1) for i in range(2)]
        print(json.dumps(dict(status='passed',sha256=sha256(ARCHIVE.read_bytes()).hexdigest(),tools=TOOLS,rows=rows,real_model_calls=0),sort_keys=True))


if __name__ == '__main__':
    asyncio.run(main())
