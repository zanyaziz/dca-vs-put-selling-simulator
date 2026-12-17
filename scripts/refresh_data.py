#!/usr/bin/env python3
"""Refresh data.json preset prices / realized vol from Yahoo Finance daily closes.

Free, no API key. IV is only proxied for SPY-family presets from VIX
(iv ~= VIX * 1.05, allowing for put skew); other IVs stay as embedded
assumptions in index.html. Run nightly by GitHub Actions.
"""
import csv
import io
import json
import math
import statistics
import urllib.request
from datetime import date
from pathlib import Path

SYMBOLS = {k: k for k in ("SPY", "QQQ", "IWM", "DIA", "VTI", "SPYM")}
ROOT = Path(__file__).resolve().parent.parent


def fetch_closes(symbol: str) -> list[float]:
    # Yahoo Finance chart API: free, no key. (Stooq timed out from our host.)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=2y&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8", "replace"))
    result = payload["chart"]["result"][0]
    closes = [c for c in result["indicators"]["quote"][0]["close"] if c]
    if len(closes) < 30:
        raise ValueError(f"{symbol}: only {len(closes)} closes")
    return closes


def realized_vol_pct(closes: list[float], window: int = 252) -> float:
    tail = closes[-(window + 1):]
    rets = [math.log(tail[i] / tail[i - 1]) for i in range(1, len(tail))]
    return round(statistics.pstdev(rets) * math.sqrt(252) * 100, 1)


def main() -> None:
    presets: dict[str, dict] = {}
    for key, symbol in SYMBOLS.items():
        try:
            closes = fetch_closes(symbol)
        except Exception as exc:  # keep going; stale preset beats no file
            print(f"WARN {key} ({symbol}): {exc}")
            continue
        presets[key] = {"price": round(closes[-1], 2), "rvol": realized_vol_pct(closes)}
        print(key, presets[key])

    # SPY-family IV proxy from VIX; XSP/MES track SPY price.
    try:
        vix = fetch_closes("%5EVIX")[-1]
        iv = round(vix * 1.05, 1)
        for key in ("SPY", "SPYM"):
            if key in presets:
                presets[key]["iv"] = iv
        if "SPY" in presets:
            for key in ("XSP", "MES"):
                presets[key] = {**presets["SPY"]}
        print("VIX", vix, "-> SPY-family IV proxy", iv)
    except Exception as exc:
        print(f"WARN VIX: {exc}")

    if not presets:
        raise SystemExit("No data fetched; leaving data.json unchanged")

    out = {
        "as_of": date.today().isoformat(),
        "source": "Yahoo Finance daily closes; SPY-family IV proxied from VIX x1.05",
        "presets": presets,
    }
    (ROOT / "data.json").write_text(json.dumps(out, indent=2) + "\n")
    print("Wrote", ROOT / "data.json")


if __name__ == "__main__":
    main()
