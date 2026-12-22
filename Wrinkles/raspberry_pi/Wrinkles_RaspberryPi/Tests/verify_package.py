from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]

manifest = ROOT / "SHA256SUMS.txt"

if not manifest.is_file():
    raise SystemExit("Missing package SHA256SUMS.txt")

count = 0

for line in manifest.read_text().splitlines():

    if not line.strip():
        continue

    expected, relative = line.split("  ", 1)

    path = (ROOT / relative).resolve()

    if not path.is_relative_to(ROOT):
        raise RuntimeError("Unsafe manifest path")

    h = hashlib.sha256()

    with path.open("rb") as f:

        for chunk in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            h.update(chunk)

    if h.hexdigest() != expected:
        raise RuntimeError(
            f"Checksum mismatch: {relative}"
        )

    count += 1

print(f"Package integrity: PASS ({count} files)")
