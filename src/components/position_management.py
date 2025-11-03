"""
Position Management System
Tracks open positions, calculates P&L, manages portfolio
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

class PositionManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_all_positions(self):
        """Get all positions with current prices and P&L"""
        query = """
            SELECT p.*, s.current_price as latest_price, s.company_name, s.sector
            FROM positions p
            LEFT JOIN stock_list s ON p.symbol = s.symbol
            ORDER BY p.entry_date DESC
        """
        df = pd.read_sql_query(query, self.db.conn)
        
        if not df.empty:
            # Calculate P&L
            df['current_value'] = df['quantity'] * df['latest_price']
            df['invested_value'] = df['quantity'] * df['entry_price']
            df['pnl'] = df['current_value'] - df['invested_value']
            df['pnl_percent'] = (df['pnl'] / df['invested_value']) * 100
        
        return df
    
    def get_open_positions(self):
        """Get only open positions"""
        df = self.get_all_positions()
        return df[df['status'] == 'OPEN'] if not df.empty else df
    
    def update_position_prices(self):
        """Update current prices for all open positions"""
        open_positions = self.get_open_positions()
        
        for idx, pos in open_positions.iterrows():
            stock = self.db.get_stock_by_symbol(pos['symbol'])
            if stock:
                current_price = stock['current_price']
                pnl = (current_price - pos['entry_price']) * pos['quantity']
                pnl_percent = (pnl / (pos['entry_price'] * pos['quantity'])) * 100
                
                self.db.cursor.execute("""
                    UPDATE positions 
                    SET current_price = ?, pnl = ?, pnl_percent = ?
                    WHERE position_id = ?
                """, (current_price, pnl, pnl_percent, pos['position_id']))
        
        self.db.conn.commit()
    
    def close_position(self, position_id, close_price=None):
        """Close a position"""
        try:
            self.db.cursor.execute(
                "SELECT * FROM positions WHERE position_id = ?", 
                (position_id,)
            )
            position = self.db.cursor.fetchone()
            
            if not position:
                return False, "Position not found"
            
            if close_price is None:
                stock = self.db.get_stock_by_symbol(position[1])
                close_price = stock['current_price']
            
            # Calculate final P&L
            quantity = position[2]
            entry_price = position[3]
            final_pnl = (close_price - entry_price) * quantity
            final_pnl_percent = (final_pnl / (entry_price * quantity)) * 100
            
            self.db.cursor.execute("""
                UPDATE positions 
                SET status = 'CLOSED', current_price = ?, pnl = ?, pnl_percent = ?
                WHERE position_id = ?
            """, (close_price, final_pnl, final_pnl_percent, position_id))
            
            self.db.conn.commit()
            return True, f"Position closed with P&L: ${final_pnl:.2f} ({final_pnl_percent:.2f}%)"
        
        except Exception as e:
            return False, f"Error closing position: {str(e)}"
    
    def get_portfolio_summary(self):
        """Get portfolio summary statistics"""
        positions = self.get_open_positions()
        
        if positions.empty:
            return {
                'total_positions': 0,
                'total_invested': 0,
                'current_value': 0,
                'total_pnl': 0,
                'total_pnl_percent': 0,
                'best_performer': None,
                'worst_performer': None
            }
        
        total_invested = positions['invested_value'].sum()
        current_value = positions['current_value'].sum()
        total_pnl = positions['pnl'].sum()
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        best = positions.loc[positions['pnl_percent'].idxmax()] if len(positions) > 0 else None
        worst = positions.loc[positions['pnl_percent'].idxmin()] if len(positions) > 0 else None
        
        return {
            'total_positions': len(positions),
            'total_invested': total_invested,
            'current_value': current_value,
            'total_pnl': total_pnl,
            'total_pnl_percent': total_pnl_percent,
            'best_performer': best,
            'worst_performer': worst
        }

def render_position_management(db_manager):
    """Render the Position Management System interface"""
    
    st.title("💼 Position Management System")
    st.markdown("---")
    
    pos_manager = PositionManager(db_manager)
    
    # Update prices
    if st.button("🔄 Refresh Prices"):
        with st.spinner("Updating position prices..."):
            pos_manager.update_position_prices()
            st.success("Prices updated!")
            st.rerun()
    
    # Get portfolio summary
    summary = pos_manager.get_portfolio_summary()
    
    # Display summary metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Open Positions", summary['total_positions'])
    
    with col2:
        st.metric("Total Invested", f"${summary['total_invested']:,.2f}")
    
    with col3:
        st.metric("Current Value", f"${summary['current_value']:,.2f}")
    
    with col4:
        pnl_color = "normal" if summary['total_pnl'] >= 0 else "inverse"
        st.metric(
            "Total P&L", 
            f"${summary['total_pnl']:,.2f}",
            delta=f"{summary['total_pnl_percent']:.2f}%"
        )
    
    with col5:
        roi = summary['total_pnl_percent']
        st.metric("ROI", f"{roi:.2f}%")
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Open Positions", "📜 Closed Positions", "📈 Performance", "🎯 Allocation"])
    
    with tab1:
        st.subheader("Open Positions")
        
        open_positions = pos_manager.get_open_positions()
        
        if open_positions.empty:
            st.info("No open positions. Place some orders to create positions!")
        else:
            # Display each position
            for idx, pos in open_positions.iterrows():
                pnl_color = "🟢" if pos['pnl'] >= 0 else "🔴"
                
                with st.expander(f"{pnl_color} {pos['symbol']} - {pos['company_name'][:40]}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("#### Position Details")
                        st.write(f"**Quantity:** {pos['quantity']}")
                        st.write(f"**Entry Price:** ${pos['entry_price']:.2f}")
                        st.write(f"**Current Price:** ${pos['latest_price']:.2f}")
                        st.write(f"**Position Type:** {pos['position_type']}")
                        st.write(f"**Entry Date:** {pos['entry_date'][:10]}")
                    
                    with col2:
                        st.markdown("#### Financial Summary")
                        st.write(f"**Invested Value:** ${pos['invested_value']:,.2f}")
                        st.write(f"**Current Value:** ${pos['current_value']:,.2f}")
                        st.write(f"**P&L:** ${pos['pnl']:,.2f}")
                        st.write(f"**P&L %:** {pos['pnl_percent']:.2f}%")
                        
                        # Days held
                        entry_date = pd.to_datetime(pos['entry_date'])
                        days_held = (datetime.now() - entry_date).days
                        st.write(f"**Days Held:** {days_held}")
                    
                    with col3:
                        st.markdown("#### Actions")
                        
                        # Close position button
                        if st.button(f"🔒 Close Position", key=f"close_{pos['position_id']}"):
                            success, msg = pos_manager.close_position(pos['position_id'])
                            if success:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                        
                        # Additional info
                        st.info(f"**Sector:** {pos['sector']}")
                        
                        # Price change indicator
                        price_change = ((pos['latest_price'] - pos['entry_price']) / pos['entry_price']) * 100
                        if price_change >= 0:
                            st.success(f"↑ +{price_change:.2f}% from entry")
                        else:
                            st.error(f"↓ {price_change:.2f}% from entry")
            
            # Summary table
            st.markdown("---")
            st.subheader("Positions Summary Table")
            
            display_df = open_positions[[
                'symbol', 'company_name', 'quantity', 'entry_price', 
                'latest_price', 'invested_value', 'current_value', 'pnl', 'pnl_percent'
            ]].copy()
            
            display_df.columns = [
                'Symbol', 'Company', 'Qty', 'Entry Price', 
                'Current Price', 'Invested', 'Current Value', 'P&L', 'P&L%'
            ]
            
            # Format currency columns
            for col in ['Entry Price', 'Current Price', 'Invested', 'Current Value', 'P&L']:
                display_df[col] = display_df[col].apply(lambda x: f"${x:,.2f}")
            
            display_df['P&L%'] = display_df['P&L%'].apply(lambda x: f"{x:.2f}%")
            
            st.dataframe(display_df, use_container_width=True)
    
    with tab2:
        st.subheader("Closed Positions")
        
        all_positions = pos_manager.get_all_positions()
        closed_positions = all_positions[all_positions['status'] == 'CLOSED'] if not all_positions.empty else pd.DataFrame()
        
        if closed_positions.empty:
            st.info("No closed positions yet")
        else:
            # Summary metrics for closed positions
            total_closed_pnl = closed_positions['pnl'].sum()
            avg_pnl_percent = closed_positions['pnl_percent'].mean()
            winning_trades = len(closed_positions[closed_positions['pnl'] > 0])
            losing_trades = len(closed_positions[closed_positions['pnl'] < 0])
            win_rate = (winning_trades / len(closed_positions) * 100) if len(closed_positions) > 0 else 0
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Closed", len(closed_positions))
            
            with col2:
                st.metric("Realized P&L", f"${total_closed_pnl:,.2f}")
            
            with col3:
                st.metric("Win Rate", f"{win_rate:.1f}%")
            
            with col4:
                st.metric("Avg Return", f"{avg_pnl_percent:.2f}%")
            
            st.markdown("---")
            
            # Display table
            display_df = closed_positions[[
                'symbol', 'company_name', 'quantity', 'entry_price', 
                'current_price', 'pnl', 'pnl_percent', 'entry_date'
            ]].copy()
            
            display_df.columns = [
                'Symbol', 'Company', 'Qty', 'Entry Price', 
                'Exit Price', 'P&L', 'P&L%', 'Entry Date'
            ]
            
            # Format columns
            for col in ['Entry Price', 'Exit Price', 'P&L']:
                display_df[col] = display_df[col].apply(lambda x: f"${x:,.2f}")
            
            display_df['P&L%'] = display_df['P&L%'].apply(lambda x: f"{x:.2f}%")
            display_df['Entry Date'] = pd.to_datetime(display_df['Entry Date']).dt.strftime('%Y-%m-%d')
            
            st.dataframe(display_df, use_container_width=True)
    
    with tab3:
        st.subheader("Performance Analytics")
        
        open_positions = pos_manager.get_open_positions()
        
        if open_positions.empty:
            st.info("No position data available")
        else:
            col1, col2 = st.columns(2)
            
            with col1:
                # P&L Distribution
                fig_pnl = px.bar(
                    open_positions.sort_values('pnl', ascending=False),
                    x='symbol',
                    y='pnl',
                    title='P&L by Position',
                    labels={'pnl': 'P&L ($)', 'symbol': 'Symbol'},
                    color='pnl',
                    color_continuous_scale=['red', 'yellow', 'green']
                )
                st.plotly_chart(fig_pnl, use_container_width=True)
            
            with col2:
                # P&L Percentage
                fig_pnl_pct = px.bar(
                    open_positions.sort_values('pnl_percent', ascending=False),
                    x='symbol',
                    y='pnl_percent',
                    title='Return % by Position',
                    labels={'pnl_percent': 'Return %', 'symbol': 'Symbol'},
                    color='pnl_percent',
                    color_continuous_scale=['red', 'yellow', 'green']
                )
                st.plotly_chart(fig_pnl_pct, use_container_width=True)
            
            # Best and worst performers
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 🏆 Best Performers")
                best = open_positions.nlargest(5, 'pnl_percent')
                for idx, pos in best.iterrows():
                    st.success(f"**{pos['symbol']}**: +{pos['pnl_percent']:.2f}% (${pos['pnl']:,.2f})")
            
            with col2:
                st.markdown("### 📉 Worst Performers")
                worst = open_positions.nsmallest(5, 'pnl_percent')
                for idx, pos in worst.iterrows():
                    st.error(f"**{pos['symbol']}**: {pos['pnl_percent']:.2f}% (${pos['pnl']:,.2f})")
    
    with tab4:
        st.subheader("Portfolio Allocation")
        
        open_positions = pos_manager.get_open_positions()
        
        if open_positions.empty:
            st.info("No position data available")
        else:
            col1, col2 = st.columns(2)
            
            with col1:
                # Allocation by value
                fig_alloc = px.pie(
                    open_positions,
                    values='current_value',
                    names='symbol',
                    title='Portfolio Allocation by Value'
                )
                st.plotly_chart(fig_alloc, use_container_width=True)
            
            with col2:
                # Allocation by sector
                sector_alloc = open_positions.groupby('sector')['current_value'].sum().reset_index()
                fig_sector = px.pie(
                    sector_alloc,
                    values='current_value',
                    names='sector',
                    title='Portfolio Allocation by Sector'
                )
                st.plotly_chart(fig_sector, use_container_width=True)
            
            # Concentration risk
            st.markdown("### 📊 Concentration Analysis")
            
            open_positions['weight'] = (open_positions['current_value'] / open_positions['current_value'].sum()) * 100
            
            display_df = open_positions[['symbol', 'company_name', 'current_value', 'weight', 'sector']].copy()
            display_df = display_df.sort_values('weight', ascending=False)
            display_df['current_value'] = display_df['current_value'].apply(lambda x: f"${x:,.2f}")
            display_df['weight'] = display_df['weight'].apply(lambda x: f"{x:.2f}%")
            display_df.columns = ['Symbol', 'Company', 'Value', 'Weight', 'Sector']
            
            st.dataframe(display_df, use_container_width=True)
            
            # Concentration warnings
            max_weight = open_positions['weight'].max()
            if max_weight > 30:
                st.warning(f"⚠️ High concentration risk! {open_positions.loc[open_positions['weight'].idxmax(), 'symbol']} represents {max_weight:.1f}% of portfolio")