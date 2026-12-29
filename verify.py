"""Check the published experiment packages offline using the Python standard library."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
MEMBERS = {"agent.yaml", "configs/sampling.yaml", "eval_config.yaml", "prompts/system.md"}


def main():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    expected = {path: digest for digest, path in (line.split("  ", 1) for line in lines)}
    files = {p.relative_to(ROOT).as_posix(): p for p in (ROOT / "analysis").rglob("*.zip")}
    if len(expected) != 16 or len(lines) != len(expected) or files.keys() != expected.keys():
        raise SystemExit("Package inventory does not match SHA256SUMS")
    for name, path in sorted(files.items()):
        if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != expected[name]:
            raise SystemExit(f"Unexpected file or digest for {name}")
        with ZipFile(path) as archive:
            names = archive.namelist()
            if len(names) != len(MEMBERS) or set(names) != MEMBERS or archive.testzip():
                raise SystemExit(f"Invalid ZIP contents in {name}")
    print(f"Verified {len(files)} packages, each with four files.")


if __name__ == "__main__":
    main()
