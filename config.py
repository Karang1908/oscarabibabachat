import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Alibaba Cloud DashScope Configuration
    DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY')
    
    # QWEN Model Configuration
    QWEN_MODEL = 'qwen-max'  # or 'qwen-plus', 'qwen-turbo'
    
    # Financial Data APIs
    ALPHA_VANTAGE_API_KEY = os.getenv('ALPHA_VANTAGE_API_KEY')
    FINNHUB_API_KEY = os.getenv('FINNHUB_API_KEY')
    
    # Application Settings
    APP_PORT = int(os.getenv('APP_PORT', 8501))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Agent Configuration
    MAX_CONVERSATION_HISTORY = 20
    ANALYSIS_REFRESH_INTERVAL = 300  # 5 minutes
    
    @classmethod
    def validate(cls):
        if not cls.DASHSCOPE_API_KEY:
            raise ValueError("DASHSCOPE_API_KEY is required")
        return True