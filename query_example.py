import pandas as pd
from database import get_session
from models import MarketData

def get_data(symbol, interval, limit=10):
    session = get_session()
    
    query = session.query(MarketData).filter(
        MarketData.symbol == symbol,
        MarketData.interval == interval
    ).order_by(MarketData.timestamp.desc()).limit(limit)
    
    # Read query directly into pandas DataFrame
    df = pd.read_sql(query.statement, session.bind)
    
    session.close()
    return df

if __name__ == "__main__":
    print("Recent BTC-USD daily data:")
    btc_data = get_data("BTC-USD", "1d", 5)
    print(btc_data[['timestamp', 'open', 'high', 'low', 'close', 'volume']])
    
    print("\nRecent Apple (AAPL) daily data:")
    aapl_data = get_data("AAPL", "1d", 5)
    print(aapl_data[['timestamp', 'open', 'high', 'low', 'close', 'volume']])
