"""
Stock Charts Component
Advanced candlestick charts with technical indicators
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta

def calculate_sma(data, window):
    """Calculate Simple Moving Average"""
    return data.rolling(window=window).mean()

def calculate_ema(data, window):
    """Calculate Exponential Moving Average"""
    return data.ewm(span=window, adjust=False).mean()

def calculate_rsi(data, window=14):
    """Calculate Relative Strength Index"""
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(data, fast=12, slow=26, signal=9):
    """Calculate MACD (Moving Average Convergence Divergence)"""
    ema_fast = data.ewm(span=fast, adjust=False).mean()
    ema_slow = data.ewm(span=slow, adjust=False).mean()
    
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram

def calculate_bollinger_bands(data, window=20, num_std=2):
    """Calculate Bollinger Bands"""
    sma = data.rolling(window=window).mean()
    std = data.rolling(window=window).std()
    
    upper_band = sma + (std * num_std)
    lower_band = sma - (std * num_std)
    
    return upper_band, sma, lower_band

def create_candlestick_chart(df, symbol, show_volume=True, show_ma=True, show_bb=False):
    """
    Create interactive candlestick chart with optional indicators
    
    Args:
        df: DataFrame with columns: date, open, high, low, close, volume
        symbol: Stock symbol for title
        show_volume: Show volume subplot
        show_ma: Show moving averages
        show_bb: Show Bollinger Bands
    """
    
    # Determine number of subplots
    rows = 2 if show_volume else 1
    row_heights = [0.7, 0.3] if show_volume else [1.0]
    
    # Create subplots
    fig = make_subplots(
        rows=rows, 
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=row_heights,
        subplot_titles=(f'{symbol} Price Chart', 'Volume') if show_volume else (f'{symbol} Price Chart',)
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df['date'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='Price',
            increasing_line_color='#26a69a',
            decreasing_line_color='#ef5350'
        ),
        row=1, col=1
    )
    
    # Add Moving Averages
    if show_ma:
        # SMA 20
        sma_20 = calculate_sma(df['close'], 20)
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=sma_20,
                name='SMA 20',
                line=dict(color='orange', width=1),
                opacity=0.7
            ),
            row=1, col=1
        )
        
        # SMA 50
        sma_50 = calculate_sma(df['close'], 50)
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=sma_50,
                name='SMA 50',
                line=dict(color='blue', width=1),
                opacity=0.7
            ),
            row=1, col=1
        )
        
        # EMA 20
        ema_20 = calculate_ema(df['close'], 20)
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=ema_20,
                name='EMA 20',
                line=dict(color='purple', width=1, dash='dot'),
                opacity=0.7
            ),
            row=1, col=1
        )
    
    # Add Bollinger Bands
    if show_bb:
        upper, middle, lower = calculate_bollinger_bands(df['close'])
        
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=upper,
                name='BB Upper',
                line=dict(color='gray', width=1, dash='dash'),
                opacity=0.5
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=middle,
                name='BB Middle',
                line=dict(color='gray', width=1),
                opacity=0.5
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=lower,
                name='BB Lower',
                line=dict(color='gray', width=1, dash='dash'),
                fill='tonexty',
                fillcolor='rgba(128, 128, 128, 0.1)',
                opacity=0.5
            ),
            row=1, col=1
        )
    
    # Add Volume bars
    if show_volume:
        colors = ['red' if row['close'] < row['open'] else 'green' 
                  for idx, row in df.iterrows()]
        
        fig.add_trace(
            go.Bar(
                x=df['date'],
                y=df['volume'],
                name='Volume',
                marker_color=colors,
                opacity=0.5
            ),
            row=2, col=1
        )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - Candlestick Chart',
        yaxis_title='Price ($)',
        xaxis_rangeslider_visible=False,
        height=600 if show_volume else 500,
        hovermode='x unified',
        template='plotly_white',
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # Update y-axis labels
    if show_volume:
        fig.update_yaxes(title_text="Price ($)", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig

def create_technical_indicators_chart(df, symbol):
    """
    Create chart with technical indicators (RSI, MACD)
    """
    
    # Create subplots
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.5, 0.5],
        subplot_titles=('RSI (Relative Strength Index)', 'MACD')
    )
    
    # Calculate indicators
    rsi = calculate_rsi(df['close'])
    macd_line, signal_line, histogram = calculate_macd(df['close'])
    
    # RSI Chart
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=rsi,
            name='RSI',
            line=dict(color='purple', width=2)
        ),
        row=1, col=1
    )
    
    # RSI levels
    fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=1, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=1, col=1)
    fig.add_hline(y=50, line_dash="dot", line_color="gray", opacity=0.3, row=1, col=1)
    
    # Add shaded regions for RSI
    fig.add_hrect(y0=70, y1=100, fillcolor="red", opacity=0.1, 
                  annotation_text="Overbought", row=1, col=1)
    fig.add_hrect(y0=0, y1=30, fillcolor="green", opacity=0.1, 
                  annotation_text="Oversold", row=1, col=1)
    
    # MACD Chart
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=macd_line,
            name='MACD',
            line=dict(color='blue', width=2)
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=signal_line,
            name='Signal',
            line=dict(color='orange', width=2)
        ),
        row=2, col=1
    )
    
    # MACD Histogram
    colors = ['green' if val >= 0 else 'red' for val in histogram]
    fig.add_trace(
        go.Bar(
            x=df['date'],
            y=histogram,
            name='Histogram',
            marker_color=colors,
            opacity=0.5
        ),
        row=2, col=1
    )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - Technical Indicators',
        height=600,
        hovermode='x unified',
        template='plotly_white',
        showlegend=True
    )
    
    # Update y-axes
    fig.update_yaxes(title_text="RSI", row=1, col=1, range=[0, 100])
    fig.update_yaxes(title_text="MACD", row=2, col=1)
    fig.update_xaxes(title_text="Date", row=2, col=1)
    
    return fig

def create_price_comparison_chart(df, symbol):
    """
    Create chart comparing different timeframes
    """
    
    fig = go.Figure()
    
    # Line chart for close prices
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=df['close'],
            name='Close Price',
            line=dict(color='blue', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 100, 255, 0.1)'
        )
    )
    
    # Add high/low range
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=df['high'],
            name='High',
            line=dict(color='green', width=1, dash='dot'),
            opacity=0.5
        )
    )
    
    fig.add_trace(
        go.Scatter(
            x=df['date'],
            y=df['low'],
            name='Low',
            line=dict(color='red', width=1, dash='dot'),
            opacity=0.5,
            fill='tonexty',
            fillcolor='rgba(128, 128, 128, 0.1)'
        )
    )
    
    # Update layout
    fig.update_layout(
        title=f'{symbol} - Price Movement',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        height=400,
        hovermode='x unified',
        template='plotly_white',
        showlegend=True
    )
    
    return fig

def render_stock_chart(db_manager, symbol):
    """
    Main function to render stock charts with all options
    """
    
    st.subheader(f"📊 {symbol} - Advanced Charts")
    
    # Get stock info
    stock = db_manager.get_stock_by_symbol(symbol)
    if not stock:
        st.error(f"Stock {symbol} not found")
        return
    
    # Display stock info
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Current Price", f"${stock['current_price']:.2f}")
    with col2:
        st.metric("Day Change", f"{stock['day_change_percent']:.2f}%", 
                  delta=f"${stock['day_change']:.2f}")
    with col3:
        st.metric("52W High", f"${stock['week_52_high']:.2f}")
    with col4:
        st.metric("52W Low", f"${stock['week_52_low']:.2f}")
    with col5:
        st.metric("Volume", f"{stock['volume']/1e6:.2f}M")
    
    st.markdown("---")
    
    # Chart options
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        timeframe = st.selectbox(
            "Timeframe",
            ["1 Day", "5 Days", "1 Month", "3 Months", "6 Months", "1 Year", "All"],
            index=4
        )
    
    with col2:
        chart_type = st.selectbox(
            "Chart Type",
            ["Candlestick", "Line", "Both"]
        )
    
    with col3:
        show_indicators = st.multiselect(
            "Technical Indicators",
            ["Moving Averages", "Bollinger Bands", "Volume"],
            default=["Moving Averages", "Volume"]
        )
    
    with col4:
        show_tech = st.checkbox("Show RSI & MACD", value=False)
    
    # Generate historical data based on timeframe
    from utils.mock_data import generate_historical_data, generate_intraday_data
    
    if timeframe == "1 Day":
        df = generate_intraday_data(symbol, stock['current_price'])
        df['date'] = pd.to_datetime(df['date'])
    else:
        # Map timeframe to days
        timeframe_days = {
            "5 Days": 5,
            "1 Month": 30,
            "3 Months": 90,
            "6 Months": 180,
            "1 Year": 365,
            "All": 730  # 2 years
        }
        days = timeframe_days.get(timeframe, 180)
        
        df = generate_historical_data(symbol, stock['current_price'], days)
        df['date'] = pd.to_datetime(df['date'])
    
    # Create charts based on selections
    if chart_type in ["Candlestick", "Both"]:
        st.markdown("### 📈 Candlestick Chart")
        
        show_ma = "Moving Averages" in show_indicators
        show_bb = "Bollinger Bands" in show_indicators
        show_volume = "Volume" in show_indicators
        
        fig_candle = create_candlestick_chart(
            df, symbol, 
            show_volume=show_volume,
            show_ma=show_ma,
            show_bb=show_bb
        )
        st.plotly_chart(fig_candle, use_container_width=True)
    
    if chart_type in ["Line", "Both"]:
        st.markdown("### 📉 Price Movement")
        fig_line = create_price_comparison_chart(df, symbol)
        st.plotly_chart(fig_line, use_container_width=True)
    
    # Technical indicators
    if show_tech and len(df) > 50:  # Need enough data for indicators
        st.markdown("### 🔧 Technical Indicators")
        fig_tech = create_technical_indicators_chart(df, symbol)
        st.plotly_chart(fig_tech, use_container_width=True)
        
        # Display indicator values
        col1, col2, col3 = st.columns(3)
        
        with col1:
            rsi = calculate_rsi(df['close']).iloc[-1]
            rsi_status = "Overbought" if rsi > 70 else "Oversold" if rsi < 30 else "Neutral"
            rsi_color = "🔴" if rsi > 70 else "🟢" if rsi < 30 else "🟡"
            st.metric("RSI (14)", f"{rsi:.2f}", delta=f"{rsi_status} {rsi_color}")
        
        with col2:
            macd_line, signal_line, histogram = calculate_macd(df['close'])
            macd_val = macd_line.iloc[-1]
            signal_val = signal_line.iloc[-1]
            macd_status = "Bullish" if macd_val > signal_val else "Bearish"
            st.metric("MACD", f"{macd_val:.2f}", delta=macd_status)
        
        with col3:
            sma_20 = calculate_sma(df['close'], 20).iloc[-1]
            current_price = df['close'].iloc[-1]
            price_vs_sma = ((current_price - sma_20) / sma_20) * 100
            st.metric("Price vs SMA20", f"{price_vs_sma:+.2f}%")
    
    # Price statistics
    st.markdown("### 📊 Price Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Highest", f"${df['high'].max():.2f}")
        st.metric("Lowest", f"${df['low'].min():.2f}")
    
    with col2:
        avg_price = df['close'].mean()
        st.metric("Average Price", f"${avg_price:.2f}")
        volatility = df['close'].std()
        st.metric("Std Deviation", f"${volatility:.2f}")
    
    with col3:
        price_change = df['close'].iloc[-1] - df['close'].iloc[0]
        price_change_pct = (price_change / df['close'].iloc[0]) * 100
        st.metric("Period Change", f"{price_change_pct:+.2f}%", delta=f"${price_change:+.2f}")
    
    with col4:
        avg_volume = df['volume'].mean()
        st.metric("Avg Volume", f"{avg_volume/1e6:.2f}M")
        total_volume = df['volume'].sum()
        st.metric("Total Volume", f"{total_volume/1e9:.2f}B")
    
    # Download data
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    
    with col2:
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Data",
            data=csv,
            file_name=f"{symbol}_historical_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )