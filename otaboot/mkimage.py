"""Build a signed image: python3 mkimage.py KEY VERSION OUT OFFSET=TEXT [OFFSET=TEXT ...]"""
import hashlib
import hmac
import os
import struct
import sys

key_path, version, out, *parts = sys.argv[1:]
if not os.path.exists(key_path):
    with open(key_path, "wb") as f:
        f.write(os.urandom(32))
key = open(key_path, "rb").read()

table, data = b"", b""
for part in parts:
    offset, text = part.split("=", 1)
    table += struct.pack("<III", int(offset, 0), len(data), len(text))
    data += text.encode()
payload = data + table
header = struct.pack("<IIIII", 0x31415446, int(version), len(payload), len(data), len(parts))
with open(out, "wb") as f:
    f.write(header + hmac.digest(key, payload, "sha256") + payload)
