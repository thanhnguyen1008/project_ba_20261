"""Check the published files against the recorded generation and model digests."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check(path, expected, legacy_windows=False):
    data = (ROOT / path).read_bytes()
    if hashlib.sha256(data).hexdigest() == expected:
        print(path, "OK")
        return
    if legacy_windows and b"\r" not in data:
        original = data.replace(b"\n", b"\r\n")
        if hashlib.sha256(original).hexdigest() == expected:
            print(path, "OK (original CRLF digest)")
            return
    raise ValueError(f"SHA-256 mismatch for {path}")


def main():
    generated = read("data/synthetic/generation_metadata.json")
    split = read("data/processed/split_metadata.json")
    clean = read("data/processed/clean_metadata.json")
    model = read("models/model_metadata.json")
    for artifact in generated["outputs"].values():
        if isinstance(artifact, dict) and "sha256" in artifact:
            check(artifact["path"].replace("\\", "/"), artifact["sha256"], legacy_windows=True)
    check("data/processed/merged_data.csv", split["input_merged_sha256"], legacy_windows=True)
    check("data/processed/split_manifest.csv", split["output_manifest_sha256"], legacy_windows=True)
    for name, digest in clean["input_hashes"].items():
        if name == "train.csv":
            if not (ROOT / "data/raw/train.csv").exists():
                print("Raw train.csv unavailable. Skipping raw file verification.")
                continue
            check("data/raw/train.csv", digest)
            check("data/raw/train.csv", generated["input_raw_train_sha256"])
        else:
            folder = "synthetic" if name == "generation_metadata.json" else "processed"
            check(f"data/{folder}/{name}", digest, legacy_windows=True)
    for name, digest in clean["output_hashes"].items():
        folder = {"clean_data.csv": "data/processed", "cleaning_audit_log.csv": "docs"}.get(
            name, "reports/cleaning")
        check(f"{folder}/{name}", digest)
    check("data/processed/clean_data.csv", model["clean_data_sha256"])
    for metadata in (model, read("models/interval_calibration.json"), read("reports/final_evaluation.json")):
        check("models/model_pipeline.joblib", metadata["model_sha256"])


if __name__ == "__main__":
    main()
