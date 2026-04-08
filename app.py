import streamlit as st
import pandas as pd
import plotly.graph_objects as st_plotly
import plotly.express as px
from sqlalchemy import func
from database import get_session
from models import SymbolConfig, MarketData
import io

st.set_page_config(page_title="Market Data System", layout="wide")

def load_configs():
    session = get_session()
    configs = session.query(SymbolConfig).all()
    session.close()
    
    # Convert to dataframe for easier manipulation
    data = []
    for c in configs:
        data.append({
            "id": c.id,
            "symbol": c.symbol,
            "market_type": c.market_type,
            "is_active": c.is_active,
            "intervals": c.intervals
        })
    return pd.DataFrame(data)

def dashboard_tab():
    st.header("📊 Market Data Dashboard")
    session = get_session()
    
    # Get overview stats
    total_records = session.query(MarketData).count()
    active_symbols = session.query(SymbolConfig).filter_by(is_active=True).count()
    
    col1, col2 = st.columns(2)
    col1.metric("Total Data Records", f"{total_records:,}")
    col2.metric("Active Tracking Symbols", f"{active_symbols:,}")
    
    st.divider()
    
    # Get available symbols in the MarketData table
    symbols_in_db = [r[0] for r in session.query(MarketData.symbol).distinct().all()]
    
    if not symbols_in_db:
        st.info("No market data fetched yet. Go to the Admin Platform to activate symbols and run the fetcher.")
        session.close()
        return

    # Selectors
    col_a, col_b = st.columns(2)
    with col_a:
        selected_symbol = st.selectbox("Select Symbol", symbols_in_db)
    with col_b:
        intervals_for_symbol = [r[0] for r in session.query(MarketData.interval).filter_by(symbol=selected_symbol).distinct().all()]
        selected_interval = st.selectbox("Select Interval", intervals_for_symbol)
        
    if selected_symbol and selected_interval:
        # Fetch data for plot
        query = session.query(MarketData).filter_by(
            symbol=selected_symbol, 
            interval=selected_interval
        ).order_by(MarketData.timestamp.asc())
        
        df = pd.read_sql(query.statement, session.bind)
        
        if not df.empty:
            fig = st_plotly.Figure(data=[st_plotly.Candlestick(x=df['timestamp'],
                            open=df['open'],
                            high=df['high'],
                            low=df['low'],
                            close=df['close'])])
            fig.update_layout(title=f'{selected_symbol} - {selected_interval} Price Chart', xaxis_rangeslider_visible=False, height=600)
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("View Raw Data"):
                st.dataframe(df.sort_values('timestamp', ascending=False).head(100))
        else:
            st.warning("No data found for this selection.")
            
    session.close()

def admin_tab():
    st.header("⚙️ Admin Platform - Symbol Management")
    st.write("Manage the symbols you want to track. Activate/deactivate them and set intervals (comma separated).")
    
    session = get_session()
    
    # Add new symbol manually
    with st.expander("➕ Add Single Symbol"):
        with st.form("add_symbol_form"):
            new_sym = st.text_input("Symbol (e.g. AAPL, BTC-USD, 0700.HK)")
            new_market = st.selectbox("Market Type", ["crypto", "us_stock", "a_stock", "hk_stock", "jp_stock", "eu_stock", "forex", "index"])
            new_active = st.checkbox("Active (Fetch data on next run)?", value=False)
            new_intervals = st.text_input("Intervals", value="1m,5m,15m,30m,1h,1d,1wk,1mo")
            
            submitted = st.form_submit_button("Add Symbol")
            if submitted and new_sym:
                if not session.query(SymbolConfig).filter_by(symbol=new_sym.upper()).first():
                    session.add(SymbolConfig(
                        symbol=new_sym.upper(),
                        market_type=new_market,
                        is_active=new_active,
                        intervals=new_intervals
                    ))
                    session.commit()
                    st.success(f"Added {new_sym.upper()}!")
                    st.rerun()
                else:
                    st.error("Symbol already exists.")

    # Bulk CSV Upload
    with st.expander("📁 Bulk Upload via CSV"):
        st.markdown("""
        **CSV Format Requirements:**
        Upload a CSV file with headers: `symbol`, `market_type`, `is_active` (true/false/1/0), `intervals`.
        """)
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        if uploaded_file is not None:
            try:
                csv_df = pd.read_csv(uploaded_file)
                if 'symbol' in csv_df.columns and 'market_type' in csv_df.columns:
                    added_count = 0
                    for _, row in csv_df.iterrows():
                        sym = str(row['symbol']).strip().upper()
                        if not session.query(SymbolConfig).filter_by(symbol=sym).first():
                            session.add(SymbolConfig(
                                symbol=sym,
                                market_type=str(row['market_type']).strip(),
                                is_active=bool(row.get('is_active', False)),
                                intervals=str(row.get('intervals', '1m,5m,15m,30m,1h,1d,1wk,1mo'))
                            ))
                            added_count += 1
                    session.commit()
                    st.success(f"Successfully added {added_count} new symbols from CSV.")
                    st.rerun()
                else:
                    st.error("CSV must contain 'symbol' and 'market_type' columns.")
            except Exception as e:
                st.error(f"Error reading CSV: {e}")

    st.subheader("Current Configurations")
    df = load_configs()
    
    if not df.empty:
        # We can use st.data_editor to allow inline editing of `is_active` and `intervals`
        edited_df = st.data_editor(
            df,
            column_config={
                "id": None, # hide id
                "symbol": st.column_config.TextColumn("Symbol", disabled=True),
                "market_type": st.column_config.TextColumn("Market", disabled=True),
                "is_active": st.column_config.CheckboxColumn("Active?"),
                "intervals": st.column_config.TextColumn("Intervals")
            },
            hide_index=True,
            use_container_width=True,
            num_rows="dynamic" # Allows deletion
        )
        
        if st.button("Save Changes"):
            # Update DB with changes from data editor
            # Easiest way: fetch all, update those that changed
            # Streamlit data_editor doesn't give diff easily without session state, so we sync all
            
            # 1. Delete rows that were removed
            current_symbols = edited_df['symbol'].tolist()
            session.query(SymbolConfig).filter(~SymbolConfig.symbol.in_(current_symbols)).delete(synchronize_session=False)
            
            # 2. Update existing rows
            for _, row in edited_df.iterrows():
                sym = row['symbol']
                config = session.query(SymbolConfig).filter_by(symbol=sym).first()
                if config:
                    config.is_active = bool(row['is_active'])
                    config.intervals = str(row['intervals'])
                    
            session.commit()
            st.success("Changes saved successfully!")
            st.rerun()
            
    session.close()

def main():
    st.title("📈 Global Market Data Collector")
    
    tab1, tab2 = st.tabs(["📊 Dashboard", "⚙️ Admin Platform"])
    
    with tab1:
        dashboard_tab()
        
    with tab2:
        admin_tab()

if __name__ == "__main__":
    main()
