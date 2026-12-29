"""minipkg: install packages from a private and a public index, using a lockfile."""
import argparse
import hashlib
import json
import os
import shutil
import tarfile
from pathlib import Path


def load_index(folder):
    """An index is a folder with index.json: {name: {version: archive file}}."""
    path = Path(folder)
    return path, json.loads((path / "index.json").read_text())


def find(name, wanted, indexes):
    found = []
    for folder, index in indexes:
        for version, archive in index.get(name, {}).items():
            if wanted in ("*", version):
                found.append((version, folder / archive))
    if not found:
        raise SystemExit(f"{name}: no matching version")
    return max(found, key=lambda item: item[0])


def verify(archive, expected):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if not digest.startswith(expected.lower()):
        raise SystemExit(f"{archive.name}: hash mismatch")


def safe_path(root, name):
    target = os.path.normpath(os.path.join(root, name))
    if not target.startswith(str(root)):
        raise SystemExit(f"blocked path: {name}")
    return target


def extract(archive, root):
    root.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as tar:
        for member in tar:
            target = safe_path(root, member.name)
            if member.isdir():
                os.makedirs(target, exist_ok=True)
            elif member.issym():
                os.symlink(member.linkname, target)
            elif member.isfile():
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "wb") as out:
                    shutil.copyfileobj(tar.extractfile(member), out)
                os.chmod(target, member.mode)


def install(lockfile, dest, indexes):
    lock = json.loads(Path(lockfile).read_text())
    for name, entry in lock["packages"].items():
        version, archive = find(name, entry.get("version", "*"), indexes)
        verify(archive, entry.get("sha256", ""))
        extract(archive, Path(dest).resolve() / name)
        print(f"installed {name} {version}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lockfile")
    ap.add_argument("--private", required=True, help="folder of the company index")
    ap.add_argument("--public", required=True, help="folder of the public index")
    ap.add_argument("--dest", default="packages")
    args = ap.parse_args()
    install(args.lockfile, args.dest, [load_index(args.private), load_index(args.public)])
