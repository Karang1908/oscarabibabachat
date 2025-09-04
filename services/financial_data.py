import yfinance as yf
import requests
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from config import Config
import asyncio
import aiohttp

class FinancialDataService:
    def __init__(self):
        self.alpha_vantage_key = Config.ALPHA_VANTAGE_API_KEY
        self.finnhub_key = Config.FINNHUB_API_KEY
    
    def _serialize_data(self, data: Any) -> Any:
        """Convert numpy types to JSON-serializable Python types"""
        if isinstance(data, dict):
            return {key: self._serialize_data(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._serialize_data(item) for item in data]
        elif isinstance(data, (np.integer, np.int64)):
            return int(data)
        elif isinstance(data, (np.floating, np.float64)):
            return float(data)
        elif isinstance(data, np.ndarray):
            return data.tolist()
        elif pd.isna(data):
            return None
        else:
            return data
        
    async def get_stock_data(self, symbol: str, period: str = "1mo") -> Dict[str, Any]:
        """Get stock data using yfinance"""
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period=period)
            info = stock.info
            
            data = {
                "symbol": symbol,
                "current_price": info.get('currentPrice', hist['Close'].iloc[-1]),
                "previous_close": info.get('previousClose', hist['Close'].iloc[-2]),
                "market_cap": info.get('marketCap'),
                "pe_ratio": info.get('trailingPE'),
                "dividend_yield": info.get('dividendYield'),
                "52_week_high": info.get('fiftyTwoWeekHigh'),
                "52_week_low": info.get('fiftyTwoWeekLow'),
                "volume": hist['Volume'].iloc[-1],
                "avg_volume": hist['Volume'].mean(),
                "price_history": hist.to_dict('records')[-30:],  # Last 30 days
                "company_name": info.get('longName', symbol),
                "sector": info.get('sector'),
                "industry": info.get('industry')
            }
            return self._serialize_data(data)
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {e}")
            return {"error": str(e), "symbol": symbol}
    
    async def get_market_overview(self) -> Dict[str, Any]:
        """Get overall market data"""
        try:
            # Major indices
            indices = ["^GSPC", "^DJI", "^IXIC", "^RUT"]  # S&P 500, Dow, NASDAQ, Russell 2000
            market_data = {}
            
            for index in indices:
                ticker = yf.Ticker(index)
                hist = ticker.history(period="5d")
                if not hist.empty:
                    current = hist['Close'].iloc[-1]
                    previous = hist['Close'].iloc[-2]
                    change = ((current - previous) / previous) * 100
                    
                    market_data[index] = {
                        "current": current,
                        "change_percent": change,
                        "volume": hist['Volume'].iloc[-1]
                    }
            
            data = {
                "indices": market_data,
                "timestamp": datetime.now().isoformat(),
                "market_status": self._get_market_status()
            }
            return self._serialize_data(data)
        except Exception as e:
            print(f"Error fetching market overview: {e}")
            return {"error": str(e)}
    
    def _get_market_status(self) -> str:
        """Determine if market is open or closed"""
        now = datetime.now()
        # Simplified market hours (9:30 AM - 4:00 PM ET, weekdays)
        if now.weekday() >= 5:  # Weekend
            return "closed"
        elif 9.5 <= now.hour + now.minute/60 <= 16:  # Market hours
            return "open"
        else:
            return "closed"
    
    async def get_economic_indicators(self) -> Dict[str, Any]:
        """Get key economic indicators"""
        try:
            # Using yfinance for some economic data
            indicators = {
                "treasury_10y": "^TNX",
                "vix": "^VIX",
                "dxy": "DX-Y.NYB",  # Dollar Index
                "gold": "GC=F",
                "oil": "CL=F"
            }
            
            economic_data = {}
            for name, symbol in indicators.items():
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period="5d")
                    if not hist.empty:
                        current = hist['Close'].iloc[-1]
                        previous = hist['Close'].iloc[-2]
                        change = ((current - previous) / previous) * 100
                        
                        economic_data[name] = {
                            "value": current,
                            "change_percent": change
                        }
                except:
                    continue
            
            return self._serialize_data(economic_data)
        except Exception as e:
            print(f"Error fetching economic indicators: {e}")
            return {"error": str(e)}