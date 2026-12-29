from __future__ import annotations
import ast
import hashlib
import json
import re
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/work') if Path('/work').exists() else HERE.parents[3]
PARENT_SHA256 = 'e07535bdf469e399c80f0c7d846b55fcd763186760f0ac5072aa4ee61a8277c5'
PARENT = Path('/parent/parent.zip') if Path('/parent/parent.zip').exists() else HERE.parents[2] / 'research/2026-11-20/patchsmith_parent/parent.zip'
ARCHIVE = Path('/release/submission.zip') if Path('/release/submission.zip').exists() else HERE / 'submission.zip'
SYSTEM = HERE / 'system.md'
MEMBERS = {'agent.yaml', 'configs/sampling.yaml', 'eval_config.yaml', 'prompts/system.md'}

READ = '''python - <<'PY'
import ast,hashlib,pathlib
p=pathlib.Path("PATH")
assert not p.is_absolute() and ".." not in p.parts
p=p.resolve(); assert p.is_relative_to(pathlib.Path.cwd().resolve())
with p.open(encoding="utf-8",newline="") as f: s=f.read()
h=[]
def walk(n,q=()):
 if isinstance(n,ast.ClassDef): q=q+(n.name,)
 if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
  q=q+(n.name,)
  if ".".join(q)=="QUALIFIED_SYMBOL": h.append(n)
 for x in getattr(n,"body",[]): walk(x,q)
walk(ast.parse(s))
assert len(h)==1, "symbol missing or ambiguous"
n=h[0]; lines=s.splitlines(); a=min([n.lineno-1]+[d.lineno-1 for d in n.decorator_list]); b=n.end_lineno
src="\\n".join(x.rstrip("\\r\\n") for x in lines[a:b]); print("SPAN1_SHA256="+hashlib.sha256(src.encode()).hexdigest()); print(src)
PY
'''

WRITE = '''python - <<'PY'
import ast,hashlib,os,pathlib,tempfile,textwrap
p=pathlib.Path("PATH")
assert not p.is_absolute() and ".." not in p.parts
p=p.resolve(); assert p.is_relative_to(pathlib.Path.cwd().resolve())
with p.open(encoding="utf-8",newline="") as f: s=f.read()
lines=s.splitlines(keepends=True); h=[]
def walk(n,q=()):
 if isinstance(n,ast.ClassDef): q=q+(n.name,)
 if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
  q=q+(n.name,)
  if ".".join(q)=="QUALIFIED_SYMBOL": h.append(n)
 for x in getattr(n,"body",[]): walk(x,q)
walk(ast.parse(s)); assert len(h)==1, "symbol missing or ambiguous"
n=h[0]; plain=s.splitlines(); a=min([n.lineno-1]+[d.lineno-1 for d in n.decorator_list]); b=n.end_lineno
src="\\n".join(x.rstrip("\\r\\n") for x in plain[a:b]); assert hashlib.sha256(src.encode()).hexdigest()=="EXPECTED_SHA256", "stale source"
assert n.body[0].lineno>n.lineno, "single-line suite unsupported"
i=n.body[0].lineno-1; indent=" "*n.body[0].col_offset
nl="\\r\\n" if "\\r\\n" in s else "\\n"
body=textwrap.indent(textwrap.dedent("""NEW_BODY""").strip("\\n"),indent)
replacement=[x+nl for x in body.split("\\n")]
out="".join(lines[:i]+replacement+lines[b:]); compile(out,str(p),"exec")
fd,tmp=tempfile.mkstemp(dir=p.parent); os.close(fd)
try:
 pathlib.Path(tmp).write_text(out,encoding="utf-8",newline=""); os.chmod(tmp,p.stat().st_mode); os.replace(tmp,p)
finally:
 if os.path.exists(tmp): os.unlink(tmp)
PY
'''


