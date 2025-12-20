import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
import time
import asyncio

# Configuration
API_BASE_URL = "http://localhost:8000"

# Professional Page Configuration
st.set_page_config(
    page_title="GenAI FinVest - Professional Investment Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.genaifinvest.com/help',
        'Report a bug': "https://www.genaifinvest.com/bug",
        'About': "GenAI FinVest - Professional AI-Powered Investment Advisory Platform"
    }
)

# Professional CSS Styling
st.markdown("""
<style>
    /* Global Styles */
    .main > div {
        padding-top: 2rem;
    }
    
    /* Header Styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .main-subtitle {
        font-size: 1.2rem;
        opacity: 0.9;
        font-weight: 300;
    }
    
    /* Card Styling */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
        margin: 1rem 0;
        transition: transform 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    /* Color Classes */
    .positive-change {
        color: #10b981 !important;
        font-weight: 600;
    }
    
    .negative-change {
        color: #ef4444 !important;
        font-weight: 600;
    }
    
    .neutral-change {
        color: #6b7280 !important;
        font-weight: 600;
    }
    
    /* Dashboard Grid */
    .dashboard-section {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-bottom: 2rem;
    }
    
    .section-title {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 1rem;
        border-bottom: 2px solid #e5e7eb;
        padding-bottom: 0.5rem;
    }
    
    /* Navigation Styling */
    .nav-section {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    
    /* Alert Styling */
    .alert-info {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .alert-success {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .alert-warning {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    /* Selectbox Styling */
    .stSelectbox > div > div {
        background: white;
        border: 2px solid #e5e7eb;
        border-radius: 8px;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    
    /* Mobile Responsiveness */
    @media (max-width: 768px) {
        .main-title {
            font-size: 2rem;
        }
        .main-subtitle {
            font-size: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Utility Functions
def make_api_request(endpoint, method="GET", data=None):
    """Make API request with enhanced error handling"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        else:
            response = requests.post(url, json=data, headers=headers, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error {response.status_code}: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.warning("⚠️ Backend service unavailable. Using demo data.")
        return None
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. Please try again.")
        return None
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        return None

def format_currency(amount, currency="₹"):
    """Format currency with Indian numbering system"""
    if amount >= 10000000:  # 1 Crore
        return f"{currency}{amount/10000000:.2f}Cr"
    elif amount >= 100000:  # 1 Lakh
        return f"{currency}{amount/100000:.2f}L"
    elif amount >= 1000:  # 1 Thousand
        return f"{currency}{amount/1000:.1f}K"
    else:
        return f"{currency}{amount:,.2f}"

def get_change_color(change):
    """Get color class based on change value"""
    if change > 0:
        return "positive-change"
    elif change < 0:
        return "negative-change"
    else:
        return "neutral-change"

# Main Application
def main():
    # Header Section
    st.markdown("""
    <div class="main-header">
        <div class="main-title">GenAI FinVest</div>
        <div class="main-subtitle">Professional AI-Powered Investment Advisory Platform</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar Navigation
    with st.sidebar:
        st.markdown('<div class="nav-section">', unsafe_allow_html=True)
        st.title("🧭 Navigation")
        
        page = st.selectbox(
            "Choose Section",
            [
                "🏠 Dashboard",
                "📊 Market Overview", 
                "🔍 Stock Analysis",
                "💼 Portfolio Management",
                "🎯 Investment Recommendations",
                "📈 SIP Calculator",
                "📰 Market Sentiment",
                "⚙️ Settings"
            ]
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Market Status Widget
        display_market_status_widget()
    
    # Route to different pages
    if page == "🏠 Dashboard":
        display_dashboard()
    elif page == "📊 Market Overview":
        display_market_overview()
    elif page == "🔍 Stock Analysis":
        display_stock_analysis()
    elif page == "💼 Portfolio Management":
        display_portfolio_management()
    elif page == "🎯 Investment Recommendations":
        display_recommendations()
    elif page == "📈 SIP Calculator":
        display_sip_calculator()
    elif page == "📰 Market Sentiment":
        display_market_sentiment()
    elif page == "⚙️ Settings":
        display_settings()

def display_market_status_widget():
    """Display mini market status in sidebar"""
    st.markdown("### 📊 Quick Market View")
    
    # Mock data for demo - in real app, this would fetch from API
    indices_data = {
        "NIFTY 50": {"value": 19647.85, "change": 145.30, "change_percent": 0.74},
        "SENSEX": {"value": 65953.48, "change": 498.58, "change_percent": 0.76}
    }
    
    for name, data in indices_data.items():
        change_color = get_change_color(data["change"])
        st.markdown(f"""
        <div style="background: white; padding: 0.8rem; border-radius: 8px; margin: 0.5rem 0; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
            <div style="font-weight: 600; color: #1f2937;">{name}</div>
            <div style="font-size: 1.1rem; font-weight: 700;">{data['value']:,.2f}</div>
            <div class="{change_color}">+{data['change']:,.2f} ({data['change_percent']:+.2f}%)</div>
        </div>
        """, unsafe_allow_html=True)

def display_dashboard():
    """Main dashboard with overview of all sections"""
    
    # Quick Stats Row
    st.markdown('<div class="section-title">📊 Market Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="NIFTY 50",
            value="19,647.85",
            delta="+145.30 (+0.74%)",
            help="National Stock Exchange Fifty"
        )
    
    with col2:
        st.metric(
            label="SENSEX", 
            value="65,953.48",
            delta="+498.58 (+0.76%)",
            help="Bombay Stock Exchange Sensitive Index"
        )
    
    with col3:
        st.metric(
            label="Portfolio Value",
            value="₹12,45,678",
            delta="+₹23,456 (+1.92%)",
            help="Total portfolio value"
        )
    
    with col4:
        st.metric(
            label="Today's P&L",
            value="+₹15,234",
            delta="+1.24%",
            help="Today's profit and loss"
        )
    
    st.divider()
    
    # Main Content Areas
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        # Market Chart
        display_market_chart()
        
        # Top Stocks Table
        display_top_stocks_table()
    
    with col_right:
        # Quick Actions
        display_quick_actions()
        
        # Market News
        display_market_news_widget()

def display_market_chart():
    """Display interactive market chart"""
    st.markdown('<div class="section-title">📈 Market Trends</div>', unsafe_allow_html=True)
    
    # Generate sample data
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    base_value = 19000
    values = []
    
    for i, date in enumerate(dates):
        # Simulate market movement
        daily_change = np.random.normal(0, 1) * 0.02
        if i == 0:
            values.append(base_value)
        else:
            values.append(values[-1] * (1 + daily_change))
    
    # Create chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, 
        y=values,
        mode='lines',
        name='NIFTY 50',
        line=dict(color='#667eea', width=2),
        fill='tonexty',
        fillcolor='rgba(102, 126, 234, 0.1)'
    ))
    
    fig.update_layout(
        height=400,
        showlegend=False,
        xaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)'),
        yaxis=dict(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)'),
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    
    st.plotly_chart(fig, use_container_width=True)

def display_top_stocks_table():
    """Display top performing stocks"""
    st.markdown('<div class="section-title">🔝 Top Performers Today</div>', unsafe_allow_html=True)
    
    # Sample data
    top_stocks = pd.DataFrame({
        'Symbol': ['TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'RELIANCE.NS', 'ICICIBANK.NS'],
        'Name': ['Tata Consultancy Services', 'Infosys Limited', 'HDFC Bank', 'Reliance Industries', 'ICICI Bank'],
        'Price': ['₹3,547.25', '₹1,456.80', '₹1,623.45', '₹2,456.30', '₹987.65'],
        'Change': ['+2.34%', '+1.89%', '+1.56%', '+1.23%', '+0.98%'],
        'Volume': ['2.3M', '1.8M', '3.2M', '2.7M', '1.9M']
    })
    
    # Style the dataframe
    st.dataframe(
        top_stocks,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Symbol": st.column_config.TextColumn("Symbol", width="small"),
            "Name": st.column_config.TextColumn("Company Name", width="large"),
            "Price": st.column_config.TextColumn("Price", width="small"),
            "Change": st.column_config.TextColumn("Change %", width="small"),
            "Volume": st.column_config.TextColumn("Volume", width="small"),
        }
    )

def display_quick_actions():
    """Display quick action buttons"""
    st.markdown('<div class="section-title">⚡ Quick Actions</div>', unsafe_allow_html=True)
    
    if st.button("🔍 Analyze Stock", use_container_width=True):
        st.switch_page("Stock Analysis")
    
    if st.button("💼 View Portfolio", use_container_width=True):
        st.switch_page("Portfolio Management")
    
    if st.button("🎯 Get Recommendations", use_container_width=True):
        st.switch_page("Investment Recommendations")
    
    if st.button("📈 Calculate SIP", use_container_width=True):
        st.switch_page("SIP Calculator")

def display_market_news_widget():
    """Display market news widget"""
    st.markdown('<div class="section-title">📰 Market News</div>', unsafe_allow_html=True)
    
    news_items = [
        {"title": "NIFTY reaches new all-time high", "time": "2 hours ago"},
        {"title": "IT sector shows strong momentum", "time": "4 hours ago"},
        {"title": "Banking stocks gain on RBI policy", "time": "6 hours ago"},
        {"title": "FII inflows boost market sentiment", "time": "8 hours ago"}
    ]
    
    for item in news_items:
        st.markdown(f"""
        <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin: 0.5rem 0; border-left: 3px solid #667eea;">
            <div style="font-weight: 600; color: #1f2937; font-size: 0.9rem;">{item['title']}</div>
            <div style="color: #6b7280; font-size: 0.8rem; margin-top: 0.2rem;">{item['time']}</div>
        </div>
        """, unsafe_allow_html=True)

def display_market_overview():
    """Comprehensive market overview page"""
    st.markdown('<div class="section-title">📊 Indian Stock Market Overview</div>', unsafe_allow_html=True)
    
    # Market Indices
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏛️ Major Indices")
        indices_data = make_api_request("/api/market/indices") or {"data": {"indices": {}}}
        
        # Create indices chart
        indices_names = ["NIFTY 50", "SENSEX", "NIFTY BANK", "NIFTY IT"]
        indices_values = [19647.85, 65953.48, 43892.30, 32156.45]
        indices_changes = [0.74, 0.76, 1.23, 1.89]
        
        fig = go.Figure(data=[
            go.Bar(x=indices_names, y=indices_changes, 
                  marker_color=['green' if x > 0 else 'red' for x in indices_changes])
        ])
        fig.update_layout(title="Index Performance (%)", height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Sector Performance")
        
        sectors = ["Banking", "IT", "Pharma", "Auto", "FMCG", "Energy"]
        performance = [1.2, 1.8, -0.5, 0.9, 0.3, -1.1]
        
        fig = go.Figure(data=[
            go.Bar(x=sectors, y=performance,
                  marker_color=['green' if x > 0 else 'red' for x in performance])
        ])
        fig.update_layout(title="Sector Performance (%)", height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    # Market Statistics
    st.subheader("📈 Market Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Advances", "1,247", "+89")
    with col2:
        st.metric("Declines", "892", "-45")
    with col3:
        st.metric("Unchanged", "156", "+12")
    with col4:
        st.metric("52W High", "234", "+15")

def display_stock_analysis():
    """Stock analysis page"""
    st.markdown('<div class="section-title">🔍 Stock Analysis</div>', unsafe_allow_html=True)
    
    # Stock selector
    col1, col2 = st.columns([2, 1])
    
    with col1:
        symbol = st.text_input("Enter Stock Symbol (e.g., TCS.NS, INFY.NS)", value="TCS.NS")
    
    with col2:
        analysis_period = st.selectbox("Analysis Period", ["1D", "1W", "1M", "3M", "1Y"])
    
    if st.button("🔎 Analyze Stock", use_container_width=True):
        with st.spinner("Analyzing stock..."):
            # Mock analysis data
            st.success(f"✅ Analysis complete for {symbol}")
            
            # Stock info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Current Price", "₹3,547.25", "+₹82.45 (+2.38%)")
            with col2:
                st.metric("Day's Range", "₹3,465 - ₹3,562", "")
            with col3:
                st.metric("Volume", "2.3M", "+15.6%")
            
            # Technical Analysis
            st.subheader("📊 Technical Analysis")
            
            # Generate mock price data
            dates = pd.date_range(start='2023-11-01', end='2023-12-20', freq='D')
            np.random.seed(42)
            prices = 3400 + np.cumsum(np.random.randn(len(dates)) * 20)
            
            fig = go.Figure(data=go.Candlestick(
                x=dates,
                open=prices + np.random.randn(len(dates)) * 5,
                high=prices + abs(np.random.randn(len(dates)) * 15),
                low=prices - abs(np.random.randn(len(dates)) * 15),
                close=prices
            ))
            fig.update_layout(title=f"{symbol} - Price Chart", height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            # AI Analysis
            st.subheader("🤖 AI Analysis")
            st.markdown("""
            <div class="alert-info">
                <strong>AI Recommendation: BUY</strong><br>
                Based on technical indicators and market sentiment, TCS shows strong bullish momentum. 
                The stock is trading above its 50-day moving average with increasing volume.
                Target Price: ₹3,750 | Stop Loss: ₹3,400
            </div>
            """, unsafe_allow_html=True)

def display_portfolio_management():
    """Portfolio management page"""
    st.markdown('<div class="section-title">💼 Portfolio Management</div>', unsafe_allow_html=True)
    
    # Portfolio Summary
    st.subheader("📊 Portfolio Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Investment", "₹10,00,000", "")
    with col2:
        st.metric("Current Value", "₹12,45,678", "+₹2,45,678")
    with col3:
        st.metric("Total Return", "24.57%", "+2.15%")
    with col4:
        st.metric("Day's P&L", "+₹15,234", "+1.24%")
    
    # Holdings
    st.subheader("📈 Holdings")
    
    portfolio_data = pd.DataFrame({
        'Symbol': ['TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'RELIANCE.NS', 'ICICIBANK.NS'],
        'Qty': [50, 100, 75, 25, 150],
        'Avg Price': ['₹3,200', '₹1,350', '₹1,500', '₹2,300', '₹850'],
        'LTP': ['₹3,547', '₹1,457', '₹1,623', '₹2,456', '₹988'],
        'P&L': ['+₹17,350', '+₹10,700', '+₹9,225', '+₹3,900', '+₹20,700'],
        'P&L %': ['+10.84%', '+7.93%', '+8.20%', '+6.78%', '+16.24%']
    })
    
    st.dataframe(portfolio_data, use_container_width=True, hide_index=True)
    
    # Portfolio Allocation Chart
    st.subheader("🥧 Asset Allocation")
    
    allocation_data = pd.DataFrame({
        'Sector': ['IT', 'Banking', 'Energy', 'Others'],
        'Allocation': [45, 30, 15, 10]
    })
    
    fig = px.pie(allocation_data, values='Allocation', names='Sector', 
                 title="Portfolio Allocation by Sector")
    st.plotly_chart(fig, use_container_width=True)

def display_recommendations():
    """AI-Powered Investment recommendations page"""
    st.markdown('<div class="section-title">🤖 AI-Powered Investment Recommendations</div>', unsafe_allow_html=True)
    
    # Create tabs for different AI recommendation types
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Investment Recommendations", 
        "⏰ Market Timing", 
        "💰 Portfolio Allocation", 
        "🔮 Market Outlook"
    ])
    
    with tab1:
        display_ai_investment_recommendations()
    
    with tab2:
        display_ai_market_timing()
    
    with tab3:
        display_ai_portfolio_allocation()
    
    with tab4:
        display_ai_market_outlook()

def display_ai_investment_recommendations():
    """Display AI-powered investment recommendations"""
    st.markdown("### 🎯 Personalized AI Investment Recommendations")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("#### 👤 Your Profile")
        
        risk_profile = st.selectbox(
            "Risk Tolerance",
            ["Conservative", "Moderate", "Aggressive"],
            index=1,
            help="This affects the AI's recommendation strategy"
        )
        
        time_horizon = st.selectbox(
            "Investment Time Horizon",
            ["Short Term (< 1 year)", "Medium Term (1-3 years)", "Long Term (3+ years)"],
            index=1
        )
        
        investment_amount = st.number_input(
            "Investment Amount (₹)",
            min_value=10000,
            value=100000,
            step=10000,
            help="Amount you want to invest"
        )
        
        if st.button("🤖 Get AI Recommendations", use_container_width=True, type="primary"):
            with st.spinner("🧠 AI is analyzing market data and generating personalized recommendations..."):
                # Try to fetch from AI API
                try:
                    # Map time horizon to API format
                    time_horizon_map = {
                        "Short Term (< 1 year)": "short_term",
                        "Medium Term (1-3 years)": "medium_term", 
                        "Long Term (3+ years)": "long_term"
                    }
                    
                    # Make API call to AI recommendations endpoint
                    response = make_api_request(
                        f"/api/v1/ai/recommendations?time_horizon={time_horizon_map[time_horizon]}&risk_tolerance={risk_profile.lower()}"
                    )
                    
                    if response:
                        st.session_state['ai_recommendations'] = response
                        st.session_state['recommendation_timestamp'] = datetime.now()
                        st.success("✅ AI recommendations generated successfully!")
                    else:
                        # Fallback to demo data
                        generate_demo_ai_recommendations(risk_profile, time_horizon, investment_amount)
                        
                except Exception as e:
                    # Fallback to demo data
                    generate_demo_ai_recommendations(risk_profile, time_horizon, investment_amount)
    
    with col2:
        if 'ai_recommendations' in st.session_state:
            display_ai_recommendations_results()
        else:
            st.info("👈 Configure your profile and click 'Get AI Recommendations' to see personalized investment suggestions")

def display_ai_recommendations_results():
    """Display the AI recommendations results"""
    recommendations = st.session_state.get('ai_recommendations', [])
    timestamp = st.session_state.get('recommendation_timestamp', datetime.now())
    
    st.markdown(f"#### 🤖 AI Recommendations (Generated: {timestamp.strftime('%Y-%m-%d %H:%M')})")
    
    if not recommendations:
        st.warning("No recommendations available")
        return
    
    # Display summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_recs = len(recommendations)
    buy_recs = len([r for r in recommendations if r.get('action', '').upper() in ['BUY', 'STRONG_BUY']])
    avg_confidence = sum(r.get('confidence', 0) for r in recommendations) / len(recommendations) if recommendations else 0
    avg_expected_return = sum(r.get('expected_return', 0) for r in recommendations) / len(recommendations) if recommendations else 0
    
    with col1:
        st.metric("Total Recommendations", total_recs)
    with col2:
        st.metric("Buy Signals", buy_recs)
    with col3:
        st.metric("Avg AI Confidence", f"{avg_confidence:.1%}")
    with col4:
        st.metric("Avg Expected Return", f"{avg_expected_return:.1f}%")
    
    # Display individual recommendations
    for i, rec in enumerate(recommendations[:10]):  # Show top 10
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            action = rec.get('action', 'HOLD')
            symbol = rec.get('symbol', 'N/A')
            confidence = rec.get('confidence', 0)
            target_price = rec.get('target_price', 0)
            current_price = rec.get('current_price', 0)
            expected_return = rec.get('expected_return', 0)
            risk_level = rec.get('risk_level', 'MEDIUM')
            reasoning = rec.get('reasoning', 'No reasoning available')
            
            # Color coding based on action
            if action in ['STRONG_BUY']:
                action_color = "🟢"
                bg_color = "#f0fdf4"
            elif action in ['BUY']:
                action_color = "🔵" 
                bg_color = "#eff6ff"
            elif action in ['SELL', 'STRONG_SELL']:
                action_color = "🔴"
                bg_color = "#fef2f2"
            else:
                action_color = "🟡"
                bg_color = "#fffbeb"
            
            with col1:
                st.markdown(f"""
                <div style="background-color: {bg_color}; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                    <h4 style="margin: 0; color: #1f2937;">{action_color} {symbol}</h4>
                    <p style="margin: 0.5rem 0; font-weight: 600; color: #374151;">Action: {action}</p>
                    <p style="margin: 0; font-size: 0.9rem; color: #6b7280;">{reasoning[:150]}...</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.metric(
                    "AI Confidence", 
                    f"{confidence:.1%}",
                    help="AI confidence in this recommendation"
                )
                st.metric(
                    "Risk Level",
                    risk_level,
                    help="Estimated risk level for this investment"
                )
            
            with col3:
                st.metric(
                    "Target Price",
                    f"₹{target_price:.2f}",
                    delta=f"₹{target_price - current_price:.2f}"
                )
                st.metric(
                    "Expected Return",
                    f"{expected_return:.1f}%",
                    help="Expected return based on target price"
                )

def display_ai_market_timing():
    """Display AI market timing analysis"""
    st.markdown("### ⏰ AI Market Timing Analysis")
    st.markdown("*Get AI insights on when to invest in specific stocks*")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        symbol = st.text_input(
            "Stock Symbol", 
            value="TCS.NS",
            help="Enter stock symbol (e.g., TCS.NS, RELIANCE.NS)"
        )
        
        time_horizon = st.selectbox(
            "Analysis Period",
            ["Short Term", "Medium Term", "Long Term"],
            index=1
        )
        
        if st.button("🔍 Analyze Timing", use_container_width=True, type="primary"):
            with st.spinner(f"🤖 AI is analyzing optimal timing for {symbol}..."):
                try:
                    # Map to API format
                    horizon_map = {
                        "Short Term": "short_term",
                        "Medium Term": "medium_term",
                        "Long Term": "long_term"
                    }
                    
                    response = make_api_request(
                        f"/api/v1/ai/market-timing/{symbol}?time_horizon={horizon_map[time_horizon]}"
                    )
                    
                    if response:
                        st.session_state['timing_analysis'] = response
                        st.success("✅ Timing analysis completed!")
                    else:
                        generate_demo_timing_analysis(symbol, time_horizon)
                        
                except Exception as e:
                    generate_demo_timing_analysis(symbol, time_horizon)
    
    with col2:
        if 'timing_analysis' in st.session_state:
            analysis = st.session_state['timing_analysis']
            
            st.markdown(f"#### 📊 Timing Analysis for {analysis.get('symbol', symbol)}")
            
            # Current trend
            trend = analysis.get('current_trend', {})
            recommendation = analysis.get('recommendation', 'NEUTRAL')
            
            # Display recommendation with color coding
            if recommendation == 'BUY_NOW':
                rec_color = "#10b981"
                rec_emoji = "🟢"
            elif recommendation == 'WAIT':
                rec_color = "#f59e0b"
                rec_emoji = "🟡"
            elif recommendation == 'AVOID':
                rec_color = "#ef4444"
                rec_emoji = "🔴"
            else:
                rec_color = "#6b7280"
                rec_emoji = "⚪"
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {rec_color}20 0%, {rec_color}10 100%); 
                        padding: 1.5rem; border-radius: 12px; border-left: 4px solid {rec_color}; margin-bottom: 1rem;">
                <h3 style="color: {rec_color}; margin: 0;">{rec_emoji} {recommendation.replace('_', ' ').title()}</h3>
                <p style="margin: 0.5rem 0 0 0; color: #374151;">AI Recommendation for current market conditions</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Analysis details
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📈 Market Signals**")
                entry_signals = analysis.get('entry_signals', [])
                if entry_signals:
                    for signal in entry_signals[:3]:
                        st.markdown(f"• {signal}")
                else:
                    st.markdown("• No clear entry signals detected")
                
                st.markdown("**⚠️ Risk Factors**")
                risk_factors = analysis.get('risk_factors', [])
                if risk_factors:
                    for risk in risk_factors[:3]:
                        st.markdown(f"• {risk}")
                else:
                    st.markdown("• No major risk factors identified")
            
            with col2:
                st.markdown("**🎯 Optimal Entry Range**")
                entry_range = analysis.get('optimal_entry_range', {})
                if entry_range:
                    st.markdown(f"• Low: ₹{entry_range.get('low', 0):,.2f}")
                    st.markdown(f"• High: ₹{entry_range.get('high', 0):,.2f}")
                else:
                    st.markdown("• Range data not available")
                
                st.markdown("**📊 Market Cycle**")
                cycle_position = analysis.get('market_cycle_position', 'Unknown')
                st.markdown(f"• Position: {cycle_position}")
        else:
            st.info("👈 Enter a stock symbol and click 'Analyze Timing' to get AI-powered timing insights")

def display_ai_portfolio_allocation():
    """Display AI portfolio allocation recommendations"""
    st.markdown("### 💰 AI Portfolio Allocation Strategy")
    st.markdown("*Get AI recommendations on how to allocate your investment across assets*")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        investment_amount = st.number_input(
            "Investment Amount (₹)",
            min_value=50000,
            value=500000,
            step=50000
        )
        
        risk_profile = st.selectbox(
            "Risk Profile",
            ["Conservative", "Moderate", "Aggressive"],
            index=1
        )
        
        if st.button("🧠 Generate Allocation Strategy", use_container_width=True, type="primary"):
            with st.spinner("🤖 AI is creating your optimal allocation strategy..."):
                try:
                    response = make_api_request(
                        f"/api/v1/ai/investment-allocation?investment_amount={investment_amount}"
                    )
                    
                    if response:
                        st.session_state['allocation_strategy'] = response
                        st.success("✅ Allocation strategy generated!")
                    else:
                        generate_demo_allocation_strategy(investment_amount, risk_profile)
                        
                except Exception as e:
                    generate_demo_allocation_strategy(investment_amount, risk_profile)
    
    with col2:
        if 'allocation_strategy' in st.session_state:
            strategy = st.session_state['allocation_strategy']
            
            st.markdown("#### 🎯 AI-Recommended Allocation")
            
            # Sector allocation chart
            sector_allocation = strategy.get('sector_allocation', {})
            if sector_allocation:
                df_sectors = pd.DataFrame(
                    list(sector_allocation.items()), 
                    columns=['Sector', 'Allocation']
                )
                
                fig = px.pie(
                    df_sectors, 
                    values='Allocation', 
                    names='Sector',
                    title="Recommended Sector Allocation"
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            
            # Top stock recommendations
            recommended_stocks = strategy.get('recommended_stocks', [])
            if recommended_stocks:
                st.markdown("#### 📈 Top Stock Picks")
                for i, stock in enumerate(recommended_stocks[:5]):
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.markdown(f"**{stock.get('symbol', 'N/A')}**")
                    with col2:
                        st.markdown(f"Allocation: {stock.get('allocation', 0):.1%}")
                    with col3:
                        st.markdown(f"Expected Return: {stock.get('expected_return', 0):.1f}%")
        else:
            st.info("👈 Enter your investment amount and click 'Generate Allocation Strategy' to see AI recommendations")

def display_ai_market_outlook():
    """Display AI market outlook and insights"""
    st.markdown("### 🔮 AI Market Outlook")
    st.markdown("*Get comprehensive AI analysis of current market conditions and future outlook*")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        outlook_horizon = st.selectbox(
            "Outlook Period",
            ["Short Term (1-3 months)", "Medium Term (3-12 months)", "Long Term (1-3 years)"],
            index=1
        )
        
        if st.button("🔮 Get Market Outlook", use_container_width=True, type="primary"):
            with st.spinner("🤖 AI is analyzing global market conditions..."):
                try:
                    horizon_map = {
                        "Short Term (1-3 months)": "short_term",
                        "Medium Term (3-12 months)": "medium_term",
                        "Long Term (1-3 years)": "long_term"
                    }
                    
                    response = make_api_request(
                        f"/api/v1/ai/market-outlook?time_horizon={horizon_map[outlook_horizon]}"
                    )
                    
                    if response:
                        st.session_state['market_outlook'] = response
                        st.success("✅ Market outlook generated!")
                    else:
                        generate_demo_market_outlook(outlook_horizon)
                        
                except Exception as e:
                    generate_demo_market_outlook(outlook_horizon)
    
    with col2:
        if 'market_outlook' in st.session_state:
            outlook = st.session_state['market_outlook']
            
            # Overall direction
            direction = outlook.get('overall_direction', {})
            trend = direction.get('trend', 'neutral')
            confidence = direction.get('confidence', 0.5)
            
            # Color coding for market direction
            if trend == 'bullish':
                trend_color = "#10b981"
                trend_emoji = "📈"
            elif trend == 'bearish':
                trend_color = "#ef4444" 
                trend_emoji = "📉"
            else:
                trend_color = "#6b7280"
                trend_emoji = "➡️"
            
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {trend_color}20 0%, {trend_color}10 100%);
                        padding: 2rem; border-radius: 15px; border-left: 4px solid {trend_color}; margin-bottom: 2rem;">
                <h2 style="color: {trend_color}; margin: 0;">{trend_emoji} {trend.title()} Market</h2>
                <p style="margin: 0.5rem 0 0 0; font-size: 1.1rem; color: #374151;">
                    AI Confidence: {confidence:.1%} | Outlook: {outlook_horizon}
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Key insights in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("#### 🚀 Opportunities")
                opportunities = outlook.get('opportunities', [])
                for opp in opportunities[:4]:
                    st.markdown(f"• {opp}")
            
            with col2:
                st.markdown("#### ⚠️ Risk Factors") 
                risk_factors = outlook.get('risk_factors', [])
                for risk in risk_factors[:4]:
                    st.markdown(f"• {risk}")
            
            with col3:
                st.markdown("#### 🎯 Key Drivers")
                drivers = outlook.get('key_drivers', [])
                for driver in drivers[:4]:
                    st.markdown(f"• {driver}")
            
            # Actionable insights
            insights = outlook.get('actionable_insights', [])
            if insights:
                st.markdown("#### 💡 AI Actionable Insights")
                for insight in insights[:3]:
                    st.info(f"💡 {insight}")
        else:
            st.info("👈 Select an outlook period and click 'Get Market Outlook' to see AI analysis")

# Helper functions for demo data generation
def generate_demo_ai_recommendations(risk_profile, time_horizon, investment_amount):
    """Generate demo AI recommendations"""
    demo_data = [
        {
            "symbol": "TCS.NS",
            "action": "STRONG_BUY" if risk_profile == "Aggressive" else "BUY",
            "confidence": 0.85,
            "target_price": 3750.00,
            "current_price": 3547.50,
            "expected_return": 15.2,
            "risk_level": "MEDIUM",
            "reasoning": "Strong Q3 results, digital transformation deals pipeline robust, AI initiatives showing promise. Technical indicators suggest bullish momentum with RSI at 65."
        },
        {
            "symbol": "RELIANCE.NS", 
            "action": "BUY",
            "confidence": 0.78,
            "target_price": 2650.00,
            "current_price": 2456.25,
            "expected_return": 12.8,
            "risk_level": "MEDIUM",
            "reasoning": "Oil-to-chemical business stabilizing, Jio platforms showing growth, retail expansion on track. Diversified revenue streams provide stability."
        },
        {
            "symbol": "HDFCBANK.NS",
            "action": "HOLD" if risk_profile == "Conservative" else "BUY", 
            "confidence": 0.72,
            "target_price": 1750.00,
            "current_price": 1623.40,
            "expected_return": 10.5,
            "risk_level": "LOW",
            "reasoning": "Steady deposit growth, NIM expansion expected, asset quality improvement continues. Merger integration proceeding smoothly."
        }
    ]
    
    st.session_state['ai_recommendations'] = demo_data
    st.session_state['recommendation_timestamp'] = datetime.now()
    st.success("✅ Demo AI recommendations generated!")

def generate_demo_timing_analysis(symbol, time_horizon):
    """Generate demo timing analysis"""
    demo_data = {
        "symbol": symbol,
        "time_horizon": time_horizon.lower().replace(" ", "_"),
        "recommendation": "BUY_NOW",
        "current_trend": {"direction": "bullish", "strength": 0.75},
        "entry_signals": [
            "RSI oversold recovery from 35 to 55",
            "Golden cross - 50 DMA crossed above 200 DMA", 
            "Volume surge with price breakout"
        ],
        "risk_factors": [
            "Global market volatility concerns",
            "Sector rotation risks",
            "Earnings season uncertainty"
        ],
        "optimal_entry_range": {"low": 3450.00, "high": 3550.00},
        "market_cycle_position": "Early expansion phase",
        "confidence_score": 0.82
    }
    
    st.session_state['timing_analysis'] = demo_data
    st.success("✅ Demo timing analysis generated!")

def generate_demo_allocation_strategy(investment_amount, risk_profile):
    """Generate demo allocation strategy"""
    demo_data = {
        "investment_amount": investment_amount,
        "sector_allocation": {
            "Technology": 0.25,
            "Banking": 0.20, 
            "FMCG": 0.15,
            "Energy": 0.15,
            "Healthcare": 0.10,
            "Auto": 0.10,
            "Others": 0.05
        },
        "recommended_stocks": [
            {"symbol": "TCS.NS", "allocation": 0.12, "expected_return": 15.2},
            {"symbol": "HDFCBANK.NS", "allocation": 0.10, "expected_return": 12.5},
            {"symbol": "RELIANCE.NS", "allocation": 0.08, "expected_return": 11.8},
            {"symbol": "ITC.NS", "allocation": 0.07, "expected_return": 9.5},
            {"symbol": "INFY.NS", "allocation": 0.06, "expected_return": 14.2}
        ]
    }
    
    st.session_state['allocation_strategy'] = demo_data
    st.success("✅ Demo allocation strategy generated!")

def generate_demo_market_outlook(outlook_horizon):
    """Generate demo market outlook"""
    demo_data = {
        "time_horizon": outlook_horizon,
        "overall_direction": {"trend": "bullish", "confidence": 0.73},
        "opportunities": [
            "AI and technology adoption acceleration",
            "Infrastructure spending boost",
            "Digital payment ecosystem growth",
            "Green energy transition investments"
        ],
        "risk_factors": [
            "Global supply chain disruptions",
            "Inflation and interest rate concerns", 
            "Geopolitical tensions impact",
            "Regulatory policy changes"
        ],
        "key_drivers": [
            "Corporate earnings growth momentum",
            "FII/DII investment flows",
            "Government policy support",
            "Economic recovery indicators"
        ],
        "actionable_insights": [
            "Focus on quality large-cap stocks with strong fundamentals",
            "Consider increasing allocation to technology and healthcare sectors",
            "Maintain 10-15% cash for market corrections and opportunities"
        ]
    }
    
    st.session_state['market_outlook'] = demo_data
    st.success("✅ Demo market outlook generated!")

def display_sip_calculator():
    """SIP calculator page"""
    st.markdown('<div class="section-title">📈 SIP Calculator & Planner</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💰 Investment Details")
        
        monthly_income = st.number_input("Monthly Income (₹)", min_value=0, value=75000, step=1000)
        monthly_expenses = st.number_input("Monthly Expenses (₹)", min_value=0, value=45000, step=1000)
        sip_amount = st.number_input("Desired SIP Amount (₹)", min_value=500, value=10000, step=500)
        investment_duration = st.selectbox("Investment Duration", 
                                         ["1 Year", "3 Years", "5 Years", "10 Years", "15 Years", "20 Years"])
        risk_profile = st.selectbox("Risk Profile", ["Conservative", "Moderate", "Aggressive"])
        
        # Calculate button
        if st.button("📊 Calculate SIP Returns", use_container_width=True):
            # Extract years from duration
            years = int(investment_duration.split()[0])
            
            # Expected returns based on risk profile
            expected_returns = {
                "Conservative": 0.08,
                "Moderate": 0.12,
                "Aggressive": 0.15
            }
            
            annual_return = expected_returns[risk_profile]
            monthly_return = annual_return / 12
            total_months = years * 12
            
            # SIP calculation
            future_value = sip_amount * (((1 + monthly_return) ** total_months - 1) / monthly_return) * (1 + monthly_return)
            total_invested = sip_amount * total_months
            total_returns = future_value - total_invested
            
            st.session_state['sip_results'] = {
                'future_value': future_value,
                'total_invested': total_invested,
                'total_returns': total_returns,
                'years': years,
                'monthly_sip': sip_amount
            }
    
    with col2:
        st.subheader("📊 SIP Projection")
        
        if 'sip_results' in st.session_state:
            results = st.session_state['sip_results']
            
            # Display results
            st.metric("Future Value", format_currency(results['future_value']))
            st.metric("Total Invested", format_currency(results['total_invested']))
            st.metric("Total Returns", format_currency(results['total_returns']))
            st.metric("Return %", f"{(results['total_returns']/results['total_invested'])*100:.1f}%")
            
            # Create projection chart
            months = list(range(1, results['years'] * 12 + 1))
            invested_amounts = [results['monthly_sip'] * month for month in months]
            
            # Calculate future values for each month
            monthly_return = 0.12 / 12  # Assume 12% annual return
            future_values = []
            for month in months:
                fv = results['monthly_sip'] * (((1 + monthly_return) ** month - 1) / monthly_return) * (1 + monthly_return)
                future_values.append(fv)
            
            df_projection = pd.DataFrame({
                'Month': months,
                'Invested': invested_amounts,
                'Future Value': future_values
            })
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df_projection['Month'], y=df_projection['Invested'], 
                                   name='Total Invested', line=dict(color='blue')))
            fig.add_trace(go.Scatter(x=df_projection['Month'], y=df_projection['Future Value'], 
                                   name='Future Value', line=dict(color='green')))
            
            fig.update_layout(title="SIP Growth Projection", height=400)
            st.plotly_chart(fig, use_container_width=True)

def display_market_sentiment():
    """Market sentiment analysis page"""
    st.markdown('<div class="section-title">📰 Market Sentiment Analysis</div>', unsafe_allow_html=True)
    
    # Overall Market Sentiment
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>😊 Market Sentiment</h3>
            <h2 style="color: #10b981;">Bullish</h2>
            <p>Sentiment Score: 7.2/10</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📈 Fear & Greed Index</h3>
            <h2 style="color: #f59e0b;">Greed</h2>
            <p>Index Value: 72</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>💹 VIX Level</h3>
            <h2 style="color: #10b981;">Low</h2>
            <p>Volatility: 14.2</p>
        </div>
        """, unsafe_allow_html=True)
    
    # News Sentiment
    st.subheader("📰 Latest Market News")
    
    news_items = [
        {
            "title": "RBI maintains repo rate at 6.50%, focus on inflation management",
            "sentiment": "Neutral",
            "time": "2 hours ago",
            "source": "Economic Times"
        },
        {
            "title": "IT sector shows resilience amid global headwinds",
            "sentiment": "Positive",
            "time": "4 hours ago", 
            "source": "Business Standard"
        },
        {
            "title": "FII inflows continue for third consecutive week",
            "sentiment": "Positive",
            "time": "6 hours ago",
            "source": "Moneycontrol"
        }
    ]
    
    for news in news_items:
        sentiment_color = {"Positive": "#10b981", "Negative": "#ef4444", "Neutral": "#6b7280"}[news["sentiment"]]
        
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 10px; border-left: 4px solid {sentiment_color}; margin: 1rem 0; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
            <div style="font-weight: 600; color: #1f2937; margin-bottom: 0.5rem;">{news['title']}</div>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span style="color: {sentiment_color}; font-weight: 600;">● {news['sentiment']}</span>
                <span style="color: #6b7280; font-size: 0.9rem;">{news['source']} • {news['time']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

def display_settings():
    """Settings page"""
    st.markdown('<div class="section-title">⚙️ Settings & Preferences</div>', unsafe_allow_html=True)
    
    # User Preferences
    st.subheader("👤 User Preferences")
    
    col1, col2 = st.columns(2)
    
    with col1:
        default_exchange = st.selectbox("Default Exchange", ["NSE", "BSE"])
        currency_format = st.selectbox("Currency Format", ["Indian (₹)", "US Dollar ($)"])
        refresh_interval = st.selectbox("Data Refresh Interval", ["Real-time", "1 minute", "5 minutes"])
    
    with col2:
        theme = st.selectbox("Theme", ["Light", "Dark"])
        notifications = st.checkbox("Enable Notifications", value=True)
        sound_alerts = st.checkbox("Sound Alerts", value=False)
    
    # API Settings
    st.subheader("🔧 API Settings")
    
    api_endpoint = st.text_input("API Endpoint", value=API_BASE_URL)
    api_timeout = st.number_input("API Timeout (seconds)", min_value=5, max_value=60, value=10)
    
    # Save Settings
    if st.button("💾 Save Settings", use_container_width=True):
        st.success("✅ Settings saved successfully!")
        st.balloons()

# Import numpy for chart generation
import numpy as np

if __name__ == "__main__":
    main()