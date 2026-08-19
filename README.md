# OKX Crypto Screener

Simple Python script that fetches live market data from the OKX public API and screens crypto pairs based on price, volume, and 24h change.

## Requirements

```bash
pip install requests pandas
```

## Usage

```bash
python screener.py
```

## Customising filters

Open `screener.py` and edit the values inside the `screen_tickers()` call:

- `min_price` / `max_price`
- `min_vol_usdt` (24h volume in USDT)
- `min_change_pct` / `max_change_pct`

## Notes

- Uses the free public OKX API (no API key required)
- Works with SPOT markets by default (can be changed to SWAP or FUTURES)
