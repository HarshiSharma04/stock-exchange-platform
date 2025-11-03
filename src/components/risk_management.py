"""
Risk Management System
Monitors and manages trading risks, sets limits, alerts
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np

class RiskManager:
    def __init__(self, db_manager):
        self.db = db_manager
        
        # Default risk parameters
        self.default_params = {
            'max_position_size': 10000,
            'stop_loss_percent': 5.0,
            'take_profit_percent': 15.0,
            'risk_per_trade': 2.0,
            'max_daily_loss': 1000,
            'max_portfolio_risk': 10.0,
            'max_sector_exposure': 30.0
        }
    
    def get_risk_metrics(self, symbol=None):
        """Get risk metrics for a symbol or all"""
        if symbol:
            query = "SELECT * FROM risk_metrics WHERE symbol = ? ORDER BY timestamp DESC LIMIT 1"
            df = pd.read_sql_query(query, self.db.conn, params=(symbol,))
        else:
            query = "SELECT * FROM risk_metrics ORDER BY timestamp DESC"
            df = pd.read_sql_query(query, self.db.conn)
        
        return df
    
    def set_risk_params(self, symbol, params):
        """Set risk parameters for a stock"""
        try:
            self.db.cursor.execute("""
                INSERT INTO risk_metrics 
                (symbol, max_position_size, stop_loss_percent, take_profit_percent, 
                 risk_per_trade, max_daily_loss, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                symbol,
                params['max_position_size'],
                params['stop_loss_percent'],
                params['take_profit_percent'],
                params['risk_per_trade'],
                params['max_daily_loss'],
                datetime.now()
            ))
            
            self.db.conn.commit()
            return True, "Risk parameters saved successfully"
        
        except Exception as e:
            return False, f"Error saving risk parameters: {str(e)}"
    
    def calculate_position_risk(self, position):
        """Calculate risk metrics for a position"""
        entry_price = position['entry_price']
        current_price = position['latest_price']
        quantity = position['quantity']
        
        # Get risk parameters
        risk_params = self.get_risk_metrics(position['symbol'])
        
        if risk_params.empty:
            stop_loss_pct = self.default_params['stop_loss_percent']
            take_profit_pct = self.default_params['take_profit_percent']
        else:
            stop_loss_pct = risk_params.iloc[0]['stop_loss_percent']
            take_profit_pct = risk_params.iloc[0]['take_profit_percent']
        
        # Calculate levels
        stop_loss_price = entry_price * (1 - stop_loss_pct / 100)
        take_profit_price = entry_price * (1 + take_profit_pct / 100)
        
        # Risk amount
        risk_amount = (entry_price - stop_loss_price) * quantity
        potential_profit = (take_profit_price - entry_price) * quantity
        risk_reward_ratio = potential_profit / risk_amount if risk_amount > 0 else 0
        
        # Distance to stop loss
        distance_to_stop = ((current_price - stop_loss_price) / current_price) * 100
        distance_to_target = ((take_profit_price - current_price) / current_price) * 100
        
        return {
            'stop_loss_price': stop_loss_price,
            'take_profit_price': take_profit_price,
            'risk_amount': risk_amount,
            'potential_profit': potential_profit,
            'risk_reward_ratio': risk_reward_ratio,
            'distance_to_stop': distance_to_stop,
            'distance_to_target': distance_to_target,
            'at_risk': current_price <= stop_loss_price
        }
    
    def check_portfolio_risk(self):
        """Check overall portfolio risk"""
        from components.position_management import PositionManager
        pos_manager = PositionManager(self.db)
        
        positions = pos_manager.get_open_positions()
        summary = pos_manager.get_portfolio_summary()
        
        if positions.empty:
            return {
                'total_risk': 0,
                'portfolio_risk_percent': 0,
                'positions_at_risk': 0,
                'risk_alerts': []
            }
        
        total_risk = 0
        positions_at_risk = 0
        risk_alerts = []
        
        for idx, pos in positions.iterrows():
            risk = self.calculate_position_risk(pos)
            total_risk += risk['risk_amount']
            
            if risk['at_risk']:
                positions_at_risk += 1
                risk_alerts.append(f"⚠️ {pos['symbol']} is at/below stop loss level")
            
            # Check for positions near stop loss
            if risk['distance_to_stop'] < 2:
                risk_alerts.append(f"🔔 {pos['symbol']} is within 2% of stop loss")
        
        portfolio_value = summary['current_value']
        portfolio_risk_percent = (total_risk / portfolio_value * 100) if portfolio_value > 0 else 0
        
        # Check sector concentration
        sector_exposure = positions.groupby('sector')['current_value'].sum() / portfolio_value * 100
        for sector, exposure in sector_exposure.items():
            if exposure > self.default_params['max_sector_exposure']:
                risk_alerts.append(f"⚠️ High sector concentration: {sector} ({exposure:.1f}%)")
        
        return {
            'total_risk': total_risk,
            'portfolio_risk_percent': portfolio_risk_percent,
            'positions_at_risk': positions_at_risk,
            'risk_alerts': risk_alerts
        }
    
    def calculate_position_size(self, symbol, entry_price, risk_percent=None):
        """Calculate optimal position size based on risk"""
        if risk_percent is None:
            risk_percent = self.default_params['risk_per_trade']
        
        from components.position_management import PositionManager
        pos_manager = PositionManager(self.db)
        summary = pos_manager.get_portfolio_summary()
        
        portfolio_value = summary['current_value'] if summary['current_value'] > 0 else 100000
        
        # Amount to risk
        risk_amount = portfolio_value * (risk_percent / 100)
        
        # Get stop loss
        risk_params = self.get_risk_metrics(symbol)
        stop_loss_pct = risk_params.iloc[0]['stop_loss_percent'] if not risk_params.empty else self.default_params['stop_loss_percent']
        
        # Calculate position size
        risk_per_share = entry_price * (stop_loss_pct / 100)
        position_size = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0
        
        # Check against max position size
        max_size_param = self.default_params['max_position_size']
        max_shares = int(max_size_param / entry_price)
        
        position_size = min(position_size, max_shares)
        
        return {
            'recommended_shares': position_size,
            'position_value': position_size * entry_price,
            'risk_amount': risk_amount,
            'stop_loss_price': entry_price * (1 - stop_loss_pct / 100)
        }

