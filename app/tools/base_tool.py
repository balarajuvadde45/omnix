"""
Base tool class
"""

import logging
from typing import Any, Dict

logger = logging.getLogger(__name__)


class BaseTool:
    """Base class for all tools"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError
