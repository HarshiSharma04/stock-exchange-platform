"""
Stock List Component for Trading System
Streamlit interface for viewing and managing stock list
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

def render_stock_list(db_manager):
    """Render the stock list component"""
    
    st.title("📊 Stock List")
    st.markdown("---")
    
    # Get all stocks from database
    df = db_manager.get_all_stocks()
    
    if df.empty:
        st.warning("No stocks found in database. Please initialize data first.")
        return
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Search functionality
    search_term = st.sidebar.text_input("Search Stock (Symbol/Name)", "")
    
    # Sector filter
    all_sectors = db_manager.get_all_sectors()
    selected_sector = st.sidebar.selectbox(
        "Filter by Sector",
        ["All Sectors"] + all_sectors
    )
    
    # Price range filter
    min_price, max_price = st.sidebar.slider(
        "Price Range ($)",
        float(df['current_price'].min()),
        float(df['current_price'].max()),
        (float(df['current_price'].min()), float(df['current_price'].max()))
    )
    
    # Performance filter
    performance_filter = st.sidebar.radio(
        "Performance",
        ["All", "Gainers (>0%)", "Losers (<0%)"]
    )
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_term:
        filtered_df = filtered_df[
            filtered_df['symbol'].str.contains(search_term, case=False) |
            filtered_df['company_name'].str.contains(search_term, case=False)
        ]
    
    if selected_sector != "All Sectors":
        filtered_df = filtered_df[filtered_df['sector'] == selected_sector]
    
    filtered_df = filtered_df[
        (filtered_df['current_price'] >= min_price) &
        (filtered_df['current_price'] <= max_price)
    ]
    
    if performance_filter == "Gainers (>0%)":
        filtered_df = filtered_df[filtered_df['day_change_percent'] > 0]
    elif performance_filter == "Losers (<0%)":
        filtered_df = filtered_df[filtered_df['day_change_percent'] < 0]
    
    # Summary metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Stocks", len(filtered_df))
    
    with col2:
        gainers = len(filtered_df[filtered_df['day_change_percent'] > 0])
        st.metric("Gainers", gainers, delta="🟢")
    
    with col3:
        losers = len(filtered_df[filtered_df['day_change_percent'] < 0])
        st.metric("Losers", losers, delta="🔴")
    
    with col4:
        avg_change = filtered_df['day_change_percent'].mean()
        st.metric("Avg Change", f"{avg_change:.2f}%", delta=f"{avg_change:.2f}%")
    
    with col5:
        total_volume = filtered_df['volume'].sum()
        st.metric("Total Volume", f"{total_volume/1e6:.1f}M")
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Table View", "📈 Top Movers", "🎯 Sector Analysis", "📊 Market Overview"])
    
    with tab1:
        st.subheader("Stock Data Table")
        
        # Format the dataframe for display
        display_df = filtered_df[[
            'symbol', 'company_name', 'sector', 'current_price', 
            'day_change', 'day_change_percent', 'volume', 'market_cap', 'pe_ratio'
        ]].copy()
        
        # Format columns
        display_df['current_price'] = display_df['current_price'].apply(lambda x: f"${x:.2f}")
        display_df['day_change'] = display_df['day_change'].apply(lambda x: f"${x:.2f}")
        display_df['day_change_percent'] = display_df['day_change_percent'].apply(lambda x: f"{x:.2f}%")
        display_df['volume'] = display_df['volume'].apply(lambda x: f"{x/1e6:.2f}M")
        display_df['market_cap'] = display_df['market_cap'].apply(lambda x: f"${x:.2f}B")
        display_df['pe_ratio'] = display_df['pe_ratio'].apply(lambda x: f"{x:.2f}")
        
        # Rename columns
        display_df.columns = ['Symbol', 'Company', 'Sector', 'Price', 'Change', 'Change%', 'Volume', 'Market Cap', 'P/E']
        
        # Display with color coding
        st.dataframe(
            display_df,
            use_container_width=True,
            height=500
        )
        
        # Download button
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"stock_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with tab2:
        st.subheader("Top Movers")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🚀 Top Gainers")
            top_gainers = filtered_df.nlargest(10, 'day_change_percent')[
                ['symbol', 'company_name', 'current_price', 'day_change_percent']
            ]
            
            for idx, row in top_gainers.iterrows():
                st.success(f"**{row['symbol']}** - {row['company_name'][:30]}...  \n${row['current_price']:.2f} (+{row['day_change_percent']:.2f}%)")
        
        with col2:
            st.markdown("### 📉 Top Losers")
            top_losers = filtered_df.nsmallest(10, 'day_change_percent')[
                ['symbol', 'company_name', 'current_price', 'day_change_percent']
            ]
            
            for idx, row in top_losers.iterrows():
                st.error(f"**{row['symbol']}** - {row['company_name'][:30]}...  \n${row['current_price']:.2f} ({row['day_change_percent']:.2f}%)")
        
        # Volume leaders
        st.markdown("### 📊 Volume Leaders")
        volume_leaders = filtered_df.nlargest(10, 'volume')[
            ['symbol', 'company_name', 'volume', 'current_price']
        ]
        
        fig_volume = px.bar(
            volume_leaders,
            x='symbol',
            y='volume',
            hover_data=['company_name', 'current_price'],
            title="Top 10 Stocks by Volume",
            labels={'volume': 'Volume', 'symbol': 'Symbol'}
        )
        st.plotly_chart(fig_volume, use_container_width=True)
    
    with tab3:
        st.subheader("Sector Analysis")
        
        # Sector distribution
        sector_dist = filtered_df.groupby('sector').agg({
            'symbol': 'count',
            'market_cap': 'sum',
            'day_change_percent': 'mean'
        }).reset_index()
        sector_dist.columns = ['Sector', 'Stock Count', 'Total Market Cap', 'Avg Change %']
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart for sector distribution
            fig_pie = px.pie(
                sector_dist,
                values='Stock Count',
                names='Sector',
                title='Stock Distribution by Sector'
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Bar chart for sector performance
            fig_bar = px.bar(
                sector_dist,
                x='Sector',
                y='Avg Change %',
                title='Average Performance by Sector',
                color='Avg Change %',
                color_continuous_scale=['red', 'yellow', 'green']
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Sector details table
        st.markdown("### Sector Details")
        st.dataframe(sector_dist, use_container_width=True)
    
    with tab4:
        st.subheader("Market Overview")
        
        # Market cap distribution
        fig_market_cap = px.scatter(
            filtered_df,
            x='market_cap',
            y='day_change_percent',
            size='volume',
            color='sector',
            hover_data=['symbol', 'company_name'],
            title='Market Cap vs Performance',
            labels={
                'market_cap': 'Market Cap (Billions)',
                'day_change_percent': 'Day Change %'
            }
        )
        st.plotly_chart(fig_market_cap, use_container_width=True)
        
        # P/E Ratio distribution
        fig_pe = px.histogram(
            filtered_df,
            x='pe_ratio',
            nbins=30,
            title='P/E Ratio Distribution',
            labels={'pe_ratio': 'P/E Ratio'}
        )
        st.plotly_chart(fig_pe, use_container_width=True)
        
        # Price distribution
        col1, col2 = st.columns(2)
        
        with col1:
            fig_price = px.box(
                filtered_df,
                x='sector',
                y='current_price',
                title='Price Distribution by Sector',
                labels={'current_price': 'Current Price ($)', 'sector': 'Sector'}
            )
            fig_price.update_layout(xaxis_tickangle=45)
            st.plotly_chart(fig_price, use_container_width=True)
        
        with col2:
            # Heatmap of sector vs performance
            sector_perf = filtered_df.pivot_table(
                values='day_change_percent',
                index='sector',
                aggfunc='mean'
            ).reset_index()
            
            fig_heatmap = go.Figure(data=go.Heatmap(
                z=[sector_perf['day_change_percent']],
                x=sector_perf['sector'],
                y=['Performance'],
                colorscale='RdYlGn',
                text=[sector_perf['day_change_percent']],
                texttemplate='%{text:.2f}%',
                textfont={"size": 10}
            ))
            fig_heatmap.update_layout(title='Sector Performance Heatmap')
            st.plotly_chart(fig_heatmap, use_container_width=True)

def render_stock_details(db_manager, symbol):
    """Render detailed view of a specific stock"""
    
    stock = db_manager.get_stock_by_symbol(symbol)
    
    if not stock:
        st.error(f"Stock {symbol} not found")
        return
    
    st.title(f"📈 {stock['symbol']} - {stock['company_name']}")
    st.markdown("---")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        change_color = "green" if stock['day_change'] >= 0 else "red"
        st.metric(
            "Current Price",
            f"${stock['current_price']:.2f}",
            delta=f"{stock['day_change_percent']:.2f}%"
        )
    
    with col2:
        st.metric("Market Cap", f"${stock['market_cap']:.2f}B")
    
    with col3:
        st.metric("Volume", f"{stock['volume']/1e6:.2f}M")
    
    with col4:
        st.metric("P/E Ratio", f"{stock['pe_ratio']:.2f}")
    
    # Additional details
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"**Sector:** {stock['sector']}")
        st.info(f"**Industry:** {stock['industry']}")
    
    with col2:
        st.info(f"**52W High:** ${stock['week_52_high']:.2f}")
        st.info(f"**52W Low:** ${stock['week_52_low']:.2f}")