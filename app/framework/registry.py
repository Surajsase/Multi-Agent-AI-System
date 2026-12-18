from typing import Dict, Type, Optional
from app.framework.core import BaseAgent
import importlib
import inspect
import os
import glob

class AgentRegistry:
    """
    Singleton registry for discovering and loading specialized agents dynamically.
    """
    _instance = None
    _agents: Dict[str, Type[BaseAgent]] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AgentRegistry, cls).__new__(cls)
        return cls._instance

    @classmethod
    def register(cls, name: str, agent_class: Type[BaseAgent]):
        """Register an agent class by name."""
        cls._agents[name] = agent_class

    @classmethod
    def discover(cls):
        """
        Dynamically load and register all agent classes inside the specialists module.
        """
        current_dir = os.path.dirname(os.path.abspath(__file__))
        specialists_dir = os.path.join(current_dir, "specialists")
        
        # Look for all .py files in specialists directory
        for file in glob.glob(os.path.join(specialists_dir, "*.py")):
            module_name = os.path.basename(file)[:-3]
            if module_name == "__init__":
                continue
            
            # Import the module
            module = importlib.import_module(f"app.framework.specialists.{module_name}")
            
            # Find classes inheriting from BaseAgent
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, BaseAgent) and obj is not BaseAgent:
                    # Register by class name or a custom attribute if needed
                    cls.register(name, obj)

    @classmethod
    def load_dynamically(cls, name: str, *args, **kwargs) -> Optional[BaseAgent]:
        """Instantiate a registered agent by name."""
        agent_class = cls._agents.get(name)
        if not agent_class:
            return None
        return agent_class(*args, **kwargs)

    @classmethod
    def get_registered_agents(cls) -> Dict[str, Type[BaseAgent]]:
        return cls._agents

# Auto-discover upon module import
AgentRegistry.discover()
