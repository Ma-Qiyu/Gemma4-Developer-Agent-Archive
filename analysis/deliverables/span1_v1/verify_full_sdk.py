from __future__ import annotations
import asyncio
import ast
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import ClassVar
import networkx as nx
from adk_submission import compile_submission, ModelRegistry
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from swegemma.budget import EvaluationBudget, HarnessLimits
from swegemma.context import SwegemmaContext
from swegemma.sandbox.subprocess import SubprocessManager
from validate import ARCHIVE, HERE, MEMBERS, READ, WRITE, check_package, expected_success, fixture, func_digest, stale_source

MODEL = 'gemma-4-31b-it-qat-w4a16-ct'
ROOT = Path('/work')
SYSTEM_DIR = ROOT / 'unpacked'

class Scripted(BaseLlm):
    script: ClassVar[list] = []
    generated_calls: ClassVar[list] = []

    async def generate_content_async(self, request, stream=False):
        name, args = type(self).script.pop(0)
        if name == 'final':
            part = types.Part(text='Synthetic scenario complete.')
        else:
            type(self).generated_calls.append(types.FunctionCall(name=name, args=args))
            part = types.Part(function_call=types.FunctionCall(name=name, args=args))
        yield LlmResponse(content=types.Content(role='model', parts=[part]))

def git(root: Path, *args: str) -> str:
    return subprocess.run(['git', *args], cwd=root, check=True, text=True, capture_output=True).stdout

def pycheck() -> str:
    return '''python3 -B - <<'PY'
import options
assert options.Codec.normalize(None)==""
assert options.Codec.normalize(" Ab ")=="ab"
assert options.untouched()=="keep"
PY'''

def mutate_target() -> str:
    return '''python3 -B - <<'PY'
from pathlib import Path
p=Path("options.py"); s=p.read_text(encoding="utf-8")
old="        return value\\n"; new="        return value.upper()\\n"
assert s.count(old)==1
p.write_text(s.replace(old,new,1),encoding="utf-8")
PY'''

def write_call(digest: str) -> str:
    body = 'if value is None:\n    return ""\nreturn value.strip().lower()'
    return WRITE.replace('PATH', 'options.py').replace('QUALIFIED_SYMBOL', 'Codec.normalize').replace('EXPECTED_SHA256', digest).replace('NEW_BODY', body)

def serializable(value):
    if hasattr(value, 'to_json_dict'):
        return value.to_json_dict()
    if hasattr(value, 'model_dump'):
        return value.model_dump(mode='json', by_alias=True, exclude_none=True)
    raise TypeError(f'Cannot serialize SDK payload {type(value)!r}')

def serialized_chars(value) -> int:
    return len(json.dumps(serializable(value), ensure_ascii=False, separators=(',', ':')))

async def execute_case(mode: str, actions: list, initial: bytes, expected: bytes | None, should_submit: bool) -> dict:
    manager = SubprocessManager(base_dir=ROOT / 'sandboxes')
    ident = manager.start()
    ws = manager.sandboxes[ident]['workspace']
    (ws / 'options.py').write_bytes(initial)
    git(ws, 'init', '-q')
    git(ws, 'config', 'user.email', 'fixture@example.invalid')
    git(ws, 'config', 'user.name', 'Fixture')
    git(ws, 'add', 'options.py')
    git(ws, 'commit', '-qm', 'baseline')
    context = SwegemmaContext(docker_manager=manager, container_id=ident, repo='test/mock_repo', budget=EvaluationBudget(time_minutes=8, tool_calls=28, turns=80), harness=HarnessLimits(command_timeout_seconds=300, max_stdout_chars=5000))
    registry = ModelRegistry()
    registry.register(MODEL, Scripted(model=MODEL))
    agent = compile_submission(submission_dir=SYSTEM_DIR, tool_registry=context.create_tools(), model_registry=registry)
    names = [getattr(tool, 'name', getattr(tool, '__name__', '')) for tool in agent.tools]
    assert names == ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch'], names
    sessions = InMemorySessionService()
    session = await sessions.create_session(app_name='span1', user_id='fixture')
    runner = Runner(agent=agent, app_name='span1', session_service=sessions)
    Scripted.script = list(actions) + [('final', {})]
    Scripted.generated_calls = []
    calls, responses, requests = [], [], []
    async for event in runner.run_async(user_id='fixture', session_id=session.id, new_message=types.Content(role='user', parts=[types.Part(text='Repair the requested function and submit the resulting patch.')])):
        if not event.content:
            continue
        for part in event.content.parts or []:
            if part.function_call:
                calls.append(part.function_call.name)
            if part.function_response:
                responses.append((part.function_response.name, part.function_response.response, part.function_response))
    assert not Scripted.script, Scripted.script
    assert (ws / 'options.py').read_bytes() == expected if expected is not None else True
    patch = context.submitted_patch or ''
    assert context.patch_submitted == should_submit
    if should_submit:
        submitted = [item for item in responses if item[0] == 'submit_patch'][-1][1]
        assert submitted['status'] == 'ok' and submitted['files_changed'] == 1
        assert patch and 'options.py' in patch
    return {'case': mode, 'tool_calls': calls, 'tool_responses': [{'name': n, 'response': r} for n, r, _ in responses], 'patch': patch, 'workspace': str(ws), 'context': context, 'call_objects': list(Scripted.generated_calls), 'response_objects': responses}

