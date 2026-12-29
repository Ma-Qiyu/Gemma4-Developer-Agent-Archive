from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
PARENT = ROOT / 'analysis/deliverables/eq1_v1/submission.zip'
DEST = ROOT / 'analysis/deliverables/eq5_v1/submission.zip'
PARENT_SHA = 'a3ac0b084c330f6005732a08b8dd1c14896319f1016435fe7d58730e1eb1b1ca'


def replace_once(data, old, new):
    if data.count(old) != 1:
        raise ValueError('EQ1 source anchor changed')
    return data.replace(old, new)


def build():
    if sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError('unexpected EQ1 SHA-256')
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(PARENT) as source:
        if source.testzip() is not None or len(source.namelist()) != 4:
            raise ValueError('invalid parent ZIP')
        with ZipFile(DEST, 'x') as out:
            for entry in source.infolist():
                data = source.read(entry)
                if entry.filename == 'eval_config.yaml':
                    data = replace_once(data, b'max_time_minutes: 8\n', b'max_time_minutes: 5\n')
                if entry.filename == 'prompts/system.md':
                    data = replace_once(data, b'After four elapsed minutes, continue only for a specific implementation correction or focused verification already identified; do not restart broad exploration.', b'By 3:45 elapsed (75 seconds remaining), stop all new exploration and enter the finishing steps above. Continue only for a specific implementation correction or focused verification already identified; do not restart broad exploration.')
                out.writestr(entry, data)
    print(sha256(DEST.read_bytes()).hexdigest())


if __name__ == '__main__':
    build()
