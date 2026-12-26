"""Fetch only the 17 S06 v2 pressure files for T-3357, outside the checkout."""
import argparse
import json
import re
import sys
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import DATES, HOME, checked

HOST = "https://elsevier.digitalcommonsdata.com"
CATALOG = HOST + "/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
SOURCE = HOST + "/public-files/datasets/msvscjgtfp/files/{}/file_downloaded"


def get(url, cap):
    with urlopen(Request(url, headers={"User-Agent": "whales2human-T3357"}), timeout=300) as r:
        data = r.read(cap+1)
    if len(data) > cap:
        raise ValueError("unexpected download size")
    return data


def obtain(root):
    folder = (root / "S06").resolve()
    if folder.is_relative_to(HOME.parent):
        raise ValueError("choose a data directory outside the repository")
    lines = checked(HOME / "behaviour-labels/inputs.sha256",
                    "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f", True)
    pins = {name: h for h, name in map(str.split, lines)}
    names = [day+c+"prh10.mat" for day, (letters, *_) in DATES.items() for c in letters]
    catalog = {}
    for name in names:
        dest = folder / name
        if not dest.exists():
            if not catalog:
                catalog = {f["filename"]: f for f in json.loads(get(CATALOG, 2_000_000))}
            f = catalog[name]
            if (f["content_details"]["sha256_hash"] != pins[name]
                    or not re.fullmatch("[0-9a-f-]{36}", f["id"])):
                raise ValueError(f"{name}: catalogue mismatch")
            data = get(SOURCE.format(f["id"]), 80_000_000)
            if sha256(data).hexdigest() != pins[name]:
                raise ValueError(f"{name}: unexpected file contents")
            folder.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(data)
        checked(dest, pins[name])
        print("verified", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("D", type=Path)
    obtain(parser.parse_args().D)