def read_actions(source: bytes | None = None):
    return [('read_file', {'filepath': 'options.py'}), ('run_command', {'command': READ.replace('PATH', 'options.py').replace('QUALIFIED_SYMBOL', 'Codec.normalize').rstrip()})]

def target_text(source: bytes) -> str:
    text = source.decode()
    node = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == 'normalize')
    lines = text.splitlines()
    start = min([node.lineno - 1] + [d.lineno - 1 for d in node.decorator_list])
    return '\n'.join(lines[start:node.end_lineno])

def main_actions():
    source = fixture()
    token = func_digest(source)
    return read_actions(source) + [('run_command', {'command': write_call(token).rstrip()}), ('run_command', {'command': pycheck()}), ('submit_patch', {})]

def route_chars(result: dict) -> int:
    calls = sum(serialized_chars(x) for x in result['call_objects'])
    returns = sum(serialized_chars(x[2]) for x in result['response_objects'])
    return calls + returns

def native_edit_actions(source: bytes, expected: bytes) -> list:
    return [('read_file', {'filepath': 'options.py'}), ('edit_file', {'filepath': 'options.py', 'old_string': target_text(source), 'new_string': target_text(expected), 'allow_multiple': False})]

async def measure_crossover() -> dict:
    rows = []
    for count in (0, 4, 8, 16, 24, 32, 42):
        source = fixture(note_count=count)
        expected = expected_success(source)
        candidate = await execute_case(f'cost_candidate_{count}', read_actions(source) + [('run_command', {'command': write_call(func_digest(source)).rstrip()})], source, expected, False)
        baseline = await execute_case(f'cost_edit_file_{count}', native_edit_actions(source, expected), source, expected, False)
        old_chars = len(target_text(source))
        candidate_chars, baseline_chars = route_chars(candidate), route_chars(baseline)
        rows.append({'note_lines': count, 'normalized_function_chars': old_chars, 'candidate_serialized_chars': candidate_chars, 'edit_file_serialized_chars': baseline_chars, 'characters_saved': baseline_chars - candidate_chars})
    first = next((row for row in rows if row['characters_saved'] > 0), None)
    assert first is not None, rows
    cutoff = first['normalized_function_chars']
    (ROOT / 'cost_measurement.json').write_text(json.dumps({'status': 'passed', 'method': 'actual serialized google.genai FunctionCall and FunctionResponse payloads from pinned SDK wrapper calls; includes read_file sizing read in both workflows', 'real_model_calls': 0, 'crossover_chars': cutoff, 'first_profitable_profile': first, 'profiles': rows}, indent=2, sort_keys=True) + '\n')
    return {'crossover_chars': cutoff, 'first_profitable_profile': first, 'profiles': rows}

