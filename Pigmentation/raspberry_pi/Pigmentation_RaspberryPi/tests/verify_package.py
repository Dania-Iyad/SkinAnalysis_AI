import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def sha256_file(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:

        for block in iter(
            lambda: f.read(1024**2), b""
        ):
            h.update(block)

    return h.hexdigest()

def main():

    inventory = ROOT / "SHA256SUMS.txt"

    records = {}

    for line in inventory.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        digest, relative = line.split(maxsplit=1)

        assert relative not in records

        path = (ROOT / relative).resolve()

        assert path.is_relative_to(ROOT)

        assert path.is_file(), relative

        assert sha256_file(path) == digest, relative

        records[relative] = digest

    print("Package integrity: PASS")
    print("Files verified:", len(records))

if __name__ == "__main__":

    main()
