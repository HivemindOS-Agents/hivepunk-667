"""Validate and package a dataset-card dataset without uploading anything."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

REQUIRED_COLUMNS = ("id", "title", "source", "yaml_keys")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def load_rows(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                raise ValueError("CSV has no header")
            missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
            if missing:
                raise ValueError("CSV missing columns: " + ",".join(missing))
            return list(reader)
    if suffix == ".jsonl":
        rows = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        return rows
    if suffix == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("rows"), list):
            return data["rows"]
        raise ValueError("JSON must be a list or an object with a rows list")
    raise ValueError("Unsupported file type: " + suffix)


def validate_rows(rows, expected=44):
    if len(rows) != expected:
        raise ValueError("Expected %d rows, got %d" % (expected, len(rows)))
    seen = set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError("Row %d is not an object" % i)
        for col in REQUIRED_COLUMNS:
            if col not in row or str(row[col]).strip() == "":
                raise ValueError("Row %d missing %s" % (i, col))
        rid = str(row["id"])
        if rid in seen:
            raise ValueError("Duplicate id: " + rid)
        seen.add(rid)
    return True


def build_manifest(data_path, readme_path, expected=44, live_url=""):
    data_path = Path(data_path)
    readme_path = Path(readme_path)
    if not data_path.is_file():
        raise FileNotFoundError("Data file not found: %s" % data_path)
    if not readme_path.is_file():
        raise FileNotFoundError("README not found: %s" % readme_path)
    rows = load_rows(data_path)
    validate_rows(rows, expected)
    manifest = {
        "dataset": "drifterpixel/yaml-keys-in-3-dataset-cards",
        "row_count": len(rows),
        "expected_rows": expected,
        "data_file": data_path.name,
        "data_sha256": sha256_file(data_path),
        "readme_file": readme_path.name,
        "readme_sha256": sha256_file(readme_path),
        "live_url": live_url,
        "published": False,
    }
    return manifest


def write_artifacts(manifest, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    artifacts_path = out_dir / "ARTIFACTS.md"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# ARTIFACTS",
        "",
        "- Dataset: " + manifest["dataset"],
        "- Row count: %d (expected %d)" % (manifest["row_count"], manifest["expected_rows"]),
        "- Data file: %s" % manifest["data_file"],
        "- Data SHA-256: " + manifest["data_sha256"],
        "- README file: %s" % manifest["readme_file"],
        "- README SHA-256: " + manifest["readme_sha256"],
        "- Live URL: " + (manifest["live_url"] or "not yet recorded (fill in after the publish step fetches the live page)"),
        "- Published: no (this tool does not upload; publishing is done by the owner's publish play)",
        "- Self-test: run self_test.py with no arguments",
        "",
    ]
    artifacts_path.write_text("\n".join(lines), encoding="utf-8")
    return manifest_path, artifacts_path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate and package dataset-card data (no upload).")
    parser.add_argument("data", help="CSV, JSONL or JSON data file")
    parser.add_argument("readme", help="README.md file (read and hashed, never modified)")
    parser.add_argument("--expected", type=int, default=44)
    parser.add_argument("--out", default=".")
    parser.add_argument("--live-url", default="")
    args = parser.parse_args(argv)
    try:
        manifest = build_manifest(args.data, args.readme, args.expected, args.live_url)
        write_artifacts(manifest, args.out)
    except (ValueError, FileNotFoundError) as exc:
        print("INVALID: %s" % exc, file=sys.stderr)
        return 1
    print("OK rows=%d data_sha256=%s" % (manifest["row_count"], manifest["data_sha256"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
