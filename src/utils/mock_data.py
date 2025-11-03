"""
Mock Data Generator for Trading System
Generates realistic stock data for testing
"""

import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_mock_stocks():
    """Generate comprehensive list of mock stocks across various sectors"""
    
    # Define sectors and industries
    sectors_data = {
        "Technology": {
            "industries": ["Software", "Hardware", "Semiconductors", "IT Services", "Cloud Computing"],
            "symbols": ["TECH", "SOFT", "COMP", "DATA", "CLOUD", "CHIP", "CODE", "CYBER", "AI", "QUANTUM"]
        },
        "Financial Services": {
            "industries": ["Banks", "Insurance", "Asset Management", "Payment Processing", "Fintech"],
            "symbols": ["BANK", "FIN", "INVEST", "INSUR", "CAPITAL", "PAY", "CREDIT", "WEALTH", "FUND", "TRUST"]
        },
        "Healthcare": {
            "industries": ["Pharmaceuticals", "Biotechnology", "Medical Devices", "Healthcare Services", "Diagnostics"],
            "symbols": ["PHARMA", "BIO", "MED", "HEALTH", "CURE", "DRUG", "LIFE", "CARE", "GENE", "VACC"]
        },
        "Consumer Cyclical": {
            "industries": ["Retail", "Automotive", "E-commerce", "Travel", "Restaurants"],
            "symbols": ["SHOP", "AUTO", "RETAIL", "ECOM", "FASHION", "CAR", "TRAVEL", "HOTEL", "FOOD", "LUXURY"]
        },
        "Consumer Defensive": {
            "industries": ["Food & Beverages", "Household Products", "Tobacco", "Personal Care", "Discount Stores"],
            "symbols": ["FOOD", "DRINK", "GOODS", "HOUSE", "SNACK", "BEVERAGE", "GROCERY", "STAPLE", "BASICS", "SUPPLY"]
        },
        "Energy": {
            "industries": ["Oil & Gas", "Renewable Energy", "Utilities", "Coal", "Solar"],
            "symbols": ["OIL", "GAS", "ENERGY", "POWER", "SOLAR", "WIND", "FUEL", "PETRO", "ELECTRIC", "UTILITY"]
        },
        "Industrials": {
            "industries": ["Manufacturing", "Aerospace", "Construction", "Transportation", "Defense"],
            "symbols": ["MANU", "AERO", "BUILD", "TRANSPORT", "DEFENSE", "FACTORY", "INFRA", "LOGISTICS", "SHIP", "RAIL"]
        },
        "Real Estate": {
            "industries": ["REITs", "Real Estate Services", "Property Management", "Development", "Commercial"],
            "symbols": ["REIT", "PROPERTY", "LAND", "ESTATE", "REALTY", "HOMES", "OFFICE", "MALL", "WAREHOUSE", "SPACE"]
        },
        "Communication Services": {
            "industries": ["Telecom", "Media", "Entertainment", "Social Media", "Broadcasting"],
            "symbols": ["TELE", "MEDIA", "STREAM", "SOCIAL", "NEWS", "ENTERTAIN", "NETWORK", "CABLE", "WIRELESS", "COMM"]
        },
        "Materials": {
            "industries": ["Chemicals", "Metals & Mining", "Paper & Packaging", "Construction Materials", "Steel"],
            "symbols": ["CHEM", "METAL", "MINING", "STEEL", "COPPER", "GOLD", "SILVER", "CEMENT", "PLASTIC", "MATERIAL"]
        }
    }
    
    # Company name suffixes for variety
    suffixes = ["Corp", "Inc", "Ltd", "Group", "Industries", "Systems", "Technologies", "Solutions", "Holdings", "Enterprises"]
    
    stocks = []
    stock_id = 1
    
    for sector, sector_info in sectors_data.items():
        industries = sector_info["industries"]
        base_symbols = sector_info["symbols"]
        
        # Generate 15 stocks per sector (total: 150 stocks)
        for i in range(15):
            # Create unique symbol
            base_symbol = base_symbols[i % len(base_symbols)]
            symbol = f"{base_symbol}{stock_id:03d}"
            
            # Select industry
            industry = random.choice(industries)
            
            # Generate company name
            company_name = f"{base_symbol.capitalize()} {random.choice(suffixes)}"
            
            # Generate realistic price based on sector
            if sector in ["Technology", "Healthcare"]:
                base_price = random.uniform(50, 500)
            elif sector in ["Financial Services"]:
                base_price = random.uniform(30, 200)
            elif sector == "Energy":
                base_price = random.uniform(40, 150)
            else:
                base_price = random.uniform(20, 100)
            
            current_price = round(base_price, 2)
            
            # Generate day change (-5% to +5%)
            day_change_percent = round(random.uniform(-5, 5), 2)
            day_change = round((current_price * day_change_percent) / 100, 2)
            
            # Calculate 52-week high/low
            week_52_high = round(current_price * random.uniform(1.05, 1.5), 2)
            week_52_low = round(current_price * random.uniform(0.5, 0.95), 2)
            
            # Generate market cap (in billions)
            if sector in ["Technology", "Financial Services"]:
                market_cap = round(random.uniform(10, 500), 2)
            else:
                market_cap = round(random.uniform(1, 100), 2)
            
            # Generate volume
            avg_volume = random.randint(500000, 10000000)
            volume = int(avg_volume * random.uniform(0.7, 1.3))
            
            # Generate P/E ratio
            pe_ratio = round(random.uniform(5, 40), 2)
            
            stock = {
                "symbol": symbol,
                "company_name": company_name,
                "sector": sector,
                "industry": industry,
                "market_cap": market_cap,
                "current_price": current_price,
                "day_change": day_change,
                "day_change_percent": day_change_percent,
                "volume": volume,
                "avg_volume": avg_volume,
                "pe_ratio": pe_ratio,
                "week_52_high": week_52_high,
                "week_52_low": week_52_low,
                "is_active": 1
            }
            
            stocks.append(stock)
            stock_id += 1
    
    print(f"✓ Generated {len(stocks)} mock stocks across {len(sectors_data)} sectors")
    return stocks

