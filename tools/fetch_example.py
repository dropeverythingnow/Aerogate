"""Fetch the public benchmark toy data, without importing any external Python code."""
from pathlib import Path
import hashlib
import json
import tempfile
import zipfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REV = "469ec1f300f5d8464469c8657a888021d2f4e849"
URL = "https://codeload.github.com/dropeverythingnow/MIST/zip/" + REV


def main():
    folder = ROOT / "data/toy"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf8"))
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "snapshot.zip"
        urllib.request.urlretrieve(URL, archive)
        with zipfile.ZipFile(archive) as z:
            for name, info in manifest["files"].items():
                path = (folder / name).resolve()
                if not path.is_relative_to(folder.resolve()):
                    raise ValueError(name)
                data = z.read("MIST-" + REV + "/data/toy/" + name)
                if hashlib.sha256(data).hexdigest() != info["sha256"]:
                    raise ValueError(name)
                if path.exists():
                    if path.read_bytes() != data:
                        raise FileExistsError(path)
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as out:
                    out.write(data)
    print("Verified", len(manifest["files"]), "toy files.")


if __name__ == "__main__":
    main()