def render_risk_management(db_manager):
    """Render the Risk Management System interface"""
    
    st.title("⚠️ Risk Management System")
    st.markdown("---")
    
    risk_manager = RiskManager(db_manager)
    
    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Portfolio Risk", 
        "📊 Position Risk", 
        "⚙️ Risk Settings", 
        "🧮 Position Sizer",
        "📈 Risk Analytics"
    ])
    
    with tab1:
        st.subheader("Portfolio Risk Overview")
        
        portfolio_risk = risk_manager.check_portfolio_risk()
        
        # Risk metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Risk", f"${portfolio_risk['total_risk']:,.2f}")
        
        with col2:
            risk_pct = portfolio_risk['portfolio_risk_percent']
            risk_color = "🟢" if risk_pct < 5 else "🟡" if risk_pct < 10 else "🔴"
            st.metric("Portfolio Risk %", f"{risk_pct:.2f}% {risk_color}")
        
        with col3:
            st.metric("Positions at Risk", portfolio_risk['positions_at_risk'])
        
        with col4:
            st.metric("Risk Alerts", len(portfolio_risk['risk_alerts']))
        
        st.markdown("---")
        
        # Risk alerts
        if portfolio_risk['risk_alerts']:
            st.markdown("### 🚨 Active Risk Alerts")
            for alert in portfolio_risk['risk_alerts']:
                if "⚠️" in alert:
                    st.warning(alert)
                else:
                    st.info(alert)
        else:
            st.success("✅ No active risk alerts. Portfolio is within risk parameters.")
        
        st.markdown("---")
        
        # Risk limits visualization
        st.markdown("### 📊 Risk Limits Status")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Portfolio risk gauge
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=portfolio_risk['portfolio_risk_percent'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Portfolio Risk %"},
                delta={'reference': risk_manager.default_params['max_portfolio_risk']},
                gauge={
                    'axis': {'range': [None, 15]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 5], 'color': "lightgreen"},
                        {'range': [5, 10], 'color': "yellow"},
                        {'range': [10, 15], 'color': "red"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': risk_manager.default_params['max_portfolio_risk']
                    }
                }
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        with col2:
            # Risk breakdown
            st.markdown("#### Risk Parameters")
            st.info(f"**Max Portfolio Risk:** {risk_manager.default_params['max_portfolio_risk']}%")
            st.info(f"**Risk per Trade:** {risk_manager.default_params['risk_per_trade']}%")
            st.info(f"**Max Daily Loss:** ${risk_manager.default_params['max_daily_loss']:,.2f}")
            st.info(f"**Max Position Size:** ${risk_manager.default_params['max_position_size']:,.2f}")
            st.info(f"**Max Sector Exposure:** {risk_manager.default_params['max_sector_exposure']}%")
    
    with tab2:
        st.subheader("Position Risk Analysis")
        
        from components.position_management import PositionManager
        pos_manager = PositionManager(db_manager)
        positions = pos_manager.get_open_positions()
        
        if positions.empty:
            st.info("No open positions to analyze")
        else:
            # Calculate risk for each position
            for idx, pos in positions.iterrows():
                risk = risk_manager.calculate_position_risk(pos)
                
                # Color based on risk
                if risk['at_risk']:
                    color = "🔴"
                elif risk['distance_to_stop'] < 5:
                    color = "🟡"
                else:
                    color = "🟢"
                
                with st.expander(f"{color} {pos['symbol']} - Risk Analysis"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.markdown("#### Price Levels")
                        st.write(f"**Entry Price:** ${pos['entry_price']:.2f}")
                        st.write(f"**Current Price:** ${pos['latest_price']:.2f}")
                        st.write(f"**Stop Loss:** ${risk['stop_loss_price']:.2f}")
                        st.write(f"**Take Profit:** ${risk['take_profit_price']:.2f}")
                    
                    with col2:
                        st.markdown("#### Risk Metrics")
                        st.write(f"**Risk Amount:** ${risk['risk_amount']:,.2f}")
                        st.write(f"**Potential Profit:** ${risk['potential_profit']:,.2f}")
                        st.write(f"**R:R Ratio:** 1:{risk['risk_reward_ratio']:.2f}")
                        st.write(f"**Distance to Stop:** {risk['distance_to_stop']:.2f}%")
                    
                    with col3:
                        st.markdown("#### Status")
                        
                        if risk['at_risk']:
                            st.error("⚠️ AT/BELOW STOP LOSS!")
                        elif risk['distance_to_stop'] < 2:
                            st.warning("🔔 Near stop loss")
                        else:
                            st.success("✅ Within limits")
                        
                        if pos['latest_price'] >= risk['take_profit_price']:
                            st.success("🎯 Target reached!")
                        
                        # Visual indicator
                        progress = ((pos['latest_price'] - risk['stop_loss_price']) / 
                                  (risk['take_profit_price'] - risk['stop_loss_price']))
                        st.progress(min(max(progress, 0), 1))
                        st.caption(f"Distance to target: {risk['distance_to_target']:.2f}%")
    
    with tab3:
        st.subheader("Risk Settings")
        
        st.markdown("### Global Risk Parameters")
        
        col1, col2 = st.columns(2)
        
        with col1:
            max_pos_size = st.number_input(
    "Max Position Size ($)",
    min_value=0.0,
    max_value=1000000.0,
    value=float(risk_manager.default_params['max_position_size']),
    step=1000.0
)
            
            stop_loss = st.slider(
                "Default Stop Loss (%)",
                min_value=1.0,
                max_value=20.0,
                value=risk_manager.default_params['stop_loss_percent'],
                step=0.5
            )
            
            take_profit = st.slider(
                "Default Take Profit (%)",
                min_value=5.0,
                max_value=50.0,
                value=risk_manager.default_params['take_profit_percent'],
                step=1.0
            )
        
        with col2:
            risk_per_trade = st.slider(
                "Risk per Trade (%)",
                min_value=0.5,
                max_value=5.0,
                value=risk_manager.default_params['risk_per_trade'],
                step=0.1
            )
            
            max_daily_loss = st.number_input(
    "Max Daily Loss ($)",
    min_value=0.0,
    max_value=100000.0,
    value=float(risk_manager.default_params['max_daily_loss']),
    step=100.0
)
            
            max_sector = st.slider(
                "Max Sector Exposure (%)",
                min_value=10.0,
                max_value=50.0,
                value=risk_manager.default_params['max_sector_exposure'],
                step=5.0
            )
        
        if st.button("💾 Save Global Settings"):
            risk_manager.default_params.update({
                'max_position_size': max_pos_size,
                'stop_loss_percent': stop_loss,
                'take_profit_percent': take_profit,
                'risk_per_trade': risk_per_trade,
                'max_daily_loss': max_daily_loss,
                'max_sector_exposure': max_sector
            })
            st.success("✅ Settings saved successfully!")
        
        st.markdown("---")
        st.markdown("### Per-Stock Risk Parameters")
        
        stocks_df = db_manager.get_all_stocks()
        selected_stock = st.selectbox("Select Stock", stocks_df['symbol'].tolist())
        
        if selected_stock:
            col1, col2 = st.columns(2)
            
            with col1:
                stock_max_pos = st.number_input(
                    f"Max Position Size for {selected_stock}",
                    min_value=0.0,
                    max_value=1000000.0,
                    value=float(risk_manager.default_params['max_position_size']),
                    step=1000.0,
                    key="stock_max_pos"
            )
                
                stock_stop = st.slider(
                    f"Stop Loss % for {selected_stock}",
                    min_value=1.0,
                    max_value=20.0,
                    value=risk_manager.default_params['stop_loss_percent'],
                    step=0.5,
                    key="stock_stop"
                )
            
            with col2:
                stock_take = st.slider(
                    f"Take Profit % for {selected_stock}",
                    min_value=5.0,
                    max_value=50.0,
                    value=risk_manager.default_params['take_profit_percent'],
                    step=1.0,
                    key="stock_take"
                )
                
                stock_risk = st.slider(
                    f"Risk per Trade % for {selected_stock}",
                    min_value=0.5,
                    max_value=5.0,
                    value=risk_manager.default_params['risk_per_trade'],
                    step=0.1,
                    key="stock_risk"
                )
            
            if st.button(f"💾 Save Settings for {selected_stock}"):
                params = {
                    'max_position_size': stock_max_pos,
                    'stop_loss_percent': stock_stop,
                    'take_profit_percent': stock_take,
                    'risk_per_trade': stock_risk,
                    'max_daily_loss': risk_manager.default_params['max_daily_loss']
                }
                
                success, msg = risk_manager.set_risk_params(selected_stock, params)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)
    
    with tab4:
        st.subheader("Position Size Calculator")
        
        st.markdown("""
        Calculate optimal position size based on your risk parameters.
        This tool helps you determine how many shares to buy while staying within your risk limits.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            stocks_df = db_manager.get_all_stocks()
            calc_symbol = st.selectbox("Select Stock", stocks_df['symbol'].tolist(), key="calc_stock")
            
            stock = db_manager.get_stock_by_symbol(calc_symbol)
            
            entry_price = st.number_input(
                "Entry Price ($)",
                value=float(stock['current_price']),
                step=0.01,
                key="calc_entry"
            )
            
            risk_percent = st.slider(
                "Risk % of Portfolio",
                min_value=0.5,
                max_value=5.0,
                value=risk_manager.default_params['risk_per_trade'],
                step=0.1,
                key="calc_risk"
            )
        
        with col2:
            st.info(f"""
            **Stock:** {stock['company_name']}  
            **Current Price:** ${stock['current_price']:.2f}  
            **Sector:** {stock['sector']}
            """)
        
        if st.button("🧮 Calculate Position Size", use_container_width=True):
            result = risk_manager.calculate_position_size(calc_symbol, entry_price, risk_percent)
            
            st.markdown("---")
            st.markdown("### 📊 Recommended Position")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Shares to Buy", result['recommended_shares'])
                st.metric("Position Value", f"${result['position_value']:,.2f}")
            
            with col2:
                st.metric("Risk Amount", f"${result['risk_amount']:,.2f}")
                st.metric("Stop Loss Price", f"${result['stop_loss_price']:.2f}")
            
            with col3:
                loss_at_stop = (entry_price - result['stop_loss_price']) * result['recommended_shares']
                st.metric("Loss if Stopped", f"${loss_at_stop:,.2f}")
                
                stop_distance = ((entry_price - result['stop_loss_price']) / entry_price) * 100
                st.metric("Stop Distance", f"{stop_distance:.2f}%")
    
    with tab5:
        st.subheader("Risk Analytics")
        
        from components.position_management import PositionManager
        pos_manager = PositionManager(db_manager)
        positions = pos_manager.get_open_positions()
        
        if positions.empty:
            st.info("No position data for risk analysis")
        else:
            # Calculate risk for all positions
            risk_data = []
            for idx, pos in positions.iterrows():
                risk = risk_manager.calculate_position_risk(pos)
                risk_data.append({
                    'symbol': pos['symbol'],
                    'risk_amount': risk['risk_amount'],
                    'potential_profit': risk['potential_profit'],
                    'rr_ratio': risk['risk_reward_ratio'],
                    'distance_to_stop': risk['distance_to_stop'],
                    'at_risk': risk['at_risk']
                })
            
            risk_df = pd.DataFrame(risk_data)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Risk distribution
                fig_risk = px.bar(
                    risk_df.sort_values('risk_amount', ascending=False),
                    x='symbol',
                    y='risk_amount',
                    title='Risk Amount by Position',
                    labels={'risk_amount': 'Risk ($)', 'symbol': 'Symbol'}
                )
                st.plotly_chart(fig_risk, use_container_width=True)
            
            with col2:
                # R:R Ratio
                fig_rr = px.bar(
                    risk_df.sort_values('rr_ratio', ascending=False),
                    x='symbol',
                    y='rr_ratio',
                    title='Risk:Reward Ratio by Position',
                    labels={'rr_ratio': 'R:R Ratio', 'symbol': 'Symbol'},
                    color='rr_ratio',
                    color_continuous_scale='RdYlGn'
                )
                st.plotly_chart(fig_rr, use_container_width=True)
            
            # Risk summary table
            st.markdown("### Risk Summary Table")
            
            display_risk = risk_df.copy()
            display_risk['risk_amount'] = display_risk['risk_amount'].apply(lambda x: f"${x:,.2f}")
            display_risk['potential_profit'] = display_risk['potential_profit'].apply(lambda x: f"${x:,.2f}")
            display_risk['rr_ratio'] = display_risk['rr_ratio'].apply(lambda x: f"1:{x:.2f}")
            display_risk['distance_to_stop'] = display_risk['distance_to_stop'].apply(lambda x: f"{x:.2f}%")
            display_risk['at_risk'] = display_risk['at_risk'].apply(lambda x: "⚠️ YES" if x else "✅ NO")
            
            display_risk.columns = ['Symbol', 'Risk Amount', 'Potential Profit', 'R:R Ratio', 'Distance to Stop', 'At Risk']
            
            st.dataframe(display_risk, use_container_width=True)