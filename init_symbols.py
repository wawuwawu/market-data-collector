import requests
from database import init_db, get_session
from models import SymbolConfig

def fetch_top_crypto(limit=200):
    print("Fetching top crypto from CoinGecko...")
    url = f"https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": limit,
        "page": 1,
        "sparkline": "false"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        # Create symbols like BTC-USD for yfinance / ccxt standard
        symbols = [f"{coin['symbol'].upper()}-USD" for coin in data]
        return symbols
    except Exception as e:
        print(f"Error fetching from CoinGecko: {e}")
        return []

def main():
    init_db()
    session = get_session()
    
    # 1. Fetch top 200 crypto
    top_crypto = fetch_top_crypto(200)
    crypto_records = []
    
    all_intervals = "1m,5m,15m,30m,1h,1d,1wk,1mo"

    for sym in top_crypto:
        if not session.query(SymbolConfig).filter_by(symbol=sym).first():
            crypto_records.append(
                SymbolConfig(symbol=sym, market_type="crypto", is_active=False, intervals=all_intervals)
            )
            
    if crypto_records:
        session.add_all(crypto_records)
        print(f"Added {len(crypto_records)} crypto symbols.")
        
    # 2. Add some representative global stocks and indices (as placeholders until user uploads complete CSVs)
    # The user wants ALL stocks from US, EU, HK, JP, A-share. 
    # Since we can't reliably scrape 50,000+ global tickers without an API key, we will add major indices and some examples.
    # The admin panel will allow bulk uploading CSVs.
    sample_stocks = {
        "us_stock": ["AAPL", "MSFT", "GOOGL", "TSLA", "^GSPC"],
        "hk_stock": ["0700.HK", "9988.HK", "3690.HK"],
        "a_stock": ["600519.SS", "000858.SZ", "000001.SS"],
        "jp_stock": ["7203.T", "9984.T", "^N225"],
        "eu_stock": ["MC.PA", "ASML.AS", "^STOXX50E"]
    }
    
    for market, syms in sample_stocks.items():
        for sym in syms:
            if not session.query(SymbolConfig).filter_by(symbol=sym).first():
                session.add(SymbolConfig(symbol=sym, market_type=market, is_active=False, intervals=all_intervals))
                print(f"Added sample stock {sym} ({market})")
                
    session.commit()
    session.close()
    print("Database initialization complete.")

if __name__ == "__main__":
    main()
