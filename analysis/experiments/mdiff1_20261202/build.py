"""Build the two-member delta without rewriting the parent archive."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

PARENT_SHA = '2b1800da6493a085bbd5a4b37aa2529dbcb9148dce74deae80d6b0274980883e'
ORIGINAL = '- Apply the minimal necessary fix or feature directly to the source files using `edit_file` or `write_file`.'
EDIT = '''- For existing production files, use `run_command`: put all related edits in one small unified diff against the current workspace. Read the exact context first. In one command, from the repository root, save the diff as literal data in a temporary file, check it, then apply that same file only if the check passes. For example:

```sh
p=$(mktemp /tmp/mdiff1.XXXXXX) || exit 1
trap 'rm -f -- "$p"' EXIT
cat > "$p" <<'MDIFF_PATCH'
[replace this line with the complete unified diff, using a/ and b/ paths]
MDIFF_PATCH
git apply --check -- "$p" && git apply -- "$p"
```

- Include every related hunk in that diff. Do not use `--reject`, `--index`, `--cached`, `--3way`, unsafe paths, or separate writes for a group. Treat patch text as data, never shell code. Keep modifications to existing production files; do not change tests, the Git index or refs. If the check fails, no edits from that diff should be written: reread the conflict and correct the diff before retrying. Do not repeat an unchanged failed diff.
- Use `write_file` only for a genuinely new production file; never use it to overwrite an existing file.'''
MEMBERS = {'agent.yaml','configs/sampling.yaml','eval_config.yaml','prompts/system.md'}


def replace_once(data, old, new):
    if data.count(old) != 1:
        raise ValueError('expected one source anchor')
    return data.replace(old, new)


def build():
    root = Path(__file__).resolve().parents[3]
    PARENT = root / 'analysis/research/2026-12-02/mikkel_v1/parent.zip'
    DEST = root / 'analysis/deliverables/mdiff1_v1/submission.zip'
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(PARENT) as source:
        assert source.testzip() is None and set(source.namelist()) == MEMBERS and len(source.namelist()) == 4
        with ZipFile(DEST, 'x') as out:
            out.comment = source.comment
            for entry in source.infolist():
                data = source.read(entry)
                if entry.filename == 'agent.yaml':
                    data = replace_once(data, b'  - edit_file\n', b'')
                elif entry.filename == 'prompts/system.md':
                    data = replace_once(data, ORIGINAL.encode(), EDIT.encode())
                    assert b'edit_file' not in data
                out.writestr(entry, data)
    print(sha256(DEST.read_bytes()).hexdigest())


if __name__ == '__main__':
    build()
