from agents.base_agent import BaseAgent, AgentContext
from models.qwen_client import QwenClient
from services.financial_data import FinancialDataService
from typing import Dict, List, Any
import json

class AnalysisAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Financial Analyzer",
            description="Analyzes financial data and market conditions"
        )
        self.qwen_client = QwenClient()
        self.data_service = FinancialDataService()
        
    async def process(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Process user request for financial analysis"""
        self.update_context(context)
        
        # Extract symbols or topics from user input
        symbols = self._extract_symbols(user_input)
        
        # Gather financial data
        financial_data = await self._gather_financial_data(symbols)
        
        # Perform analysis
        analysis = await self.analyze(financial_data)
        
        # Generate human-like response
        response = await self._generate_advisor_response(user_input, analysis, financial_data)
        
        return {
            "agent": self.name,
            "analysis": analysis,
            "response": response,
            "data": financial_data
        }
    
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze financial data using QWEN"""
        return await self.qwen_client.analyze_financial_data(data, "comprehensive")
    
    def _extract_symbols(self, text: str) -> List[str]:
        """Extract stock symbols from user input"""
        import re
        
        # Look for explicit stock symbols ($ prefix or known patterns)
        explicit_symbols = re.findall(r'\$([A-Z]{1,5})\b', text.upper())
        
        # Look for ticker symbols in context (avoid common English words)
        potential_symbols = re.findall(r'\b[A-Z]{2,5}\b', text.upper())
        
        # Filter out common English words that aren't stock symbols
        common_words = {
            'THE', 'AND', 'FOR', 'ARE', 'BUT', 'NOT', 'YOU', 'ALL', 'CAN', 'HER', 'WAS', 'ONE', 'OUR',
            'HAD', 'BUT', 'HAS', 'HIS', 'HIM', 'HOW', 'MAN', 'NEW', 'NOW', 'OLD', 'SEE', 'TWO', 'WHO',
            'BOY', 'DID', 'ITS', 'LET', 'PUT', 'SAY', 'SHE', 'TOO', 'USE', 'DAY', 'GET', 'MAY', 'WAY',
            'WILL', 'WORK', 'YEAR', 'BACK', 'CALL', 'CAME', 'EACH', 'EVEN', 'FIND', 'GIVE', 'GOOD',
            'HAND', 'HERE', 'JUST', 'KEEP', 'KIND', 'KNOW', 'LAST', 'LIFE', 'LIVE', 'LOOK', 'MADE',
            'MAKE', 'MOST', 'MOVE', 'MUCH', 'NAME', 'NEED', 'NEXT', 'ONLY', 'OPEN', 'OVER', 'PART',
            'PLAY', 'RIGHT', 'SAID', 'SAME', 'SEEM', 'SHOW', 'SIDE', 'TAKE', 'TELL', 'THAN', 'THAT',
            'THEM', 'THEY', 'THIS', 'TIME', 'TURN', 'VERY', 'WANT', 'WATER', 'WELL', 'WENT', 'WERE',
            'WHAT', 'WHEN', 'WHERE', 'WHICH', 'WHILE', 'WITH', 'WORD', 'WOULD', 'WRITE', 'YOUR',
            'ABOUT', 'AFTER', 'AGAIN', 'BEFORE', 'BEING', 'BELOW', 'BETWEEN', 'COULD', 'DURING',
            'EVERY', 'FIRST', 'GREAT', 'GROUP', 'HOUSE', 'LARGE', 'LITTLE', 'NEVER', 'OTHER',
            'PLACE', 'POINT', 'RIGHT', 'SMALL', 'SOUND', 'STILL', 'SUCH', 'THEIR', 'THERE',
            'THESE', 'THINK', 'THREE', 'THROUGH', 'UNDER', 'UNTIL', 'WHERE', 'WHILE', 'WORLD',
            'WOULD', 'WRITE', 'YOUNG', 'STOCK', 'MARKET', 'PRICE', 'TRADE', 'INVEST', 'MONEY',
            'HELP', 'NEED', 'WANT', 'LIKE', 'THINK', 'KNOW', 'SHOULD', 'COULD', 'WOULD', 'MY',
            'IF', 'ME', 'OF', 'TO', 'IN', 'IS', 'IT', 'ON', 'AS', 'AT', 'BE', 'OR', 'AN', 'BY', 'UP'
        }
        
        # Filter potential symbols
        filtered_symbols = [s for s in potential_symbols if s not in common_words and len(s) >= 2]
        
        # Combine explicit and filtered symbols
        symbols = list(set(explicit_symbols + filtered_symbols))
        
        # Common company name to symbol mapping
        symbol_map = {
            'APPLE': 'AAPL', 'MICROSOFT': 'MSFT', 'GOOGLE': 'GOOGL', 'ALPHABET': 'GOOGL',
            'AMAZON': 'AMZN', 'TESLA': 'TSLA', 'META': 'META', 'FACEBOOK': 'META',
            'NVIDIA': 'NVDA', 'NETFLIX': 'NFLX', 'DISNEY': 'DIS', 'WALMART': 'WMT',
            'JOHNSON': 'JNJ', 'VISA': 'V', 'MASTERCARD': 'MA', 'PAYPAL': 'PYPL',
            'INTEL': 'INTC', 'AMD': 'AMD', 'ORACLE': 'ORCL', 'SALESFORCE': 'CRM'
        }
        
        # Check for company names in text
        for company, symbol in symbol_map.items():
            if company in text.upper():
                symbols.append(symbol)
        
        # Remove duplicates and return, default to SPY if no symbols found
        unique_symbols = list(set(symbols)) if symbols else ['SPY']
        
        # Validate symbols (basic check for reasonable ticker format)
        valid_symbols = []
        for symbol in unique_symbols:
            if re.match(r'^[A-Z]{1,5}$', symbol) and symbol not in common_words:
                valid_symbols.append(symbol)
        
        return valid_symbols if valid_symbols else ['SPY']
    
        # Common symbols mapping
        symbol_map = {
            'APPLE': 'AAPL', 'MICROSOFT': 'MSFT', 'GOOGLE': 'GOOGL',
            'AMAZON': 'AMZN', 'TESLA': 'TSLA', 'META': 'META',
            'NVIDIA': 'NVDA', 'NETFLIX': 'NFLX'
        }
        
        for word, symbol in symbol_map.items():
            if word in text.upper():
                symbols.append(symbol)
        
        return list(set(symbols)) if symbols else ['SPY']  # Default to S&P 500 ETF
    
    async def _gather_financial_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Gather comprehensive financial data"""
        data = {
            "stocks": {},
            "market_overview": await self.data_service.get_market_overview(),
            "economic_indicators": await self.data_service.get_economic_indicators()
        }
        
        for symbol in symbols[:5]:  # Limit to 5 symbols
            stock_data = await self.data_service.get_stock_data(symbol)
            if "error" not in stock_data:
                data["stocks"][symbol] = stock_data
        
        return data
    
    async def _generate_advisor_response(
        self, 
        user_input: str, 
        analysis: Dict[str, Any], 
        financial_data: Dict[str, Any]
    ) -> str:
        """Generate human-like financial advisor response"""
        
        system_prompt = """
You are a seasoned financial advisor with 20+ years of experience. You speak in a warm, 
professional, and conversational tone. You explain complex financial concepts in simple terms 
and always consider the client's best interests. You use phrases like "In my experience...", 
"I've seen this before...", "Let me break this down for you...", and "Here's what I recommend..."

Always:
- Be empathetic and understanding
- Provide actionable advice
- Explain your reasoning
- Consider risk tolerance
- Mention important disclaimers naturally
- Use real-world examples when helpful
"""
        
        # Serialize data to handle numpy types
        serialized_analysis = self._serialize_data(analysis)
        serialized_financial_data = self._serialize_data(financial_data)
        
        summary = f"""
        Analysis completed for user query: {user_input}
        
        Analysis results: {json.dumps(serialized_analysis, indent=2)}
        
        Market data summary: {json.dumps(serialized_financial_data, indent=2)}
        """
        # Serialize data to handle numpy types
        serialized_analysis = self._serialize_data(analysis)
        serialized_financial_data = self._serialize_data(financial_data)
        
        messages = [{
            'role': 'user',
            'content': f"""
User Query: {user_input}

Analysis Results: {json.dumps(serialized_analysis, indent=2)}

Market data summary: {json.dumps(serialized_financial_data, indent=2)}

Please provide a comprehensive response as an experienced financial advisor.
"""
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.8
        )
        
        return response