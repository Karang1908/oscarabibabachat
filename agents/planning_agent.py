from agents.base_agent import BaseAgent, AgentContext
from models.qwen_client import QwenClient
from typing import Dict, List, Any
import json
from datetime import datetime, timedelta

class PlanningAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Financial Planner",
            description="Creates personalized financial plans and strategies"
        )
        self.qwen_client = QwenClient()
        
    async def process(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Create financial plans based on analysis and reasoning"""
        self.update_context(context)
        
        # Create short-term plan (1-6 months)
        short_term_plan = await self._create_short_term_plan(context, user_input)
        
        # Create medium-term plan (6 months - 2 years)
        medium_term_plan = await self._create_medium_term_plan(context, user_input)
        
        # Create long-term plan (2+ years)
        long_term_plan = await self._create_long_term_plan(context, user_input)
        
        # Create action plan
        action_plan = await self._create_action_plan(context, user_input)
        
        return {
            "agent": self.name,
            "short_term_plan": short_term_plan,
            "medium_term_plan": medium_term_plan,
            "long_term_plan": long_term_plan,
            "action_plan": action_plan,
            "plan_created": datetime.now().isoformat()
        }
    
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data for planning opportunities"""
        return await self._create_comprehensive_plan(data)
    
    async def _create_short_term_plan(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        system_prompt = """
You are a financial planning expert. Create a detailed short-term financial plan (1-6 months).

Provide your plan in JSON format:
{
    "timeframe": "1-6 months",
    "goals": ["List of specific short-term goals"],
    "actions": ["List of immediate actions to take"],
    "budget_allocation": {"category": "percentage or amount"},
    "milestones": ["List of checkpoints"],
    "risk_factors": ["List of potential risks"]
}
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "market_data": context.market_data,
            "analysis_results": context.analysis_results,
            "user_query": user_input
        }
        
        # Serialize data to handle numpy types
        serialized_data = self._serialize_data(context_data)
        
        messages = [{
            'role': 'user',
            'content': f"Create a short-term plan based on: {json.dumps(serialized_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"plan": response}
    
    async def _create_medium_term_plan(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Create 6 months - 2 years financial plan"""
        system_prompt = """
Create a medium-term financial plan (6 months - 2 years).
Focus on investment growth, major purchases, career development, and building wealth.

Provide plan in JSON format:
{
    "timeframe": "6 months - 2 years",
    "investment_strategy": "recommended investment approach",
    "savings_goals": [
        {
            "goal": "specific savings target",
            "amount": "target amount",
            "timeline": "when to achieve",
            "strategy": "how to achieve it"
        }
    ],
    "portfolio_allocation": {
        "stocks": "percentage",
        "bonds": "percentage",
        "cash": "percentage",
        "alternatives": "percentage"
    },
    "milestones": ["key milestones to track"]
}
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "market_data": context.market_data,
            "analysis_results": context.analysis_results,
            "user_query": user_input
        }
        
        # Serialize data to handle numpy types
        serialized_data = self._serialize_data(context_data)
        
        messages = [{
            'role': 'user',
            'content': f"Create a medium-term plan based on: {json.dumps(serialized_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"plan": response}
    
    async def _create_long_term_plan(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Create 2+ years financial plan"""
        system_prompt = """
Create a long-term financial plan (2+ years).
Focus on retirement planning, major life goals, wealth building, and legacy planning.

Provide plan in JSON format:
{
    "timeframe": "2+ years",
    "retirement_strategy": "retirement planning approach",
    "wealth_building": ["wealth building strategies"],
    "major_goals": [
        {
            "goal": "major life goal",
            "target_date": "when to achieve",
            "estimated_cost": "estimated cost",
            "savings_strategy": "how to save for it"
        }
    ],
    "tax_optimization": ["tax planning strategies"],
    "estate_planning": ["estate planning considerations"]
}
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "market_data": context.market_data,
            "analysis_results": context.analysis_results,
            "user_query": user_input
        }
        
        # Serialize data to handle numpy types
        serialized_data = self._serialize_data(context_data)
        
        messages = [{
            'role': 'user',
            'content': f"Create a long-term plan based on: {json.dumps(serialized_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.4
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"plan": response}
    
    async def _create_action_plan(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Create immediate action plan"""
        system_prompt = """
Create an immediate action plan with specific, actionable steps the client can take right now.

Provide plan in JSON format:
{
    "immediate_actions": [
        {
            "action": "specific action to take",
            "deadline": "when to complete by",
            "difficulty": "easy/medium/hard",
            "impact": "high/medium/low",
            "resources_needed": ["what's needed to complete"]
        }
    ],
    "next_steps": ["follow-up actions for next week"],
    "monitoring": ["what to track and monitor"],
    "review_schedule": "when to review progress"
}
"""
        
        context_data = {
            "user_profile": context.user_profile,
            "analysis_results": context.analysis_results,
            "user_query": user_input
        }
        
        # Serialize data to handle numpy types
        serialized_data = self._serialize_data(context_data)
        
        messages = [{
            'role': 'user',
            'content': f"Create an action plan based on: {json.dumps(serialized_data, indent=2)}"
        }]
        
        response = await self.qwen_client.generate_response(
            messages=messages,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"action_plan": response}
    
    async def _create_comprehensive_plan(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a comprehensive financial plan"""
        # This would combine all planning elements
        return {
            "comprehensive_plan": "Generated based on all available data",
            "data_analyzed": data
        }