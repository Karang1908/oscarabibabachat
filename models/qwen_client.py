import dashscope
from dashscope import Generation
from typing import List, Dict, Any, Optional
import json
import numpy as np
from config import Config

class QwenClient:
    def __init__(self):
        dashscope.api_key = Config.DASHSCOPE_API_KEY
        # Configure for international access via Singapore region
        dashscope.base_http_api_url = "https://dashscope-intl.aliyuncs.com/api/v1"
        self.model = Config.QWEN_MODEL
    
    def _serialize_data(self, data: Any) -> Any:
        """Convert numpy types to native Python types for JSON serialization"""
        if isinstance(data, dict):
            return {key: self._serialize_data(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._serialize_data(item) for item in data]
        elif isinstance(data, (np.integer, np.int64, np.int32)):
            return int(data)
        elif isinstance(data, (np.floating, np.float64, np.float32)):
            return float(data)
        elif isinstance(data, np.ndarray):
            return data.tolist()
        else:
            return data
        
    async def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate response using QWEN model"""
        try:
            # Prepare messages for QWEN
            formatted_messages = []
            
            if system_prompt:
                formatted_messages.append({
                    'role': 'system',
                    'content': system_prompt
                })
                
            formatted_messages.extend(messages)
            
            response = Generation.call(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                result_format='message'
            )
            
            if response.status_code == 200:
                return response.output.choices[0].message.content
            else:
                raise Exception(f"QWEN API Error: {response.message}")
                
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I apologize, but I'm experiencing technical difficulties. Please try again."
    
    async def analyze_financial_data(
        self, 
        data: Dict[str, Any], 
        analysis_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """Analyze financial data using QWEN"""
        
        system_prompt = f"""
You are an expert financial analyst. Analyze the provided financial data and provide insights.
Analysis type: {analysis_type}

Provide your analysis in JSON format with the following structure:
{{
    "summary": "Brief summary of key findings",
    "trends": ["List of identified trends"],
    "risks": ["List of potential risks"],
    "opportunities": ["List of opportunities"],
    "recommendations": ["List of actionable recommendations"],
    "confidence_score": 0.85
}}
"""
        
        # Serialize data to handle numpy types
        serialized_data = self._serialize_data(data)
        
        messages = [{
            'role': 'user',
            'content': f"Please analyze this financial data: {json.dumps(serialized_data, indent=2)}"
        }]
        
        response = await self.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "summary": response,
                "trends": [],
                "risks": [],
                "opportunities": [],
                "recommendations": [],
                "confidence_score": 0.5
            }