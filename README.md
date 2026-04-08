# Global Market Data Collector 📈

A powerful, easily extensible system for collecting, storing, and visualizing financial market data across various asset classes (Cryptocurrencies, US Stocks, A-Shares, HK Stocks, JP Stocks, EU Stocks, Forex, and Indices). 

The system leverages `yfinance` and `ccxt` to scrape historical OHLCV (Open, High, Low, Close, Volume) data automatically, and uses `SQLAlchemy` to store it securely in a high-performance **PostgreSQL (TimescaleDB)** database designed to handle Terabytes of time-series data. It comes with a built-in **Streamlit Dashboard and Admin Platform** for managing data sources and visualizing the collected data.

[中文文档 (Chinese README)](README_zh.md)

---

## 🎯 Features

- **Multi-Asset Support**: Fetch data for Cryptocurrencies, Global Stocks (US, HK, A-Share, JP, EU), Forex, and Indices.
- **Granular Timeframes**: Supports multiple intervals from minute-level to monthly: `1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo`.
- **Admin Management Platform**: Easily add, edit, or delete tracking symbols. Toggle active status without modifying the code.
- **Bulk CSV Upload**: Import thousands of tickers instantly via the web UI.
- **Data Dashboard**: Interactive Plotly candlestick charts to visualize your collected data directly from the database.
- **Data Integrity**: Uses PostgreSQL with unique constraints to handle upserts (`ON CONFLICT DO NOTHING`), ensuring no duplicate data is saved and enabling high-performance massive data ingestion.

---

## 🏗️ Project Structure

- **`models.py`**: Defines the database schema using SQLAlchemy.
  - `SymbolConfig`: Stores the configuration for each symbol (ticker, market type, active status, intervals).
  - `MarketData`: Stores the actual OHLCV historical data.
- **`database.py`**: Handles database connection and session management. Connects to PostgreSQL (with TimescaleDB capabilities).
- **`fetchers.py`**: Contains the logic to fetch and standardize data from external APIs (`yfinance`, `ccxt`).
- **`main.py`**: The core execution script. It reads active configurations from the database and coordinates the fetching and saving of market data.
- **`init_symbols.py`**: A utility script to prepopulate the database with the Top 200 Cryptocurrencies (via CoinGecko) and some sample global stocks.
- **`app.py`**: The Streamlit Web Application providing the Dashboard and Admin Platform.
- **`query_example.py`**: A simple example script demonstrating how to query the collected data using Pandas.

---

## 🚀 Getting Started

### 1. Installation

Ensure you have Python 3.8+ installed.

```bash
# Clone or navigate to the project directory
cd market_data_collector

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install required dependencies
pip install yfinance ccxt pandas sqlalchemy streamlit plotly requests psycopg2-binary
```

### 2. Database Setup

Start the PostgreSQL (TimescaleDB) database using Docker Compose. This ensures your database is optimized for large-scale time-series data.

```bash
docker-compose up -d
```

### 3. Database Initialization

Run the initialization script. This will create the required tables and prepopulate the database with the Top 200 cryptocurrencies (inactive by default) and sample global stocks.

```bash
python init_symbols.py
```

### 4. Start the Web Dashboard & Admin Platform

Launch the Streamlit app to manage your symbols and view data.

```bash
streamlit run app.py
```

This will open a web browser at `http://localhost:8501`. 

**In the Admin Platform (Tab 2):**
1. Search for a symbol you want to track (e.g., `BTC-USD`, `AAPL`).
2. Check the **`Active?`** box to enable data fetching for that symbol.
3. Edit the **`Intervals`** column if you want specific timeframes (e.g., `1d,1wk` or `1m,5m,1h`).
4. Click **"Save Changes"**.
5. *(Optional)* Use the "Bulk Upload via CSV" feature to upload your own list of global stocks.

### 5. Run the Data Fetcher

Once you have activated your desired symbols in the Admin Platform, run the main collector script:

```bash
python main.py
```

*Note: For continuous automated collection, you can set up a Cron job (Linux/macOS) or Task Scheduler (Windows) to run `python main.py` at your desired frequency (e.g., daily).*

### 6. View Your Data

- **Option A**: Go back to the Streamlit app (`http://localhost:8501`), navigate to the **Dashboard (Tab 1)**, select your symbol and interval, and view the interactive Candlestick chart.
- **Option B**: Run the example query script in your terminal to print a Pandas DataFrame:
  ```bash
  python query_example.py
  ```

---

## ⚙️ Advanced Configuration

### Database Connection String
By default, the system uses the local Docker container. To use an external or managed PostgreSQL database, set the `DB_URL` environment variable before running any scripts:

```bash
export DB_URL="postgresql://user:password@remote-host:5432/market_data"
```

### Supported Intervals and API Limits
When setting intervals in the Admin Platform, note the limitations of the underlying APIs (specifically `yfinance`):
- `1m`: Max 7 days of historical data.
- `5m, 15m, 30m`: Max 60 days of historical data.
- `1h`: Max 730 days of historical data.
- `1d, 1wk, 1mo`: Max available history.

---

## 📝 License

MIT License. Feel free to modify and build your own quantitative trading or analytics systems on top of this!
