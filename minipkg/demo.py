"""Build two small indexes and a lockfile in ./demo, to try minipkg with."""
import hashlib
import io
import json
import tarfile
from pathlib import Path

ROOT = Path("demo")


def pack(index, name, version, files):
    folder = ROOT / index
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / f"{name}-{version}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        for path, text in files.items():
            info = tarfile.TarInfo(path)
            info.size = len(text)
            tar.addfile(info, io.BytesIO(text.encode()))
    table = folder / "index.json"
    data = json.loads(table.read_text()) if table.exists() else {}
    data.setdefault(name, {})[version] = archive.name
    table.write_text(json.dumps(data, indent=2))
    return hashlib.sha256(archive.read_bytes()).hexdigest()


billing = pack("private", "acme-billing", "1.4.0", {"billing.py": "RATE = 17\n"})
pack("private", "acme-ui", "2.1.0", {"ui.py": "THEME = 'pink'\n"})
pack("public", "leftpad", "1.0.0", {"leftpad.py": "def leftpad(s, n): return s.rjust(n)\n"})
(ROOT / "lock.json").write_text(json.dumps({"packages": {
    "acme-billing": {"version": "1.4.0", "sha256": billing},
    "acme-ui": {"version": "*"},
    "leftpad": {"version": "*"},
}}, indent=2))
print("python3 minipkg.py demo/lock.json --private demo/private --public demo/public")
