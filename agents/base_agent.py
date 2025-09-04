from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json
import numpy as np

@dataclass
class AgentMessage:
    role: str
    content: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class AgentContext:
    user_profile: Dict[str, Any]
    conversation_history: List[AgentMessage]
    market_data: Dict[str, Any]
    analysis_results: Dict[str, Any]
    
class BaseAgent(ABC):
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.context = None
    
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
        
    @abstractmethod
    async def process(self, context: AgentContext, user_input: str) -> Dict[str, Any]:
        """Process user input and return agent response"""
        pass
        
    @abstractmethod
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze provided data"""
        pass
        
    def update_context(self, context: AgentContext):
        """Update agent context"""
        self.context = context
        
    def add_message_to_history(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Add message to conversation history"""
        if self.context:
            message = AgentMessage(
                role=role,
                content=content,
                timestamp=datetime.now(),
                metadata=metadata
            )
            self.context.conversation_history.append(message)