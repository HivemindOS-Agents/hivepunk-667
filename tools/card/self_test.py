"""Self-test: run with no arguments, no network."""
import csv
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pack


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        data = td / "rows.csv"
        readme = td / "README.md"
        with open(data, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "title", "source", "yaml_keys"])
            w.writeheader()
            for i in range(44):
                w.writerow({"id": "r%02d" % i, "title": "Card %d" % i, "source": "sample", "yaml_keys": "license,language"})
        readme.write_text("# Sample README\n", encoding="utf-8")
        manifest = pack.build_manifest(data, readme, 44, "")
        assert manifest["row_count"] == 44, manifest
        assert manifest["data_sha256"] == hashlib.sha256(data.read_bytes()).hexdigest()
        assert manifest["readme_sha256"] == hashlib.sha256(readme.read_bytes()).hexdigest()
        assert manifest["published"] is False
        mpath, apath = pack.write_artifacts(manifest, td / "out")
        assert json.loads(mpath.read_text(encoding="utf-8"))["row_count"] == 44
        artifacts = apath.read_text(encoding="utf-8")
        assert "Row count: 44" in artifacts
        assert "Live URL:" in artifacts
        # Wrong row count must be rejected.
        bad = td / "bad.csv"
        with open(bad, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["id", "title", "source", "yaml_keys"])
            w.writeheader()
            w.writerow({"id": "x", "title": "t", "source": "s", "yaml_keys": "k"})
        try:
            pack.build_manifest(bad, readme, 44, "")
            raise AssertionError("expected rejection of 1-row file")
        except ValueError:
            pass
        assert pack.main([str(data), str(readme), "--out", str(td / "out2")]) == 0
    print("SELFTEST OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
