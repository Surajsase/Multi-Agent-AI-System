from abc import ABC, abstractmethod
from typing import Any, Dict

class AgentInterface(ABC):
    """
    Standard interface for all generic agents in the platform.
    """
    
    @abstractmethod
    async def plan(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Plan how to execute the task based on the input."""
        pass

    @abstractmethod
    async def execute(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the plan."""
        pass

    @abstractmethod
    async def validate(self, result: Dict[str, Any]) -> bool:
        """Validate the result of the execution."""
        pass

    @abstractmethod
    async def report(self, result: Dict[str, Any]) -> str:
        """Format the final result into a report."""
        pass

from app.memory.core import MemoryManager
from app.enterprise.metrics import ACTIVE_AGENTS

class BaseAgent(AgentInterface):
    """
    Base Agent class providing common logging and state tracking utilities.
    """
    def __init__(self, name: str):
        self.name = name
        self.memory = MemoryManager()

    async def run(self, task_input: Dict[str, Any]) -> Dict[str, Any]:
        """Convenience method to run the entire lifecycle."""
        ACTIVE_AGENTS.labels(agent_name=self.name).inc()
        plan_res = await self.plan(task_input)
        exec_res = await self.execute(plan_res)
        is_valid = await self.validate(exec_res)
        
        if not is_valid:
            exec_res["_validation_failed"] = True
            
        report_str = await self.report(exec_res)
        return {
            "final_report": report_str,
            "raw_result": exec_res,
            "valid": is_valid
        }
