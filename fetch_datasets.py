import json
import csv
import os
import urllib.request
import urllib.error
import ssl

DATA_DIR = os.path.join(os.path.dirname(__file__), "raw_data")
os.makedirs(DATA_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CryptoSafetyEducationDataset/1.0"
}

def fetch_url(url, dest_path, timeout=30):
    print(f"Fetching {url} ...")
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
            with open(dest_path, "wb") as f:
                f.write(data)
            print(f"  -> Saved {len(data):,} bytes to {os.path.basename(dest_path)}")
            return True
    except Exception as e:
        print(f"  -> Failed: {e}")
        return False

SOURCES = [
    ("defillama_hacks.json", "https://api.llama.fi/hacks"),
    ("cryptoscamdb_urls.yaml", "https://raw.githubusercontent.com/CryptoScamDB/blacklist/master/data/urls.yaml"),
    ("cryptoscamdb_addresses.yaml", "https://raw.githubusercontent.com/CryptoScamDB/blacklist/master/data/addresses.yaml"),
    ("forta_phishing_eth.csv", "https://raw.githubusercontent.com/forta-network/labelled-datasets/main/labels/1/phishing_scams.csv"),
    ("forta_malicious_eth.csv", "https://raw.githubusercontent.com/forta-network/labelled-datasets/main/labels/1/malicious_smart_contracts.csv"),
    ("web3isgoinggreat_entries.json", "https://www.web3isgoinggreat.com/api/entries?limit=500"),
]

if __name__ == "__main__":
    results = {}
    for filename, url in SOURCES:
        ok = fetch_url(url, os.path.join(DATA_DIR, filename))
        results[filename] = ok
    print("\nSummary:", json.dumps(results, indent=2))
