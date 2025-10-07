# Triages a CSV with column 'text' and writes decisions to a new CSV.
import pandas as pd
import requests
import sys

API = "http://127.0.0.1:8000/triage/text"

def triage_row(text: str) -> dict:
    r = requests.post(API, params={"text": text})
    r.raise_for_status()
    return r.json()

def main(inp, outp):
    df = pd.read_csv(inp)
    results = []
    for t in df["text"].fillna(""):
        d = triage_row(t)
        results.append(d)
    out = pd.concat([df, pd.DataFrame(results)], axis=1)
    out.to_csv(outp, index=False)
    print("Wrote", outp)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