def generate_additional_stocks(count: int = 50):
    """Generate additional random stocks for more variety"""
    
    prefixes = ["ALPHA", "BETA", "GAMMA", "DELTA", "SIGMA", "OMEGA", "TITAN", "APEX", "ZENITH", "PRIME"]
    sectors = ["Technology", "Healthcare", "Financial Services", "Consumer Cyclical", "Energy"]
    
    additional_stocks = []
    
    for i in range(count):
        symbol = f"{random.choice(prefixes)}{random.randint(100, 999)}"
        sector = random.choice(sectors)
        
        stock = {
            "symbol": symbol,
            "company_name": f"{symbol} Corporation",
            "sector": sector,
            "industry": "General",
            "market_cap": round(random.uniform(0.5, 50), 2),
            "current_price": round(random.uniform(10, 200), 2),
            "day_change": round(random.uniform(-10, 10), 2),
            "day_change_percent": round(random.uniform(-5, 5), 2),
            "volume": random.randint(100000, 5000000),
            "avg_volume": random.randint(500000, 3000000),
            "pe_ratio": round(random.uniform(5, 50), 2),
            "week_52_high": round(random.uniform(150, 300), 2),
            "week_52_low": round(random.uniform(10, 100), 2),
            "is_active": 1
        }
        
        additional_stocks.append(stock)
    
    print(f"✓ Generated {count} additional stocks")
    return additional_stocks

def generate_historical_data(symbol, current_price, days=180):
    """
    Generate historical OHLC (Open, High, Low, Close) data for a stock
    
    Args:
        symbol: Stock symbol
        current_price: Current price to work backwards from
        days: Number of days of historical data
    
    Returns:
        DataFrame with columns: date, open, high, low, close, volume
    """
    
    # Generate dates (trading days only - exclude weekends)
    dates = []
    current_date = datetime.now()
    
    while len(dates) < days:
        if current_date.weekday() < 5:  # Monday = 0, Friday = 4
            dates.append(current_date)
        current_date -= timedelta(days=1)
    
    dates.reverse()  # Oldest to newest
    
    # Initialize data
    data = []
    price = current_price
    
    # Work backwards from current price with random walk
    for i in range(len(dates) - 1, -1, -1):
        # Random daily return (mean: 0.05%, std: 1.5%)
        daily_return = np.random.normal(0.0005, 0.015)
        
        # Calculate prices
        if i == len(dates) - 1:
            # Most recent day (today)
            close = current_price
        else:
            # Historical days
            close = price
        
        # Open price (slight variation from previous close)
        open_price = close * (1 + np.random.normal(0, 0.005))
        
        # High and Low (based on volatility)
        volatility = abs(np.random.normal(0, 0.02))
        high = max(open_price, close) * (1 + volatility)
        low = min(open_price, close) * (1 - volatility)
        
        # Ensure logical order: low <= open,close <= high
        high = max(high, open_price, close)
        low = min(low, open_price, close)
        
        # Volume (varies by 20-30% daily)
        base_volume = random.randint(1000000, 10000000)
        volume = int(base_volume * (1 + np.random.normal(0, 0.25)))
        volume = max(100000, volume)  # Minimum volume
        
        data.append({
            'date': dates[i],
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(close, 2),
            'volume': volume
        })
        
        # Update price for next iteration (going backwards)
        price = close / (1 + daily_return)
    
    # Reverse to get chronological order
    data.reverse()
    
    df = pd.DataFrame(data)
    return df

def generate_intraday_data(symbol, current_price, minutes=390):
    """
    Generate intraday minute-by-minute data (one trading day)
    
    Args:
        symbol: Stock symbol
        current_price: Current price
        minutes: Number of minutes (390 = full trading day 9:30 AM - 4:00 PM)
    
    Returns:
        DataFrame with minute-by-minute OHLC data
    """
    
    # Trading day: 9:30 AM to 4:00 PM (390 minutes)
    start_time = datetime.now().replace(hour=9, minute=30, second=0, microsecond=0)
    
    data = []
    price = current_price * 0.995  # Start day slightly lower
    
    for i in range(minutes):
        timestamp = start_time + timedelta(minutes=i)
        
        # Random minute-by-minute movement (smaller than daily)
        minute_return = np.random.normal(0, 0.001)
        
        # Calculate prices
        open_price = price
        close = price * (1 + minute_return)
        
        # Intraday volatility
        volatility = abs(np.random.normal(0, 0.002))
        high = max(open_price, close) * (1 + volatility)
        low = min(open_price, close) * (1 - volatility)
        
        # Ensure logical order
        high = max(high, open_price, close)
        low = min(low, open_price, close)
        
        # Lower volume for minute data
        volume = random.randint(1000, 50000)
        
        data.append({
            'date': timestamp,
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(close, 2),
            'volume': volume
        })
        
        price = close
    
    # Adjust last close to match current_price
    if data:
        adjustment_factor = current_price / data[-1]['close']
        for d in data:
            d['open'] *= adjustment_factor
            d['high'] *= adjustment_factor
            d['low'] *= adjustment_factor
            d['close'] *= adjustment_factor
            d['open'] = round(d['open'], 2)
            d['high'] = round(d['high'], 2)
            d['low'] = round(d['low'], 2)
            d['close'] = round(d['close'], 2)
    
    return pd.DataFrame(data)