async def main():
    package = check_package()
    with zipfile.ZipFile(ARCHIVE) as archive:
        archive.extractall(SYSTEM_DIR)
    cost = await measure_crossover()
    assert f"{cost['crossover_chars']} characters" in (HERE / 'system.md').read_text(encoding='utf-8')
    source = fixture()
    expected = expected_success(source)
    success = await execute_case('long_success', main_actions(), source, expected, True)
    patch = success['patch']
    replay = ROOT / 'replay_long_success'
    replay.mkdir()
    (replay / 'options.py').write_bytes(source)
    git(replay, 'init', '-q')
    git(replay, 'config', 'user.email', 'fixture@example.invalid')
    git(replay, 'config', 'user.name', 'Fixture')
    git(replay, 'add', 'options.py')
    git(replay, 'commit', '-qm', 'baseline')
    applied = subprocess.run(['git', 'apply', '-'], cwd=replay, input=patch, text=True, capture_output=True)
    assert applied.returncode == 0, applied.stderr
    check = subprocess.run([sys.executable, '-B', '-c', 'import options; assert options.Codec.normalize(None)=="" and options.Codec.normalize(" Ab ")=="ab" and options.untouched()=="keep"'], cwd=replay, capture_output=True, text=True)
    assert check.returncode == 0, check.stderr

    stale_initial = source
    stale_after = stale_source(source)
    stale_actions = read_actions(source) + [('run_command', {'command': mutate_target()}), ('run_command', {'command': write_call(func_digest(source)).rstrip()})]
    stale = await execute_case('stale_no_write', stale_actions, stale_initial, stale_after, False)
    stale_write = [r for name, r, _ in stale['response_objects'] if name == 'run_command'][-1]
    assert stale_write['status'] == 'error' and 'stale source' in stale_write['error_message']
    ambiguous_initial = fixture(ambiguous=True)
    ambiguous = await execute_case('ambiguous_no_write', read_actions(ambiguous_initial), ambiguous_initial, ambiguous_initial, False)
    ambiguous_read = [r for name, r, _ in ambiguous['response_objects'] if name == 'run_command'][-1]
    assert ambiguous_read['status'] == 'error' and 'symbol missing or ambiguous' in ambiguous_read['error_message']

    short_initial = b'def clamp(value):\n    return value\n\ndef untouched():\n    return 7\n'
    short_final = b'def clamp(value):\n    return max(0, value)\n\ndef untouched():\n    return 7\n'
    short_actions = [('read_file', {'filepath': 'options.py'}), ('edit_file', {'filepath': 'options.py', 'old_string': '    return value', 'new_string': '    return max(0, value)', 'allow_multiple': False}), ('run_command', {'command': "python3 -B -c 'import options; assert options.clamp(-1)==0 and options.clamp(3)==3 and options.untouched()==7'"}), ('submit_patch', {})]
    short = await execute_case('short_edit_file', short_actions, short_initial, short_final, True)

    evidence = {'status': 'passed', 'sdk': 'pinned SWE-gemma source 0.2.11 + ADK installed in supplied offline image', 'parent_and_package': package, 'model': MODEL, 'tool_names': ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch'], 'limits': {'max_tool_calls': 28, 'max_time_minutes': 8, 'max_turns': 80, 'max_stdout_chars': 5000}, 'real_model_calls': 0, 'real_model_quality': 'unmeasured', 'cases': [{'case': success['case'], 'calls': success['tool_calls'], 'patch_bytes': len(patch), 'independent_replay': 'git apply plus focused behavior assertions passed', 'unrelated_code_preserved': True}, {'case': stale['case'], 'calls': stale['tool_calls'], 'stale_target_revision_rejected_without_write': True}, {'case': ambiguous['case'], 'calls': ambiguous['tool_calls'], 'duplicate_qualified_symbol_rejected_without_write': True}, {'case': short['case'], 'calls': short['tool_calls'], 'native_edit_file_fast_path': True, 'focused_behavior': 'passed'}]}
    (ROOT / 'full_sdk_validation.json').write_text(json.dumps(evidence, indent=2, sort_keys=True) + '\n')
    print(json.dumps(evidence, sort_keys=True))

asyncio.run(main())
