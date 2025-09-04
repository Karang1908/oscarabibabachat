from agents.base_agent import BaseAgent, AgentContext
from models.qwen_client import QwenClient
from typing import Dict, List, Any
import json
from datetime import datetime

class ReasoningAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Financial Reasoner",
            description="Processes and reasons through financial data and user context"
        )
        self.qwen_client = QwenClient()
        
    async def process(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Process user input with contextual reasoning"""
        self.update_context(context)
        
        # Analyze user profile and goals
        user_analysis = await self._analyze_user_profile(context.user_profile)
        
        # Reason through market conditions
        market_reasoning = await self._reason_market_conditions(context.market_data)
        
        # Contextual reasoning based on conversation history
        conversation_context = await self._analyze_conversation_context(context.conversation_history)
        
        # Synthesize reasoning
        reasoning_synthesis = await self._synthesize_reasoning(
            user_analysis, market_reasoning, conversation_context, user_input
        )
        
        return {
            "agent": self.name,
            "user_analysis": user_analysis,
            "market_reasoning": market_reasoning,
            "conversation_context": conversation_context,
            "synthesis": reasoning_synthesis
        }
    
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data for reasoning patterns"""
        return await self._synthesize_reasoning(
            data.get('user_profile', {}),
            data.get('market_data', {}),
            data.get('conversation_history', []),
            data.get('current_query', '')
        )
    
    async def _analyze_user_profile(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze user profile for financial reasoning"""
        system_prompt = """
You are a financial advisor analyzing a client's profile. Consider their:
- Risk tolerance
- Investment goals
- Time horizon
- Financial situation
- Previous investment experience

Provide insights in JSON format:
{
    "risk_assessment": "conservative/moderate/aggressive",
    "investment_style": "description",
    "key_considerations": ["list of important factors"],
    "potential_concerns": ["list of concerns"],
    "strengths": ["list of financial strengths"]
}
"""
        
        # Serialize data to handle numpy types
        serialized_profile = self._serialize_data(user_profile)
        
        messages = [{
            'role': 'user',
            'content': f"Analyze this client profile: {json.dumps(serialized_profile, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"analysis": response}
    
    async def _reason_market_conditions(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Reason through current market conditions"""
        system_prompt = """
You are analyzing current market conditions. Consider:
- Market trends and momentum
- Economic indicators
- Sector performance
- Risk factors
- Opportunities

Provide reasoning in JSON format:
{
    "market_sentiment": "bullish/bearish/neutral",
    "key_drivers": ["main market drivers"],
    "risk_factors": ["current risks"],
    "opportunities": ["market opportunities"],
    "outlook": "short-term market outlook"
}
"""
        
        # Serialize data to handle numpy types
        serialized_market_data = self._serialize_data(market_data)
        
        messages = [{
            'role': 'user',
            'content': f"Analyze these market conditions: {json.dumps(serialized_market_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"reasoning": response}
    
    async def _analyze_conversation_context(self, conversation_history: List) -> Dict[str, Any]:
        """Analyze conversation context for patterns and insights"""
        if not conversation_history:
            return {"context": "No previous conversation"}
        
        # Extract recent conversation
        recent_messages = conversation_history[-10:]  # Last 10 messages
        conversation_text = "\n".join([
            f"{msg.role}: {msg.content}" for msg in recent_messages
        ])
        
        system_prompt = """
Analyze this conversation history to understand:
- Client's main concerns
- Investment interests
- Questions asked
- Advice given
- Follow-up needed

Provide analysis in JSON format:
{
    "main_topics": ["key discussion topics"],
    "client_concerns": ["client worries or questions"],
    "advice_given": ["previous recommendations"],
    "follow_up_needed": ["items requiring follow-up"],
    "conversation_tone": "description of interaction style"
}
"""
        
        messages = [{
            'role': 'user',
            'content': f"Analyze this conversation: {conversation_text}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"context_analysis": response}
    
    async def _synthesize_reasoning(
        self, 
        user_analysis: Dict[str, Any], 
        market_reasoning: Dict[str, Any], 
        conversation_context: Dict[str, Any], 
        current_query: str
    ) -> Dict[str, Any]:
        """Synthesize all reasoning into actionable insights"""
        system_prompt = """
Synthesize all available information to provide comprehensive reasoning for financial advice.
Consider the client's profile, market conditions, conversation history, and current question.

Provide synthesis in JSON format:
{
    "key_insights": ["main insights from analysis"],
    "recommendation_rationale": "reasoning behind recommendations",
    "risk_considerations": ["important risks to consider"],
    "action_priorities": ["prioritized actions"],
    "confidence_level": 0.85
}
"""
        
        synthesis_data = {
            "user_analysis": user_analysis,
            "market_reasoning": market_reasoning,
            "conversation_context": conversation_context,
            "current_query": current_query
        }
        
        # Serialize data to handle numpy types
        serialized_synthesis_data = self._serialize_data(synthesis_data)
        
        messages = [{
            'role': 'user',
            'content': f"Synthesize this information: {json.dumps(serialized_synthesis_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"synthesis": response}