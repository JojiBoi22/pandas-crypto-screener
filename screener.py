import requests
import pandas as pd
import sys

def fetch_okx_tickers(inst_type="SPOT"):
    """Fetch ticker data from OKX public API."""
    url = "https://www.okx.com/api/v5/market/tickers"
    params = {"instType": inst_type}
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("code") != "0":
            raise ValueError(f"API Error: {data.get('msg')}")
            
        return data["data"]
    except Exception as e:
        print(f"Failed to fetch data: {e}")
        return []

def screen_tickers(raw_data, min_price=None, max_price=None, 
                   min_vol_usdt=None, min_change_pct=None, max_change_pct=None):
    """Filter and format the ticker data."""
    if not raw_data:
        return pd.DataFrame()
    
    df = pd.DataFrame(raw_data)
    
    # Convert string columns to numbers
    numeric_cols = ["last", "open24h", "high24h", "low24h", "vol24h"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    
    # Calculate 24h percentage change
    df["change_24h_pct"] = ((df["last"] - df["open24h"]) / df["open24h"]) * 100
    
    # Apply filters
    if min_price is not None:
        df = df[df["last"] >= min_price]
    if max_price is not None:
        df = df[df["last"] <= max_price]
    if min_vol_usdt is not None:
        df = df[df["vol24h"] >= min_vol_usdt]
    if min_change_pct is not None:
        df = df[df["change_24h_pct"] >= min_change_pct]
    if max_change_pct is not None:
        df = df[df["change_24h_pct"] <= max_change_pct]
    
    # Sort by volume (highest first)
    df = df.sort_values("vol24h", ascending=False)
    
    # Select and rename columns
    result = df[["instId", "last", "change_24h_pct", "vol24h", "high24h", "low24h"]].copy()
    result.columns = ["Pair", "Price (USDT)", "24h Change (%)", "24h Volume (USDT)", "24h High", "24h Low"]
    
    return result

if __name__ == "__main__":
    print("OKX Crypto Screener")
    print("=" * 40)
    
    print("Fetching market data...")
    raw_data = fetch_okx_tickers(inst_type="SPOT")
    
    if not raw_data:
        print("No data received. Exiting.")
        sys.exit(1)
    
    # === Adjust your filters here ===
    results = screen_tickers(
        raw_data,
        min_price=0.01,
        max_price=100000,
        min_vol_usdt=1_000_000,    # Minimum $1M volume
        min_change_pct=-15,
        max_change_pct=25
    )
    
    if results.empty:
        print("No assets match your criteria.")
    else:
        print(f"\nFound {len(results)} assets:\n")
        print(results.to_string(index=False))
