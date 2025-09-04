from agents.base_agent import AgentContext, AgentMessage
from agents.analysis_agent import AnalysisAgent
from agents.reasoning_agent import ReasoningAgent
from agents.planning_agent import PlanningAgent
from agents.suggestion_agent import SuggestionAgent
from services.financial_data import FinancialDataService
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import json

class FinancialAdvisorOrchestrator:
    def __init__(self):
        # Initialize all agents
        self.analysis_agent = AnalysisAgent()
        self.reasoning_agent = ReasoningAgent()
        self.planning_agent = PlanningAgent()
        self.suggestion_agent = SuggestionAgent()
        
        # Initialize services
        self.data_service = FinancialDataService()
        
        # Initialize context
        self.context = None
        
    async def initialize_session(self, user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Initialize a new user session"""
        # Create initial context
        self.context = AgentContext(
            user_profile=user_profile,
            conversation_history=[],
            market_data=await self.data_service.get_market_overview(),
            analysis_results={}
        )
        
        # Add welcome message
        welcome_message = AgentMessage(
            role="assistant",
            content="Hello! I'm your personal financial advisor. I'm here to help you with investment decisions, financial planning, and achieving your financial goals. What would you like to discuss today?",
            timestamp=datetime.now()
        )
        self.context.conversation_history.append(welcome_message)
        
        return {
            "session_initialized": True,
            "welcome_message": welcome_message.content,
            "market_status": self.context.market_data.get('market_status', 'unknown')
        }
    
    async def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """Process user input through the agentic workflow"""
        if not self.context:
            raise ValueError("Session not initialized. Call initialize_session first.")
        
        # Add user message to history
        user_message = AgentMessage(
            role="user",
            content=user_input,
            timestamp=datetime.now()
        )
        self.context.conversation_history.append(user_message)
        
        # Update market data if needed
        await self._update_market_data_if_needed()
        
        # Run agents in sequence
        results = {}
        
        try:
            # 1. Analysis Phase
            print("🔍 Running analysis...")
            analysis_result = await self.analysis_agent.process(self.context, user_input)
            results['analysis'] = analysis_result
            self.context.analysis_results.update(analysis_result)
            
            # 2. Reasoning Phase
            print("🧠 Processing reasoning...")
            reasoning_result = await self.reasoning_agent.process(self.context, user_input)
            results['reasoning'] = reasoning_result
            
            # 3. Planning Phase
            print("📋 Creating plans...")
            planning_result = await self.planning_agent.process(self.context, user_input)
            results['planning'] = planning_result
            
            # 4. Suggestion Phase
            print("💡 Generating suggestions...")
            suggestion_result = await self.suggestion_agent.process(self.context, user_input)
            results['suggestions'] = suggestion_result
            
            # Get final advisor response
            final_response = suggestion_result.get('advisor_response', 'I apologize, but I encountered an issue generating a response.')
            
            # Add assistant response to history
            assistant_message = AgentMessage(
                role="assistant",
                content=final_response,
                timestamp=datetime.now(),
                metadata={
                    "analysis_confidence": analysis_result.get('analysis', {}).get('confidence_score', 0.5),
                    "suggestions_count": len(suggestion_result.get('suggestions', {}).get('investment', []))
                }
            )
            self.context.conversation_history.append(assistant_message)
            
            # Trim conversation history if too long
            self._trim_conversation_history()
            
            return {
                "response": final_response,
                "agent_results": results,
                "conversation_id": len(self.context.conversation_history),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            error_response = f"I apologize, but I encountered an error while processing your request: {str(e)}. Please try rephrasing your question or ask something else."
            
            error_message = AgentMessage(
                role="assistant",
                content=error_response,
                timestamp=datetime.now(),
                metadata={"error": str(e)}
            )
            self.context.conversation_history.append(error_message)
            
            return {
                "response": error_response,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get formatted conversation history"""
        if not self.context:
            return []
        
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "metadata": msg.metadata
            }
            for msg in self.context.conversation_history
        ]
    
    async def get_user_profile(self) -> Dict[str, Any]:
        """Get current user profile"""
        return self.context.user_profile if self.context else {}
    
    async def update_user_profile(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update user profile"""
        if self.context:
            self.context.user_profile.update(updates)
            return self.context.user_profile
        return {}
    
    async def get_market_summary(self) -> Dict[str, Any]:
        """Get current market summary"""
        return self.context.market_data if self.context else {}
    
    async def _update_market_data_if_needed(self):
        """Update market data if it's stale"""
        if not self.context.market_data.get('timestamp'):
            self.context.market_data = await self.data_service.get_market_overview()
            return
        
        last_update = datetime.fromisoformat(self.context.market_data['timestamp'])
        if (datetime.now() - last_update).seconds > 300:  # 5 minutes
            print("📊 Updating market data...")
            self.context.market_data = await self.data_service.get_market_overview()
    
    def _trim_conversation_history(self):
        """Trim conversation history to prevent memory issues"""
        max_messages = 50  # Keep last 50 messages
        if len(self.context.conversation_history) > max_messages:
            # Keep first message (welcome) and last max_messages-1
            first_message = self.context.conversation_history[0]
            recent_messages = self.context.conversation_history[-(max_messages-1):]
            self.context.conversation_history = [first_message] + recent_messages