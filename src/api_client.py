import requests
import base64
import os
from tqdm import tqdm

API_BASE = "https://example-database.local/api"
API_KEY = "YOUR_API_KEY"

def fetch_metadata(page=1):
    url = f"{API_BASE}/samples?page={page}"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.json()

def download_and_save(sample, out_dir="data/raw"):
    os.makedirs(out_dir, exist_ok=True)
    file_name = sample.get("sha256") or sample.get("file_id")
    b64 = sample.get("file_base64")
    if b64:
        data = base64.b64decode(b64)
        path = os.path.join(out_dir, file_name)
        with open(path, "wb") as f:
            f.write(data)
        return path
    url = sample.get("download_url")
    if url:
        r = requests.get(url, headers={"Authorization": f"Bearer {API_KEY}"}, stream=True)
        path = os.path.join(out_dir, file_name)
        with open(path, "wb") as f:
            for chunk in r.iter_content(1024):
                f.write(chunk)
        return path
    return None

def sync_from_api(pages=1, out_dir="data/raw", metadata_csv="data/metadata.csv"):
    import csv
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for p in range(1, pages+1):
        data = fetch_metadata(page=p)
        for sample in data.get("items", []):
            path = download_and_save(sample, out_dir)
            rows.append({
                "file_id": sample.get("file_id"),
                "sha256": sample.get("sha256"),
                "label": sample.get("label"),
                "path": path
            })
    keys = ["file_id","sha256","label","path"]
    with open(metadata_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, keys)
        writer.writeheader()
        writer.writerows(rows)
    return rows
