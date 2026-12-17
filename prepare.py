"""Prepare a verified HardRPG data directory from local files."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import unicodedata
import zipfile

INI = (b"[Game]\r\nRTP=RPGVXAce\r\nLibrary=System\\RGSS301.dll\r\n"
       b"Scripts=Data\\Scripts.rvdata2\r\nTitle=BLACK SOULS\r\n")


def normalize(name):
    return unicodedata.normalize("NFC", name.replace("\\", "/"))


def folder_index(root):
    if not root.is_dir():
        raise SystemExit(f"Missing directory: {root}")
    return {normalize(p.relative_to(root).as_posix()): p
            for p in root.rglob("*") if p.is_file()}


def copy_verified(checks, index, opener, target):
    # Only the reference list controls output paths, never archive members.
    for name, expected in checks.items():
        dest = target / name
        if not dest.resolve().is_relative_to(target.resolve()):
            raise SystemExit(f"Invalid path: {name}")
        if name not in index:
            raise SystemExit(f"Missing file: {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.md5()
        with opener(index[name]) as src, dest.open("xb") as out:
            while chunk := src.read(1024 * 1024):
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != expected:
            raise SystemExit(f"Different file version or damaged file: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("patch", type=Path)
    parser.add_argument("rtp", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/hardrpg"))
    args = parser.parse_args()
    if args.out.exists() or args.out.is_symlink():
        parser.error(f"{args.out} already exists. Choose a new --out directory.")
    checks = json.loads(Path(__file__).with_name("checksums.json").read_text("utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        root = Path(tmp) / "hardrpg"
        game = root / "games" / "BLACK SOULS"
        copy_verified(checks["original"], folder_index(args.original),
                      lambda p: p.open("rb"), game)
        with zipfile.ZipFile(args.patch) as patch:
            members = {normalize(n): n for n in patch.namelist()}
            copy_verified(checks["patch"], members, patch.open, game)
        (game / "Game.ini").write_bytes(INI)
        copy_verified(checks["rtp"], folder_index(args.rtp),
                      lambda p: p.open("rb"), root / "rtp" / "RPGVXAce")
        root.rename(args.out)
    print(f"Ready to copy: {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error))
