import logging
import pandas as pd
from sqlalchemy.dialects.postgresql import insert
from database import init_db, get_session
from models import MarketData, SymbolConfig
from fetchers import fetch_crypto_data, fetch_yfinance_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def save_to_db(session, df, symbol, market_type, interval):
    if df.empty:
        logging.warning(f"No data to save for {symbol}.")
        return

    records = []
    for _, row in df.iterrows():
        # Ensure timestamp is not null and is a proper datetime
        if pd.isna(row['timestamp']):
            continue
            
        records.append({
            'symbol': symbol,
            'market_type': market_type,
            'interval': interval,
            'timestamp': row['timestamp'],
            'open': float(row['open']) if pd.notna(row['open']) else None,
            'high': float(row['high']) if pd.notna(row['high']) else None,
            'low': float(row['low']) if pd.notna(row['low']) else None,
            'close': float(row['close']) if pd.notna(row['close']) else None,
            'volume': float(row['volume']) if pd.notna(row['volume']) else None,
        })

    if not records:
        return

    # Use SQLite upsert (on conflict do nothing)
    stmt = insert(MarketData).values(records)
    # The unique constraint name is uix_symbol_interval_time, but index_elements is safer
    stmt = stmt.on_conflict_do_nothing(index_elements=['symbol', 'interval', 'timestamp'])
    
    try:
        session.execute(stmt)
        session.commit()
        logging.info(f"Successfully processed {len(records)} records for {symbol} ({interval}).")
    except Exception as e:
        session.rollback()
        logging.error(f"Error saving data for {symbol}: {e}")

def main():
    logging.info("Initializing database...")
    init_db()
    session = get_session()

    # Define how standard intervals map to API parameters
    INTERVAL_MAP = {
        '1m': {'ccxt': '1m', 'yf': '1m', 'yf_period': '7d'}, # yfinance 1m data is limited to last 7 days
        '5m': {'ccxt': '5m', 'yf': '5m', 'yf_period': '60d'},
        '15m': {'ccxt': '15m', 'yf': '15m', 'yf_period': '60d'},
        '30m': {'ccxt': '30m', 'yf': '30m', 'yf_period': '60d'},
        '1h': {'ccxt': '1h', 'yf': '1h', 'yf_period': '730d'},
        '1d': {'ccxt': '1d', 'yf': '1d', 'yf_period': 'max'},
        '1wk': {'ccxt': '1w', 'yf': '1wk', 'yf_period': 'max'},
        '1mo': {'ccxt': '1M', 'yf': '1mo', 'yf_period': 'max'}
    }

    # Get active symbols from the database
    active_configs = session.query(SymbolConfig).filter_by(is_active=True).all()
    if not active_configs:
        logging.info("No active symbols configured to fetch data.")
        session.close()
        return

    for config in active_configs:
        symbol = config.symbol
        market_type = config.market_type
        
        # config.intervals is a comma-separated string like "1d,1wk"
        target_intervals = [i.strip() for i in config.intervals.split(",") if i.strip() in INTERVAL_MAP]

        logging.info(f"--- Processing {symbol} ({market_type}) ---")
        for interval_name in target_intervals:
            api_config = INTERVAL_MAP[interval_name]
            
            logging.info(f"Fetching {symbol} for interval {interval_name}...")
            
            # Use yfinance for everything right now, as ccxt requires exchange config and yfinance covers most crypto and stocks easily
            # But we can split logic if market_type == 'crypto' and you want to use ccxt.
            # We will use yfinance for now since we constructed symbols like BTC-USD
            df = fetch_yfinance_data(symbol, interval=api_config['yf'], period=api_config['yf_period'])
            save_to_db(session, df, symbol, market_type, interval_name)

    session.close()
    logging.info("Data collection finished successfully.")

if __name__ == "__main__":
    main()
