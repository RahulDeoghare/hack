import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime
import time

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="GenAI FinVest",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .positive-change {
        color: #00C853;
    }
    .negative-change {
        color: #FF1744;
    }
    .explanation-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1976d2;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def make_api_request(endpoint, method="GET", data=None):
    """Make API request with error handling"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url)
        else:
            response = requests.post(url, json=data)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to API. Please ensure the backend is running.")
        return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def display_market_overview():
    """Display market overview section"""
    st.header("📊 Market Overview")
    
    market_data = make_api_request("/market-overview")
    if market_data and "indices" in market_data:
        indices = market_data["indices"]
        
        cols = st.columns(len(indices))
        for i, (name, data) in enumerate(indices.items()):
            with cols[i]:
                change_color = "positive-change" if data["change"] >= 0 else "negative-change"
                st.metric(
                    label=name,
                    value=f"₹{data['value']:,.2f}",
                    delta=f"{data['change']:+.2f} ({data['change_percent']:+.2f}%)"
                )

def display_top_stocks():
    """Display top performing stocks"""
    st.header("🔝 Top Performing Stocks")
    
    stocks_data = make_api_request("/top-stocks")
    if stocks_data and "stocks" in stocks_data:
        stocks = stocks_data["stocks"]
        
        df = pd.DataFrame(stocks)
        
        # Create a bar chart
        fig = px.bar(
            df, 
            x='name', 
            y='change_percent',
            color='change_percent',
            color_continuous_scale=['red', 'yellow', 'green'],
            title="Stock Performance (%)",
            labels={'change_percent': 'Change %', 'name': 'Company'}
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        
        # Display table
        st.dataframe(
            df[['name', 'price', 'change', 'change_percent', 'volume']].round(2),
            use_container_width=True
        )

def display_sentiment_analysis():
    """Display market sentiment analysis"""
    st.header("💭 Market Sentiment Analysis")
    
    sentiment_data = make_api_request("/sentiment/market")
    if sentiment_data and "sentiment" in sentiment_data:
        sentiment = sentiment_data["sentiment"]
        insights = sentiment_data["insights"]
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # Sentiment gauge
            fig = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = sentiment["overall_sentiment"],
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Overall Sentiment"},
                delta = {'reference': 0},
                gauge = {
                    'axis': {'range': [-1, 1]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [-1, -0.5], 'color': "red"},
                        {'range': [-0.5, 0.5], 'color': "yellow"},
                        {'range': [0.5, 1], 'color': "green"}],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 0.9}}))
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
            
            # Sentiment distribution
            st.metric("Bullish", f"{sentiment['bullish_percent']:.1f}%")
            st.metric("Bearish", f"{sentiment['bearish_percent']:.1f}%")
            st.metric("Neutral", f"{sentiment['neutral_percent']:.1f}%")
        
        with col2:
            st.subheader("Key Market Themes")
            for theme in sentiment["key_themes"]:
                st.write(f"• {theme}")
            
            st.subheader("AI Insights")
            for insight in insights["insights"]:
                st.info(insight)

def portfolio_optimizer():
    """Portfolio optimization interface"""
    st.header("🎯 Portfolio Optimizer")
    
    with st.form("portfolio_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            risk_tolerance = st.selectbox(
                "Risk Tolerance",
                ["low", "medium", "high"],
                help="Select your risk appetite for investments"
            )
            
            investment_amount = st.number_input(
                "Investment Amount (₹)",
                min_value=1000,
                value=100000,
                step=5000,
                help="Enter the amount you want to invest"
            )
        
        with col2:
            time_horizon = st.selectbox(
                "Investment Horizon",
                ["short", "medium", "long"],
                help="Short: <3 years, Medium: 3-7 years, Long: >7 years"
            )
            
            preferred_sectors = st.multiselect(
                "Preferred Sectors (Optional)",
                ["Technology", "Banking", "FMCG", "Pharmaceuticals", "Energy"],
                help="Select sectors you prefer (optional)"
            )
        
        submitted = st.form_submit_button("Optimize Portfolio")
        
        if submitted:
            request_data = {
                "risk_tolerance": risk_tolerance,
                "investment_amount": investment_amount,
                "time_horizon": time_horizon,
                "preferred_sectors": preferred_sectors
            }
            
            with st.spinner("Optimizing your portfolio..."):
                portfolio_data = make_api_request("/portfolio/optimize", "POST", request_data)
            
            if portfolio_data:
                display_portfolio_results(portfolio_data)

def display_portfolio_results(portfolio_data):
    """Display portfolio optimization results"""
    st.success("✅ Portfolio optimization completed!")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Expected Return", f"{portfolio_data['total_expected_return']:.2f}%")
    with col2:
        st.metric("Risk Score", f"{portfolio_data['total_risk_score']:.2f}%")
    with col3:
        st.metric("Sharpe Ratio", f"{portfolio_data['sharpe_ratio']:.2f}")
    with col4:
        st.metric("Investment Amount", f"₹{portfolio_data['investment_amount']:,.0f}")
    
    # Portfolio allocation chart
    allocations = portfolio_data['allocations']
    df_alloc = pd.DataFrame(allocations)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Pie chart
        fig_pie = px.pie(
            df_alloc,
            values='allocation_percent',
            names='asset',
            title="Portfolio Allocation"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Bar chart with risk-return
        fig_bar = px.scatter(
            df_alloc,
            x='risk_score',
            y='expected_return',
            size='allocation_percent',
            hover_name='asset',
            title="Risk vs Return Profile",
            labels={'risk_score': 'Risk Score (%)', 'expected_return': 'Expected Return (%)'}
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Allocation table
    st.subheader("Detailed Allocation")
    st.dataframe(df_alloc, use_container_width=True)
    
    # AI Explanation
    if 'explanation' in portfolio_data:
        st.markdown('<div class="explanation-box">', unsafe_allow_html=True)
        st.markdown("### 🤖 AI Explanation")
        st.write(portfolio_data['explanation'])
        st.markdown('</div>', unsafe_allow_html=True)

def investment_strategy():
    """Investment strategy generator"""
    st.header("💡 AI Investment Strategy")
    
    if st.button("Generate Strategy", type="primary"):
        with st.spinner("Analyzing market conditions and generating strategy..."):
            strategy_data = make_api_request("/strategy/generate", "POST")
        
        if strategy_data and "strategy" in strategy_data:
            strategy = strategy_data["strategy"]
            
            st.success(f"✅ Strategy Generated: {strategy['title']}")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("Strategy Overview")
                st.write(strategy['description'])
                
                st.subheader("Rationale")
                st.write(strategy['rationale'])
                
                st.subheader("Recommended Actions")
                for action in strategy['recommended_actions']:
                    st.write(f"• {action}")
            
            with col2:
                st.metric("Risk Level", strategy['risk_level'])
                st.metric("Timeline", strategy['expected_timeline'])
                
                # Market context
                if 'market_context' in strategy_data:
                    context = strategy_data['market_context']
                    sentiment_color = "🟢" if context['overall_sentiment'] > 0 else "🔴" if context['overall_sentiment'] < 0 else "🟡"
                    st.metric("Market Sentiment", f"{sentiment_color} {context['overall_sentiment']:.3f}")
            
            # AI Explanation
            if 'explanation' in strategy:
                st.markdown('<div class="explanation-box">', unsafe_allow_html=True)
                st.markdown("### 🤖 AI Analysis")
                st.write(strategy['explanation'])
                st.markdown('</div>', unsafe_allow_html=True)

def sip_calculator():
    """SIP calculator and recommendation"""
    st.header("💰 SIP Calculator")
    
    with st.form("sip_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            monthly_income = st.number_input(
                "Monthly Income (₹)",
                min_value=10000,
                value=50000,
                step=5000
            )
        
        with col2:
            monthly_expenses = st.number_input(
                "Monthly Expenses (₹)",
                min_value=5000,
                value=30000,
                step=2500
            )
        
        with col3:
            risk_profile = st.selectbox(
                "Risk Profile",
                ["low", "medium", "high"]
            )
        
        submitted = st.form_submit_button("Calculate SIP")
        
        if submitted:
            if monthly_expenses >= monthly_income:
                st.error("Monthly expenses should be less than monthly income!")
            else:
                request_data = {
                    "monthly_income": monthly_income,
                    "monthly_expenses": monthly_expenses,
                    "risk_profile": risk_profile
                }
                
                with st.spinner("Calculating SIP recommendation..."):
                    sip_data = make_api_request("/sip/recommend", "POST", request_data)
                
                if sip_data and "recommendation" in sip_data:
                    recommendation = sip_data["recommendation"]
                    
                    st.success("✅ SIP recommendation calculated!")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Recommended SIP", f"₹{recommendation['recommended_sip_amount']:,.0f}")
                    with col2:
                        st.metric("% of Income", f"{recommendation['percentage_of_income']:.1f}%")
                    with col3:
                        st.metric("Investment Horizon", f"{recommendation['investment_horizon_years']} years")
                    with col4:
                        st.metric("Expected Corpus", f"₹{recommendation['expected_corpus']:,.0f}")
                    
                    # AI Explanation
                    if 'explanation' in recommendation:
                        st.markdown('<div class="explanation-box">', unsafe_allow_html=True)
                        st.markdown("### 🤖 SIP Analysis")
                        st.write(recommendation['explanation'])
                        st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main application function"""
    st.markdown('<h1 class="main-header">GenAI FinVest</h1>', unsafe_allow_html=True)
    st.markdown("### 🤖 Autonomous Generative Investment Advisor for Retail India")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Select Page",
        ["Dashboard", "Portfolio Optimizer", "Investment Strategy", "SIP Calculator", "Market Analysis"]
    )
    
    # API health check
    health_status = make_api_request("/health")
    if health_status:
        st.sidebar.success("🟢 API Connected")
    else:
        st.sidebar.error("🔴 API Disconnected")
        st.error("Backend API is not available. Please start the backend server.")
        return
    
    # Page routing
    if page == "Dashboard":
        st.header("📈 Dashboard")
        display_market_overview()
        
        col1, col2 = st.columns([1, 1])
        with col1:
            display_top_stocks()
        with col2:
            display_sentiment_analysis()
    
    elif page == "Portfolio Optimizer":
        portfolio_optimizer()
    
    elif page == "Investment Strategy":
        investment_strategy()
    
    elif page == "SIP Calculator":
        sip_calculator()
    
    elif page == "Market Analysis":
        st.header("📊 Detailed Market Analysis")
        display_market_overview()
        display_sentiment_analysis()
        
        # Additional analysis
        st.subheader("Market Insights")
        insights_data = make_api_request("/insights/market")
        if insights_data and "explanation" in insights_data:
            st.markdown('<div class="explanation-box">', unsafe_allow_html=True)
            st.markdown("### 🤖 AI Market Analysis")
            st.write(insights_data['explanation'])
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**GenAI FinVest** v1.0")
    st.sidebar.markdown("Built with Streamlit & FastAPI")

if __name__ == "__main__":
    main()