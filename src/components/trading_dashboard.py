"""
Trading Dashboard
Real-time monitoring, quick trades, market overview
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np

def simulate_price_update(db_manager):
    """Simulate real-time price updates (mock data)"""
    stocks_df = db_manager.get_all_stocks()
    
    # Update prices for random stocks
    num_to_update = min(20, len(stocks_df))
    update_indices = random.sample(range(len(stocks_df)), num_to_update)
    
    for idx in update_indices:
        symbol = stocks_df.iloc[idx]['symbol']
        current_price = stocks_df.iloc[idx]['current_price']
        
        # Simulate price change (-2% to +2%)
        change_pct = random.uniform(-2, 2)
        new_price = current_price * (1 + change_pct/100)
        
        db_manager.update_stock_price(symbol, new_price)

def generate_candlestick_data(symbol, days=30):
    """Generate mock candlestick data for chart"""
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Start with a base price
    base_price = random.uniform(50, 200)
    
    data = []
    current_price = base_price
    
    for date in dates:
        # Generate OHLC
        open_price = current_price
        
        # Random daily movement
        daily_change = random.uniform(-5, 5)
        close_price = open_price * (1 + daily_change/100)
        
        high_price = max(open_price, close_price) * random.uniform(1, 1.03)
        low_price = min(open_price, close_price) * random.uniform(0.97, 1)
        
        volume = random.randint(1000000, 10000000)
        
        data.append({
            'date': date,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume
        })
        
        current_price = close_price
    
    return pd.DataFrame(data)

def render_trading_dashboard(db_manager):
    """Render the Trading Dashboard"""
    
    st.title("📈 Trading Dashboard")
    st.markdown("---")
    
    # Auto-refresh toggle
    col1, col2, col3 = st.columns([1, 1, 3])
    
    with col1:
        auto_refresh = st.checkbox("🔄 Auto Refresh", value=False)
    
    with col2:
        if st.button("🔄 Refresh Now"):
            simulate_price_update(db_manager)
            st.success("Prices updated!")
            st.rerun()
    
    # Auto-refresh logic
    if auto_refresh:
        import time
        time.sleep(5)
        simulate_price_update(db_manager)
        st.rerun()
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Market Overview",
        "💼 Portfolio Monitor",
        "⚡ Quick Trade",
        "🎯 Watchlist"
    ])
    
    with tab1:
        st.subheader("Market Overview")
        
        stocks_df = db_manager.get_all_stocks()
        
        # Market statistics
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Total Stocks", len(stocks_df))
        
        with col2:
            gainers = len(stocks_df[stocks_df['day_change_percent'] > 0])
            st.metric("Gainers", gainers, delta="🟢")
        
        with col3:
            losers = len(stocks_df[stocks_df['day_change_percent'] < 0])
            st.metric("Losers", losers, delta="🔴")
        
        with col4:
            avg_change = stocks_df['day_change_percent'].mean()
            st.metric("Market Avg", f"{avg_change:.2f}%", delta=f"{avg_change:.2f}%")
        
        with col5:
            total_volume = stocks_df['volume'].sum() / 1e9
            st.metric("Total Volume", f"{total_volume:.2f}B")
        
        st.markdown("---")
        
        # Live market movers
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 🚀 Top Gainers")
            top_gainers = stocks_df.nlargest(5, 'day_change_percent')
            for idx, stock in top_gainers.iterrows():
                st.success(f"""
                **{stock['symbol']}** ${stock['current_price']:.2f}  
                +{stock['day_change_percent']:.2f}% | Vol: {stock['volume']/1e6:.1f}M
                """)
        
        with col2:
            st.markdown("### 📉 Top Losers")
            top_losers = stocks_df.nsmallest(5, 'day_change_percent')
            for idx, stock in top_losers.iterrows():
                st.error(f"""
                **{stock['symbol']}** ${stock['current_price']:.2f}  
                {stock['day_change_percent']:.2f}% | Vol: {stock['volume']/1e6:.1f}M
                """)
        
        with col3:
            st.markdown("### 📊 Most Active")
            most_active = stocks_df.nlargest(5, 'volume')
            for idx, stock in most_active.iterrows():
                st.info(f"""
                **{stock['symbol']}** ${stock['current_price']:.2f}  
                Vol: {stock['volume']/1e6:.1f}M | {stock['day_change_percent']:+.2f}%
                """)
        
        st.markdown("---")
        
        # Market heat map
        st.markdown("### 🗺️ Market Heat Map")
        
        # Sector performance
        sector_perf = stocks_df.groupby('sector').agg({
            'day_change_percent': 'mean',
            'symbol': 'count'
        }).reset_index()
        sector_perf.columns = ['Sector', 'Avg Change %', 'Stock Count']
        
        fig_heatmap = px.treemap(
            sector_perf,
            path=['Sector'],
            values='Stock Count',
            color='Avg Change %',
            color_continuous_scale='RdYlGn',
            color_continuous_midpoint=0,
            title='Sector Performance Heat Map'
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    with tab2:
        st.subheader("Portfolio Monitor")
        
        from components.position_management import PositionManager
        pos_manager = PositionManager(db_manager)
        
        # Update position prices
        pos_manager.update_position_prices()
        
        positions = pos_manager.get_open_positions()
        summary = pos_manager.get_portfolio_summary()
        
        # Portfolio summary
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Portfolio Value", f"${summary['current_value']:,.2f}")
        
        with col2:
            st.metric("Total Invested", f"${summary['total_invested']:,.2f}")
        
        with col3:
            st.metric(
                "Total P&L",
                f"${summary['total_pnl']:,.2f}",
                delta=f"{summary['total_pnl_percent']:.2f}%"
            )
        
        with col4:
            st.metric("Open Positions", summary['total_positions'])
        
        st.markdown("---")
        
        if not positions.empty:
            # Live position updates
            st.markdown("### 📊 Live Positions")
            
            # Create a more compact view
            for idx, pos in positions.iterrows():
                col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
                
                with col1:
                    st.write(f"**{pos['symbol']}** - {pos['company_name'][:25]}...")
                
                with col2:
                    st.write(f"${pos['latest_price']:.2f}")
                
                with col3:
                    st.write(f"{pos['quantity']} shares")
                
                with col4:
                    pnl_color = "🟢" if pos['pnl'] >= 0 else "🔴"
                    st.write(f"{pnl_color} ${pos['pnl']:,.2f}")
                
                with col5:
                    st.write(f"{pos['pnl_percent']:+.2f}%")
            
            st.markdown("---")
            
            # Performance chart
            fig_perf = go.Figure()
            
            fig_perf.add_trace(go.Bar(
                x=positions['symbol'],
                y=positions['pnl_percent'],
                marker_color=['green' if x > 0 else 'red' for x in positions['pnl_percent']],
                text=positions['pnl_percent'].apply(lambda x: f"{x:.1f}%"),
                textposition='outside',
                name='P&L %'
            ))
            
            fig_perf.update_layout(
                title='Position Performance',
                xaxis_title='Symbol',
                yaxis_title='P&L %',
                showlegend=False
            )
            
            st.plotly_chart(fig_perf, use_container_width=True)
        else:
            st.info("No open positions. Start trading to see your portfolio here!")
    
    with tab3:
        st.subheader("⚡ Quick Trade")
        
        stocks_df = db_manager.get_all_stocks()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Quick search
            search = st.text_input("🔍 Search Stock", placeholder="Enter symbol or name...")
            
            if search:
                filtered = stocks_df[
                    stocks_df['symbol'].str.contains(search, case=False) |
                    stocks_df['company_name'].str.contains(search, case=False)
                ].head(10)
                
                if not filtered.empty:
                    selected_symbol = st.selectbox(
                        "Select Stock",
                        filtered['symbol'].tolist(),
                        format_func=lambda x: f"{x} - {filtered[filtered['symbol']==x].iloc[0]['company_name']}"
                    )
                else:
                    st.warning("No stocks found")
                    selected_symbol = None
            else:
                # Show trending stocks
                st.markdown("### 🔥 Trending Stocks")
                trending = stocks_df.nlargest(10, 'volume')
                selected_symbol = st.selectbox(
                    "Select Stock",
                    trending['symbol'].tolist(),
                    format_func=lambda x: f"{x} - {trending[trending['symbol']==x].iloc[0]['company_name']}"
                )
        
        if selected_symbol:
            stock = db_manager.get_stock_by_symbol(selected_symbol)
            
            with col2:
                st.markdown("### 📊 Stock Info")
                st.metric("Price", f"${stock['current_price']:.2f}")
                
                change_color = "🟢" if stock['day_change'] >= 0 else "🔴"
                st.write(f"{change_color} {stock['day_change_percent']:+.2f}%")
                
                st.write(f"**Volume:** {stock['volume']/1e6:.1f}M")
                st.write(f"**P/E:** {stock['pe_ratio']:.2f}")
            
            # Show chart
            st.markdown("### 📈 Price Chart")
            
            # Import chart functions
            from utils.mock_data import generate_historical_data
            from components.stock_charts import create_candlestick_chart
            
            # Chart timeframe selector
            chart_period = st.radio(
                "Chart Period",
                ["1D", "5D", "1M", "3M", "6M"],
                horizontal=True,
                index=2
            )
            
            period_days = {
                "1D": 1,
                "5D": 5,
                "1M": 30,
                "3M": 90,
                "6M": 180
            }
            
            # Generate chart data
            chart_data = generate_historical_data(
                selected_symbol, 
                stock['current_price'],
                days=period_days[chart_period]
            )
            
            # Create candlestick chart
            fig_candle = create_candlestick_chart(
                chart_data,
                selected_symbol,
                show_volume=True,
                show_ma=True,
                show_bb=False
            )
            
            st.plotly_chart(fig_candle, use_container_width=True)
            
            # Quick trade form
            st.markdown("---")
            st.markdown("### ⚡ Execute Trade")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                trade_type = st.radio("Type", ["BUY", "SELL"], horizontal=True)
            
            with col2:
                quantity = st.number_input("Quantity", min_value=1, value=10, step=1)
            
            with col3:
                order_mode = st.radio("Mode", ["MARKET", "LIMIT"], horizontal=True)
            
            with col4:
                if order_mode == "LIMIT":
                    price = st.number_input("Price", value=float(stock['current_price']), step=0.01)
                else:
                    price = stock['current_price']
                    st.metric("Market Price", f"${price:.2f}")
            
            total = quantity * price
            st.write(f"**Total Value:** ${total:,.2f}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"🚀 Execute {trade_type} Order", type="primary", use_container_width=True):
                    from components.order_management import OrderManager
                    order_manager = OrderManager(db_manager)
                    
                    success, msg = order_manager.place_order(
                        selected_symbol, trade_type, quantity, price, order_mode
                    )
                    
                    if success:
                        st.success(msg)
                        
                        # Auto-execute market orders
                        if order_mode == "MARKET":
                            pending = order_manager.get_pending_orders()
                            if not pending.empty:
                                latest_id = pending.iloc[0]['order_id']
                                exec_success, exec_msg = order_manager.execute_order(latest_id)
                                if exec_success:
                                    st.success("✓ Order executed immediately!")
                        
                        st.rerun()
                    else:
                        st.error(msg)
            
            with col2:
                if st.button("🔄 Reset", use_container_width=True):
                    st.rerun()
    
    with tab4:
        st.subheader("🎯 Watchlist")
        
        st.info("🚧 Watchlist feature coming soon! You'll be able to save and monitor your favorite stocks.")
        
        # Mock watchlist
        st.markdown("### ⭐ Featured Stocks")
        
        stocks_df = db_manager.get_all_stocks()
        featured = stocks_df.sample(n=min(10, len(stocks_df)))
        
        for idx, stock in featured.iterrows():
            col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
            
            with col1:
                st.write(f"**{stock['symbol']}**")
                st.caption(stock['company_name'][:30])
            
            with col2:
                st.write(f"${stock['current_price']:.2f}")
            
            with col3:
                change_color = "🟢" if stock['day_change_percent'] > 0 else "🔴"
                st.write(f"{change_color} {stock['day_change_percent']:+.2f}%")
            
            with col4:
                st.write(f"{stock['volume']/1e6:.1f}M")
            
            with col5:
                if st.button("📊", key=f"view_{stock['symbol']}"):
                    st.info(f"Viewing {stock['symbol']} details...")