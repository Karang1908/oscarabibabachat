# 🤖 AI Financial Advisor

A realtime financial advisor powered by Alibaba Cloud's QWEN models with an advanced agentic workflow.

## Features

- **🧠 Agentic Workflow**: Analysis → Reasoning → Planning → Suggestions
- **💬 Human-like Conversations**: Natural, empathetic financial advice
- **📊 Real-time Market Data**: Live market analysis and insights
- **🎯 Personalized Planning**: Tailored financial strategies
- **📱 Modern Interface**: Beautiful Streamlit web application

## Quick Start

### 1. Get Your Alibaba Cloud API Key

1. Go to [Alibaba Cloud DashScope](https://dashscope.aliyun.com/)
2. Sign up/login with your Alibaba Cloud account
3. Navigate to API Keys section
4. Create a new API key for DashScope
5. Copy your API key

### 2. Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your API key
# Replace 'your_dashscope_api_key_here' with your actual API key
```

### 3. Run the Application

```bash
# Simple setup and run
python run.py
```

Or manually:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

### 4. Access the Application

Open your browser and go to: `http://localhost:8501`

## Architecture

### Agentic Workflow

1. **Analysis Agent** 📊
   - Analyzes financial data and market conditions
   - Extracts insights from user queries
   - Provides data-driven analysis

2. **Reasoning Agent** 🧠
   - Processes user profile and context
   - Reasons through market conditions
   - Synthesizes information for decision making

3. **Planning Agent** 📋
   - Creates short, medium, and long-term plans
   - Develops actionable strategies
   - Provides timeline-based recommendations

4. **Suggestion Agent** 💡
   - Generates personalized suggestions
   - Creates human-like advisor responses
   - Provides educational recommendations

### Technology Stack

- **AI Models**: Alibaba Cloud QWEN (qwen-max, qwen-plus, qwen-turbo)
- **Backend**: Python, AsyncIO
- **Frontend**: Streamlit
- **Data**: yfinance, real-time market APIs
- **Visualization**: Plotly

## Configuration

### Environment Variables

```env
# Required
DASHSCOPE_API_KEY=your_api_key_here

# Optional
ALPHA_VANTAGE_API_KEY=your_key  # For additional market data
FINNHUB_API_KEY=your_key        # For additional market data
APP_PORT=8501                   # Application port
DEBUG=True                      # Debug mode
```

### User Profile Configuration

The application collects:
- Personal information (age, income)
- Risk tolerance
- Investment experience
- Financial goals
- Time horizon

## Usage Examples

### Sample Conversations

**Portfolio Analysis:**