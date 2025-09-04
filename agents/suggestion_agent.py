from agents.base_agent import BaseAgent, AgentContext
from models.qwen_client import QwenClient
from typing import Dict, List, Any
import json
from datetime import datetime

class SuggestionAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Financial Advisor",
            description="Provides personalized financial suggestions and recommendations"
        )
        self.qwen_client = QwenClient()
        
    async def process(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Generate personalized financial suggestions"""
        self.update_context(context)
        
        # Generate investment suggestions
        investment_suggestions = await self._generate_investment_suggestions(context, user_input)
        
        # Generate savings suggestions
        savings_suggestions = await self._generate_savings_suggestions(context, user_input)
        
        # Generate risk management suggestions
        risk_suggestions = await self._generate_risk_management_suggestions(context, user_input)
        
        # Generate educational suggestions
        education_suggestions = await self._generate_education_suggestions(context, user_input)
        
        # Create final advisor response
        advisor_response = await self._create_advisor_response(
            context, user_input, {
                "investment": investment_suggestions,
                "savings": savings_suggestions,
                "risk_management": risk_suggestions,
                "education": education_suggestions
            }
        )
        
        return {
            "agent": self.name,
            "suggestions": {
                "investment": investment_suggestions,
                "savings": savings_suggestions,
                "risk_management": risk_suggestions,
                "education": education_suggestions
            },
            "advisor_response": advisor_response,
            "timestamp": datetime.now().isoformat()
        }
    
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data for suggestion opportunities"""
        return await self._generate_comprehensive_suggestions(data)
    
    async def _generate_investment_suggestions(self, context: AgentContext, user_input: str) -> List[Dict[str, Any]]:
        """Generate investment suggestions"""
        system_prompt = """
Generate specific investment suggestions based on the client's profile and current market conditions.
Consider risk tolerance, time horizon, and investment goals.

Provide suggestions in JSON format:
[
    {
        "suggestion": "specific investment recommendation",
        "rationale": "why this is recommended",
        "risk_level": "low/medium/high",
        "expected_return": "estimated return range",
        "time_horizon": "recommended holding period",
        "allocation": "suggested portfolio percentage",
        "pros": ["advantages"],
        "cons": ["potential drawbacks"]
    }
]
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "market_data": context.market_data,
            "analysis_results": context.analysis_results,
            "user_query": user_input
        }
        
        # Serialize data to handle numpy types
        serialized_context_data = self._serialize_data(context_data)
        
        messages = [{
            'role': 'user',
            'content': f"Generate investment suggestions for: {json.dumps(serialized_context_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return [{"suggestion": response}]
    
    async def _generate_savings_suggestions(self, context: AgentContext, user_input: str) -> List[Dict[str, Any]]:
        """Generate savings and budgeting suggestions"""
        system_prompt = """
Generate savings and budgeting suggestions to help the client achieve their financial goals.

Provide suggestions in JSON format:
[
    {
        "suggestion": "specific savings recommendation",
        "category": "emergency fund/goal saving/retirement/etc",
        "target_amount": "recommended amount",
        "timeline": "timeframe to achieve",
        "strategy": "how to implement",
        "automation_tips": ["ways to automate this"]
    }
]
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "user_query": user_input
        }
        
        messages = [{
            'role': 'user',
            'content': f"Generate savings suggestions for: {json.dumps(context_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return [{"suggestion": response}]
    
    async def _generate_risk_management_suggestions(self, context: AgentContext, user_input: str) -> List[Dict[str, Any]]:
        """Generate risk management suggestions"""
        system_prompt = """
Generate risk management suggestions including insurance, diversification, and protection strategies.

Provide suggestions in JSON format:
[
    {
        "suggestion": "specific risk management recommendation",
        "risk_type": "type of risk being addressed",
        "protection_method": "how to protect against this risk",
        "priority": "high/medium/low",
        "cost_estimate": "estimated cost if applicable",
        "implementation_steps": ["steps to implement"]
    }
]
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "user_query": user_input
        }
        
        messages = [{
            'role': 'user',
            'content': f"Generate risk management suggestions for: {json.dumps(context_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return [{"suggestion": response}]
    
    async def _generate_education_suggestions(self, context: AgentContext, user_input: str) -> List[Dict[str, Any]]:
        """Generate financial education suggestions"""
        system_prompt = """
Generate financial education suggestions to help the client improve their financial knowledge.

Provide suggestions in JSON format:
[
    {
        "topic": "financial topic to learn about",
        "reason": "why this is important for the client",
        "resources": ["recommended learning resources"],
        "time_commitment": "estimated time to learn",
        "practical_application": "how to apply this knowledge"
    }
]
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "conversation_history": [msg.content for msg in context.conversation_history[-5:]],
            "user_query": user_input
        }
        
        messages = [{
            'role': 'user',
            'content': f"Generate education suggestions for: {json.dumps(context_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return [{"topic": "Financial Planning Basics", "reason": response}]
    
    async def _create_advisor_response(
        self, 
        context: AgentContext, 
        user_input: str, 
        all_suggestions: Dict[str, Any]
    ) -> str:
        """Create final human-like advisor response"""
        system_prompt = """
You are an experienced financial advisor having a conversation with a client. 
Based on all the analysis and suggestions, provide a warm, professional, and comprehensive response.

Your response should:
- Sound natural and conversational
- Address the client's specific question
- Incorporate relevant suggestions naturally
- Show empathy and understanding
- Provide clear next steps
- Include appropriate disclaimers
- Use phrases like "In my experience...", "I recommend...", "Let's consider..."

Make it feel like talking to a real financial advisor who cares about the client's success.
"""
        
        conversation_context = "\n".join([
            f"{msg.role}: {msg.content}" 
            for msg in context.conversation_history[-5:]
        ]) if context.conversation_history else "First conversation"
        
        # Serialize data to handle numpy types
        serialized_profile = self._serialize_data(context.user_profile)
        serialized_suggestions = self._serialize_data(all_suggestions)
        serialized_market_data = self._serialize_data(context.market_data)
        
        messages = [{
            'role': 'user',
            'content': f"""
Client question: {user_input}

Client profile: {json.dumps(serialized_profile, indent=2)}

Recent conversation: {conversation_context}

Suggestions generated: {json.dumps(serialized_suggestions, indent=2)}

Market context: {json.dumps(serialized_market_data, indent=2)}

Please provide a comprehensive advisor response.
"""
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.8
        )
        
        return response
    
    async def _generate_comprehensive_suggestions(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive suggestions from data"""
        return {
            "comprehensive_suggestions": "Generated based on all available data",
            "data_analyzed": data
        }
        
        # Apply similar changes to all other methods that use json.dumps
        # (_generate_savings_suggestions, _generate_risk_management_suggestions, _generate_education_suggestions)
        
        # In the summary section:
        serialized_profile = self._serialize_data(context.user_profile)
        serialized_suggestions = self._serialize_data(all_suggestions)
        serialized_market_data = self._serialize_data(context.market_data)
        
        summary = f"""
        Suggestions generated for user query: {user_input}
        
        Client profile: {json.dumps(serialized_profile, indent=2)}
        
        All suggestions: {json.dumps(serialized_suggestions, indent=2)}
        
        Market context: {json.dumps(serialized_market_data, indent=2)}
        """