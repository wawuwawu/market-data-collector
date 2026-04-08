import pandas as pd
import yfinance as yf
import ccxt
import time
from datetime import datetime

def fetch_crypto_data(symbol: str, interval: str = '1d', limit: int = 1000):
    """
    Fetch crypto data using ccxt.
    Returns a DataFrame with columns: timestamp, open, high, low, close, volume.
    """
    exchange = ccxt.binance({
        'enableRateLimit': True,
    })
    
    try:
        # fetch_ohlcv returns [timestamp, open, high, low, close, volume]
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe=interval, limit=limit)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        # Convert ms timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        return df
    except Exception as e:
        print(f"Error fetching crypto data for {symbol}: {e}")
        return pd.DataFrame()

def fetch_yfinance_data(symbol: str, interval: str = '1d', period: str = 'max'):
    """
    Fetch stocks, forex, or indices using yfinance.
    Returns a DataFrame with columns: timestamp, open, high, low, close, volume.
    """
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        if df.empty:
            return pd.DataFrame()
        
        df = df.reset_index()
        # yfinance index is named Date or Datetime depending on interval
        time_col = 'Date' if 'Date' in df.columns else 'Datetime'
        
        # Standardize columns
        df = df.rename(columns={
            time_col: 'timestamp',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume'
        })
        
        # Ensure timestamp is tz-naive so it can be stored easily in SQLite
        if df['timestamp'].dt.tz is not None:
            df['timestamp'] = df['timestamp'].dt.tz_localize(None)
            
        return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
    except Exception as e:
        print(f"Error fetching yfinance data for {symbol}: {e}")
        return pd.DataFrame()
