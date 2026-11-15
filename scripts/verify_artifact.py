import argparse
import hashlib
from pathlib import Path

parser = argparse.ArgumentParser(
    description="Verify an exported artifact against a separately recorded SHA-256"
)
parser.add_argument("file", type=Path)
parser.add_argument("sha256")
args = parser.parse_args()
with args.file.open("rb") as handle:
    actual = hashlib.file_digest(handle, "sha256").hexdigest()
if actual != args.sha256.lower():
    raise SystemExit("MISMATCH")
print("MATCH: artifact bytes agree with the supplied digest; this does not certify report conclusions.")