def fixture(ambiguous: bool = False, note_count: int = 42) -> bytes:
    doc = '\n'.join(f'        Legacy compatibility note {i:03d}: retain whitespace normalization.' for i in range(note_count))
    source = '''from functools import wraps\ndef marker(fn):\n    return fn\n\nclass Codec:\n    @staticmethod\n    @marker\n    def normalize(value):\n        """\n%s\n        """\n        return value\n\n''' % doc
    if ambiguous:
        source += '''class Codec:\n    @staticmethod\n    @marker\n    def normalize(value):\n        return value\n\n'''
    return (source + '''def untouched():\n    return "keep"\n''').encode()


def func_digest(src: bytes) -> str:
    text = src.decode()
    node = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == 'normalize')
    lines = text.splitlines()
    start = min([node.lineno - 1] + [d.lineno - 1 for d in node.decorator_list])
    body = '\n'.join(x.rstrip('\r\n') for x in lines[start:node.end_lineno])
    return hashlib.sha256(body.encode()).hexdigest()


def expected_success(initial: bytes) -> bytes:
    text = initial.decode()
    node = next(n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef) and n.name == 'normalize')
    lines = text.splitlines(keepends=True)
    start, end = node.body[0].lineno - 1, node.end_lineno
    body = '        if value is None:\n            return ""\n        return value.strip().lower()\n'
    return (''.join(lines[:start]) + body + ''.join(lines[end:])).encode()


def stale_source(initial: bytes) -> bytes:
    changed = initial.replace(b'        return value\n', b'        return value.upper()\n', 1)
    assert changed != initial
    return changed


def check_package() -> dict:
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA256
    prompt = SYSTEM.read_text(encoding='utf-8')
    with zipfile.ZipFile(PARENT) as parent, zipfile.ZipFile(ARCHIVE) as candidate:
        assert candidate.testzip() is None
        assert set(candidate.namelist()) == MEMBERS
        assert set(parent.namelist()) == MEMBERS
        files = {name: candidate.read(name) for name in MEMBERS}
        assert files['prompts/system.md'] == prompt.encode()
        for name in MEMBERS - {'prompts/system.md'}:
            assert files[name] == parent.read(name), f'parent member changed: {name}'
        # Rebuild with the parent's member metadata; deterministic bytes must match.
        with tempfile.NamedTemporaryFile(dir=HERE, suffix='.zip') as temp, zipfile.ZipFile(temp, 'w') as rebuilt:
            for info in parent.infolist():
                rebuilt.writestr(info, files[info.filename])
            rebuilt.comment = parent.comment
            rebuilt.close()
            temp.flush()
            assert Path(temp.name).read_bytes() == ARCHIVE.read_bytes(), 'ZIP is not reproducible from pinned parent metadata'
    fences = re.findall(r'```sh\n(.*?)\n```', prompt, flags=re.S)
    assert len(fences) >= 2 and fences[0] == READ.rstrip() and fences[1] == WRITE.rstrip(), 'prompt snippets differ from tested scripts'
    assert 'SHA-256 of the selected decorated function' in prompt
    assert 'Offline pinned-SDK measurement' in prompt and '2404 characters' in prompt and '239 characters saved' in prompt
    assert 'report both totals' not in prompt.lower() and 'report both' not in prompt.lower()
    compile(READ.split('\n', 1)[1].rsplit('\nPY', 1)[0], '<SPAN1 read snippet>', 'exec')
    compile(WRITE.split('\n', 1)[1].rsplit('\nPY', 1)[0], '<SPAN1 write snippet>', 'exec')
    return {'status': 'passed', 'parent_sha256': PARENT_SHA256, 'archive_sha256': hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), 'member_set': sorted(MEMBERS), 'non_prompt_members_identical_to_parent': True, 'zip_reproducible': True, 'prompt_scripts_match_tested_scripts': True}

if __name__ == '__main__':
    print(json.dumps(check_package(), sort_keys=True))
