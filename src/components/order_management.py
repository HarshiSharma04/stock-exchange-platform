"""
Order Management System
Handles buy/sell orders, order history, and execution
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

class OrderManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def place_order(self, symbol, order_type, quantity, price, order_mode="MARKET"):
        """Place a new order"""
        try:
            # Validate stock exists
            stock = self.db.get_stock_by_symbol(symbol)
            if not stock:
                return False, "Stock not found"
            
            # For market orders, use current price
            if order_mode == "MARKET":
                price = stock['current_price']
            
            # Insert order
            self.db.cursor.execute("""
                INSERT INTO orders (symbol, order_type, quantity, price, order_status, order_date)
                VALUES (?, ?, ?, ?, 'PENDING', ?)
            """, (symbol, order_type, quantity, price, datetime.now()))
            
            self.db.conn.commit()
            order_id = self.db.cursor.lastrowid
            
            return True, f"Order placed successfully! Order ID: {order_id}"
        
        except Exception as e:
            return False, f"Error placing order: {str(e)}"
    
    def execute_order(self, order_id):
        """Execute a pending order"""
        try:
            # Get order details
            self.db.cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
            order = self.db.cursor.fetchone()
            
            if not order:
                return False, "Order not found"
            
            if order[6] != 'PENDING':  # order_status
                return False, "Order is not pending"
            
            symbol = order[1]
            order_type = order[2]
            quantity = order[3]
            price = order[4]
            
            # Update order status
            self.db.cursor.execute("""
                UPDATE orders 
                SET order_status = 'EXECUTED', executed_date = ?
                WHERE order_id = ?
            """, (datetime.now(), order_id))
            
            # Create or update position
            self.db.cursor.execute("""
                SELECT * FROM positions WHERE symbol = ? AND status = 'OPEN'
            """, (symbol,))
            
            existing_position = self.db.cursor.fetchone()
            
            if order_type == 'BUY':
                if existing_position:
                    # Update existing position
                    pos_id = existing_position[0]
                    old_qty = existing_position[2]
                    old_price = existing_position[3]
                    
                    new_qty = old_qty + quantity
                    new_avg_price = ((old_qty * old_price) + (quantity * price)) / new_qty
                    
                    self.db.cursor.execute("""
                        UPDATE positions 
                        SET quantity = ?, entry_price = ?
                        WHERE position_id = ?
                    """, (new_qty, new_avg_price, pos_id))
                else:
                    # Create new position
                    self.db.cursor.execute("""
                        INSERT INTO positions (symbol, quantity, entry_price, current_price, position_type, entry_date, status)
                        VALUES (?, ?, ?, ?, 'LONG', ?, 'OPEN')
                    """, (symbol, quantity, price, price, datetime.now()))
            
            elif order_type == 'SELL':
                if existing_position:
                    pos_qty = existing_position[2]
                    
                    if quantity >= pos_qty:
                        # Close position
                        self.db.cursor.execute("""
                            UPDATE positions 
                            SET status = 'CLOSED', quantity = 0
                            WHERE position_id = ?
                        """, (existing_position[0],))
                    else:
                        # Reduce position
                        self.db.cursor.execute("""
                            UPDATE positions 
                            SET quantity = ?
                            WHERE position_id = ?
                        """, (pos_qty - quantity, existing_position[0]))
            
            self.db.conn.commit()
            return True, "Order executed successfully!"
        
        except Exception as e:
            return False, f"Error executing order: {str(e)}"
    
    def cancel_order(self, order_id):
        """Cancel a pending order"""
        try:
            self.db.cursor.execute("""
                UPDATE orders 
                SET order_status = 'CANCELLED'
                WHERE order_id = ? AND order_status = 'PENDING'
            """, (order_id,))
            
            self.db.conn.commit()
            
            if self.db.cursor.rowcount > 0:
                return True, "Order cancelled successfully!"
            else:
                return False, "Order not found or already executed"
        
        except Exception as e:
            return False, f"Error cancelling order: {str(e)}"
    
    def get_all_orders(self):
        """Get all orders"""
        query = "SELECT * FROM orders ORDER BY order_date DESC"
        return pd.read_sql_query(query, self.db.conn)
    
    def get_pending_orders(self):
        """Get pending orders"""
        query = "SELECT * FROM orders WHERE order_status = 'PENDING' ORDER BY order_date DESC"
        return pd.read_sql_query(query, self.db.conn)

def render_order_management(db_manager):
    """Render the Order Management System interface"""
    
    st.title("📋 Order Management System")
    st.markdown("---")
    
    order_manager = OrderManager(db_manager)
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Place Order", "⏳ Pending Orders", "📜 Order History", "📊 Order Analytics"])
    
    with tab1:
        st.subheader("Place New Order")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Get all stocks
            stocks_df = db_manager.get_all_stocks()
            stock_options = stocks_df['symbol'].tolist()
            
            selected_symbol = st.selectbox(
                "Select Stock",
                stock_options,
                index=0
            )
            
            # Show stock details
            if selected_symbol:
                stock = db_manager.get_stock_by_symbol(selected_symbol)
                
                st.info(f"""
                **{stock['company_name']}**  
                Current Price: ${stock['current_price']:.2f}  
                Day Change: {stock['day_change_percent']:.2f}%
                """)
        
        with col2:
            order_type = st.radio("Order Type", ["BUY", "SELL"])
            order_mode = st.radio("Order Mode", ["MARKET", "LIMIT"])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            quantity = st.number_input("Quantity", min_value=1, value=10, step=1)
        
        with col2:
            if order_mode == "LIMIT":
                limit_price = st.number_input(
                    "Limit Price ($)", 
                    min_value=0.01, 
                    value=float(stock['current_price']),
                    step=0.01
                )
            else:
                limit_price = stock['current_price']
                st.metric("Market Price", f"${limit_price:.2f}")
        
        with col3:
            total_value = quantity * limit_price
            st.metric("Total Value", f"${total_value:.2f}")
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            if st.button("🚀 Place Order", type="primary", use_container_width=True):
                success, message = order_manager.place_order(
                    selected_symbol, 
                    order_type, 
                    quantity, 
                    limit_price,
                    order_mode
                )
                
                if success:
                    st.success(message)
                    # Auto-execute market orders
                    if order_mode == "MARKET":
                        orders_df = order_manager.get_pending_orders()
                        if not orders_df.empty:
                            latest_order_id = orders_df.iloc[0]['order_id']
                            exec_success, exec_msg = order_manager.execute_order(latest_order_id)
                            if exec_success:
                                st.success("✓ Order executed immediately!")
                    st.rerun()
                else:
                    st.error(message)
        
        with col2:
            if st.button("🔄 Reset", use_container_width=True):
                st.rerun()
    
    with tab2:
        st.subheader("Pending Orders")
        
        pending_orders = order_manager.get_pending_orders()
        
        if pending_orders.empty:
            st.info("No pending orders")
        else:
            st.metric("Total Pending Orders", len(pending_orders))
            
            for idx, order in pending_orders.iterrows():
                with st.expander(f"Order #{order['order_id']} - {order['symbol']} {order['order_type']}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write(f"**Symbol:** {order['symbol']}")
                        st.write(f"**Type:** {order['order_type']}")
                        st.write(f"**Quantity:** {order['quantity']}")
                    
                    with col2:
                        st.write(f"**Price:** ${order['price']:.2f}")
                        st.write(f"**Total:** ${order['price'] * order['quantity']:.2f}")
                        st.write(f"**Date:** {order['order_date'][:19]}")
                    
                    with col3:
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            if st.button("✓ Execute", key=f"exec_{order['order_id']}"):
                                success, msg = order_manager.execute_order(order['order_id'])
                                if success:
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.error(msg)
                        
                        with col_b:
                            if st.button("✗ Cancel", key=f"cancel_{order['order_id']}"):
                                success, msg = order_manager.cancel_order(order['order_id'])
                                if success:
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.error(msg)
    
    with tab3:
        st.subheader("Order History")
        
        all_orders = order_manager.get_all_orders()
        
        if all_orders.empty:
            st.info("No order history")
        else:
            # Filters
            col1, col2, col3 = st.columns(3)
            
            with col1:
                status_filter = st.selectbox(
                    "Filter by Status",
                    ["All"] + all_orders['order_status'].unique().tolist()
                )
            
            with col2:
                type_filter = st.selectbox(
                    "Filter by Type",
                    ["All"] + all_orders['order_type'].unique().tolist()
                )
            
            with col3:
                date_range = st.selectbox(
                    "Date Range",
                    ["All Time", "Today", "Last 7 Days", "Last 30 Days"]
                )
            
            # Apply filters
            filtered_orders = all_orders.copy()
            
            if status_filter != "All":
                filtered_orders = filtered_orders[filtered_orders['order_status'] == status_filter]
            
            if type_filter != "All":
                filtered_orders = filtered_orders[filtered_orders['order_type'] == type_filter]
            
            # Display metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Orders", len(filtered_orders))
            
            with col2:
                executed = len(filtered_orders[filtered_orders['order_status'] == 'EXECUTED'])
                st.metric("Executed", executed)
            
            with col3:
                pending = len(filtered_orders[filtered_orders['order_status'] == 'PENDING'])
                st.metric("Pending", pending)
            
            with col4:
                cancelled = len(filtered_orders[filtered_orders['order_status'] == 'CANCELLED'])
                st.metric("Cancelled", cancelled)
            
            st.markdown("---")
            
            # Display table
            display_df = filtered_orders[[
                'order_id', 'symbol', 'order_type', 'quantity', 
                'price', 'order_status', 'order_date'
            ]].copy()
            
            display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
            display_df['order_date'] = pd.to_datetime(display_df['order_date']).dt.strftime('%Y-%m-%d %H:%M')
            
            st.dataframe(display_df, use_container_width=True, height=400)
    
    with tab4:
        st.subheader("Order Analytics")
        
        all_orders = order_manager.get_all_orders()
        
        if all_orders.empty:
            st.info("No order data available")
        else:
            col1, col2 = st.columns(2)
            
            with col1:
                # Order status distribution
                status_dist = all_orders['order_status'].value_counts()
                fig_status = px.pie(
                    values=status_dist.values,
                    names=status_dist.index,
                    title="Order Status Distribution"
                )
                st.plotly_chart(fig_status, use_container_width=True)
            
            with col2:
                # Buy vs Sell
                type_dist = all_orders['order_type'].value_counts()
                fig_type = px.bar(
                    x=type_dist.index,
                    y=type_dist.values,
                    title="Buy vs Sell Orders",
                    labels={'x': 'Order Type', 'y': 'Count'}
                )
                st.plotly_chart(fig_type, use_container_width=True)
            
            # Most traded stocks
            st.markdown("### Most Traded Stocks")
            most_traded = all_orders.groupby('symbol').agg({
                'order_id': 'count',
                'quantity': 'sum'
            }).reset_index()
            most_traded.columns = ['Symbol', 'Order Count', 'Total Quantity']
            most_traded = most_traded.sort_values('Order Count', ascending=False).head(10)
            
            fig_traded = px.bar(
                most_traded,
                x='Symbol',
                y='Order Count',
                title="Top 10 Most Traded Stocks",
                hover_data=['Total Quantity']
            )
            st.plotly_chart(fig_traded, use_container_width=True)