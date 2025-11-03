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