"""
Database Manager for Trading System
Handles all database operations including stock list, positions, and risk data
"""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import os

class DatabaseManager:
    def __init__(self, db_path: str = "data/trading_system.db"):
        """Initialize database connection and create tables if they don't exist"""
        self.db_path = db_path
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_tables()
        
    def _connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.cursor = self.conn.cursor()
            print(f"✓ Database connected: {self.db_path}")
        except sqlite3.Error as e:
            print(f"✗ Database connection error: {e}")
            raise
    
    def _create_tables(self):
        """Create all necessary tables for the trading system"""
        
        # Stock List Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_list (
                symbol TEXT PRIMARY KEY,
                company_name TEXT NOT NULL,
                sector TEXT,
                industry TEXT,
                market_cap REAL,
                current_price REAL,
                day_change REAL,
                day_change_percent REAL,
                volume INTEGER,
                avg_volume INTEGER,
                pe_ratio REAL,
                week_52_high REAL,
                week_52_low REAL,
                is_active BOOLEAN DEFAULT 1,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Positions Table (for PMS - Position Management System)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                position_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                entry_price REAL NOT NULL,
                current_price REAL,
                position_type TEXT CHECK(position_type IN ('LONG', 'SHORT')),
                entry_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                pnl REAL DEFAULT 0,
                pnl_percent REAL DEFAULT 0,
                status TEXT DEFAULT 'OPEN' CHECK(status IN ('OPEN', 'CLOSED')),
                FOREIGN KEY (symbol) REFERENCES stock_list(symbol)
            )
        """)
        
        # Orders Table (for Order Management)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                order_type TEXT CHECK(order_type IN ('BUY', 'SELL')),
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                order_status TEXT DEFAULT 'PENDING' CHECK(order_status IN ('PENDING', 'EXECUTED', 'CANCELLED')),
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                executed_date TIMESTAMP,
                FOREIGN KEY (symbol) REFERENCES stock_list(symbol)
            )
        """)
        
        # Risk Management Table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS risk_metrics (
                metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT,
                max_position_size INTEGER,
                stop_loss_percent REAL,
                take_profit_percent REAL,
                risk_per_trade REAL,
                max_daily_loss REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (symbol) REFERENCES stock_list(symbol)
            )
        """)
        
        self.conn.commit()
        print("✓ All tables created successfully")
    
    def insert_stock(self, stock_data: Dict):
        """Insert a single stock into the database"""
        try:
            self.cursor.execute("""
                INSERT OR REPLACE INTO stock_list 
                (symbol, company_name, sector, industry, market_cap, current_price, 
                day_change, day_change_percent, volume, avg_volume, pe_ratio, 
                week_52_high, week_52_low, is_active, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                stock_data['symbol'],
                stock_data['company_name'],
                stock_data['sector'],
                stock_data['industry'],
                stock_data['market_cap'],
                stock_data['current_price'],
                stock_data['day_change'],
                stock_data['day_change_percent'],
                stock_data['volume'],
                stock_data['avg_volume'],
                stock_data['pe_ratio'],
                stock_data['week_52_high'],
                stock_data['week_52_low'],
                stock_data.get('is_active', 1),
                datetime.now()
            ))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"✗ Error inserting stock {stock_data['symbol']}: {e}")
            return False
    
    def bulk_insert_stocks(self, stocks_list: List[Dict]):
        """Insert multiple stocks at once"""
        success_count = 0
        for stock in stocks_list:
            if self.insert_stock(stock):
                success_count += 1
        print(f"✓ Inserted {success_count}/{len(stocks_list)} stocks")
        return success_count
    
    def get_all_stocks(self) -> pd.DataFrame:
        """Retrieve all active stocks as a DataFrame"""
        query = "SELECT * FROM stock_list WHERE is_active = 1 ORDER BY symbol"
        df = pd.read_sql_query(query, self.conn)
        return df
    
    def get_stock_by_symbol(self, symbol: str) -> Optional[Dict]:
        """Get details of a specific stock"""
        self.cursor.execute("SELECT * FROM stock_list WHERE symbol = ?", (symbol,))
        row = self.cursor.fetchone()
        if row:
            columns = [description[0] for description in self.cursor.description]
            return dict(zip(columns, row))
        return None
    
    def update_stock_price(self, symbol: str, new_price: float):
        """Update stock price and calculate changes"""
        stock = self.get_stock_by_symbol(symbol)
        if stock:
            old_price = stock['current_price']
            day_change = new_price - old_price
            day_change_percent = (day_change / old_price) * 100 if old_price > 0 else 0
            
            self.cursor.execute("""
                UPDATE stock_list 
                SET current_price = ?, day_change = ?, day_change_percent = ?, last_updated = ?
                WHERE symbol = ?
            """, (new_price, day_change, day_change_percent, datetime.now(), symbol))
            self.conn.commit()
            return True
        return False
    
    def search_stocks(self, search_term: str) -> pd.DataFrame:
        """Search stocks by symbol or company name"""
        query = """
            SELECT * FROM stock_list 
            WHERE (symbol LIKE ? OR company_name LIKE ?) AND is_active = 1
            ORDER BY symbol
        """
        search_pattern = f"%{search_term}%"
        df = pd.read_sql_query(query, self.conn, params=(search_pattern, search_pattern))
        return df
    
    def filter_stocks_by_sector(self, sector: str) -> pd.DataFrame:
        """Filter stocks by sector"""
        query = "SELECT * FROM stock_list WHERE sector = ? AND is_active = 1 ORDER BY symbol"
        df = pd.read_sql_query(query, self.conn, params=(sector,))
        return df
    
    def get_all_sectors(self) -> List[str]:
        """Get list of all unique sectors"""
        self.cursor.execute("SELECT DISTINCT sector FROM stock_list WHERE is_active = 1 ORDER BY sector")
        return [row[0] for row in self.cursor.fetchall()]
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("✓ Database connection closed")
    
    def __del__(self):
        """Destructor to ensure connection is closed"""
        self.close()