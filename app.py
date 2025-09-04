import streamlit as st
import asyncio
import json
from datetime import datetime
from orchestrator import FinancialAdvisorOrchestrator
from config import Config
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# Configure Streamlit page
st.set_page_config(
    page_title="AI Financial Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    font-weight: bold;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}

.chat-message {
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 0.5rem 0;
    border-left: 4px solid #1f77b4;
    color: black;
}

.user-message {
    background-color: #f0f2f6;
    border-left-color: #ff7f0e;
    color: black;
}

.assistant-message {
    background-color: #e8f4fd;
    border-left-color: #1f77b4;
    color: black;
}

.metric-card {
    background-color: white;
    padding: 1rem;
    border-radius: 0.5rem;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    margin: 0.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = None
if 'session_initialized' not in st.session_state:
    st.session_state.session_initialized = False
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {}

# Async wrapper for Streamlit
def run_async(coro):
    """Run async function in Streamlit"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)

# Main app
def main():
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Financial Advisor</h1>', unsafe_allow_html=True)
    st.markdown("*Powered by Alibaba Cloud QWEN Models*")
    
    # Sidebar for user profile and settings
    with st.sidebar:
        st.header("👤 Your Profile")
        
        # User profile form - Changed form key to avoid conflict
        with st.form("profile_form"):
            name = st.text_input("Name", value=st.session_state.user_profile.get('name', ''))
            age = st.number_input("Age", min_value=18, max_value=100, value=st.session_state.user_profile.get('age', 30))
            
            risk_tolerance = st.selectbox(
                "Risk Tolerance",
                ["Conservative", "Moderate", "Aggressive"],
                index=["Conservative", "Moderate", "Aggressive"].index(
                    st.session_state.user_profile.get('risk_tolerance', 'Moderate')
                )
            )
            
            investment_experience = st.selectbox(
                "Investment Experience",
                ["Beginner", "Intermediate", "Advanced"],
                index=["Beginner", "Intermediate", "Advanced"].index(
                    st.session_state.user_profile.get('investment_experience', 'Beginner')
                )
            )
            
            annual_income = st.number_input(
                "Annual Income ($)", 
                min_value=0, 
                value=st.session_state.user_profile.get('annual_income', 50000),
                step=5000
            )
            
            investment_goals = st.multiselect(
                "Investment Goals",
                ["Retirement", "Emergency Fund", "House Down Payment", "Education", "Wealth Building", "Income Generation"],
                default=st.session_state.user_profile.get('investment_goals', [])
            )
            
            time_horizon = st.selectbox(
                "Investment Time Horizon",
                ["Short-term (< 2 years)", "Medium-term (2-10 years)", "Long-term (> 10 years)"],
                index=["Short-term (< 2 years)", "Medium-term (2-10 years)", "Long-term (> 10 years)"].index(
                    st.session_state.user_profile.get('time_horizon', 'Medium-term (2-10 years)')
                )
            )
            
            submitted = st.form_submit_button("Update Profile")
            
            if submitted:
                st.session_state.user_profile = {
                    'name': name,
                    'age': age,
                    'risk_tolerance': risk_tolerance,
                    'investment_experience': investment_experience,
                    'annual_income': annual_income,
                    'investment_goals': investment_goals,
                    'time_horizon': time_horizon,
                    'updated_at': datetime.now().isoformat()
                }
                st.success("Profile updated!")
                
                # Update orchestrator if initialized
                if st.session_state.orchestrator:
                    run_async(st.session_state.orchestrator.update_user_profile(st.session_state.user_profile))
        
        # Market overview
        st.header("📊 Market Overview")
        if st.session_state.orchestrator:
            try:
                market_data = run_async(st.session_state.orchestrator.get_market_summary())
                
                if 'indices' in market_data:
                    for index, data in market_data['indices'].items():
                        index_name = {
                            '^GSPC': 'S&P 500',
                            '^DJI': 'Dow Jones',
                            '^IXIC': 'NASDAQ',
                            '^RUT': 'Russell 2000'
                        }.get(index, index)
                        
                        change_color = "🟢" if data.get('change_percent', 0) >= 0 else "🔴"
                        st.metric(
                            label=f"{change_color} {index_name}",
                            value=f"{data.get('current', 0):.2f}",
                            delta=f"{data.get('change_percent', 0):.2f}%"
                        )
            except Exception as e:
                st.error(f"Error loading market data: {e}")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Chat interface
        st.header("💬 Chat with Your Financial Advisor")
        
        # Initialize session if needed
        if not st.session_state.session_initialized:
            if st.button("🚀 Start Financial Advisory Session", type="primary"):
                try:
                    # Validate configuration
                    Config.validate()
                    
                    # Initialize orchestrator
                    st.session_state.orchestrator = FinancialAdvisorOrchestrator()
                    
                    # Initialize session
                    result = run_async(st.session_state.orchestrator.initialize_session(st.session_state.user_profile))
                    
                    st.session_state.session_initialized = True
                    st.session_state.conversation_history = [{
                        'role': 'assistant',
                        'content': result['welcome_message'],
                        'timestamp': datetime.now().isoformat()
                    }]
                    
                    st.success("Session initialized! You can now chat with your AI financial advisor.")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Failed to initialize session: {e}")
                    st.info("Please check your .env file and ensure DASHSCOPE_API_KEY is set correctly.")
        
        # Chat interface (only show if session is initialized)
        if st.session_state.session_initialized:
            # Display conversation history
            chat_container = st.container()
            
            with chat_container:
                for message in st.session_state.conversation_history:
                    role = message['role']
                    content = message['content']
                    timestamp = message.get('timestamp', '')
                    
                    if role == 'user':
                        st.markdown(f"""
                        <div class="chat-message user-message">
                            <strong>You:</strong> {content}
                            <br><small>{timestamp}</small>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="chat-message assistant-message">
                            <strong>💼 Your Advisor:</strong> {content}
                            <br><small>{timestamp}</small>
                        </div>
                        """, unsafe_allow_html=True)
            
            # Chat input
            user_input = st.chat_input("Ask your financial advisor anything...")
            
            if user_input:
                # Add user message to history
                st.session_state.conversation_history.append({
                    'role': 'user',
                    'content': user_input,
                    'timestamp': datetime.now().isoformat()
                })
                
                # Process with orchestrator
                with st.spinner("🤔 Your advisor is thinking..."):
                    try:
                        result = run_async(st.session_state.orchestrator.process_user_input(user_input))
                        
                        # Add assistant response to history
                        st.session_state.conversation_history.append({
                            'role': 'assistant',
                            'content': result['response'],
                            'timestamp': result['timestamp']
                        })
                        
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error processing your request: {e}")
    
    with col2:
        # Additional features
        st.header("🔧 Tools & Insights")
        
        if st.session_state.session_initialized:
            # Quick actions
            st.subheader("⚡ Quick Actions")
            
            if st.button("📈 Market Analysis"):
                user_input = "Can you provide a comprehensive analysis of the current market conditions?"
                # Process this as if user typed it
                st.session_state.conversation_history.append({
                    'role': 'user',
                    'content': user_input,
                    'timestamp': datetime.now().isoformat()
                })
                
                with st.spinner("Analyzing markets..."):
                    result = run_async(st.session_state.orchestrator.process_user_input(user_input))
                    st.session_state.conversation_history.append({
                        'role': 'assistant',
                        'content': result['response'],
                        'timestamp': result['timestamp']
                    })
                st.rerun()
            
            if st.button("💰 Portfolio Review"):
                user_input = "Can you help me review and optimize my investment portfolio?"
                st.session_state.conversation_history.append({
                    'role': 'user',
                    'content': user_input,
                    'timestamp': datetime.now().isoformat()
                })
                
                with st.spinner("Reviewing portfolio..."):
                    result = run_async(st.session_state.orchestrator.process_user_input(user_input))
                    st.session_state.conversation_history.append({
                        'role': 'assistant',
                        'content': result['response'],
                        'timestamp': result['timestamp']
                    })
                st.rerun()
            
            if st.button("🎯 Financial Planning"):
                user_input = "Can you help me create a comprehensive financial plan based on my goals?"
                st.session_state.conversation_history.append({
                    'role': 'user',
                    'content': user_input,
                    'timestamp': datetime.now().isoformat()
                })
                
                with st.spinner("Creating financial plan..."):
                    result = run_async(st.session_state.orchestrator.process_user_input(user_input))
                    st.session_state.conversation_history.append({
                        'role': 'assistant',
                        'content': result['response'],
                        'timestamp': result['timestamp']
                    })
                st.rerun()
            
            # Session info
            st.subheader("ℹ️ Session Info")
            st.info(f"Messages: {len(st.session_state.conversation_history)}")
            
            if st.button("🔄 Reset Session"):
                st.session_state.session_initialized = False
                st.session_state.conversation_history = []
                st.session_state.orchestrator = None
                st.success("Session reset!")
                st.rerun()

if __name__ == "__main__":
    main()