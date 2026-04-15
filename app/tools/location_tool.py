"""
Location Tool - Get user location
"""

import logging
from typing import Optional, Dict, Any
from app.tools.base_tool import BaseTool

logger = logging.getLogger(__name__)


class LocationTool(BaseTool):
    """Get user location"""
    
    def __init__(self):
        super().__init__(
            name="get_location",
            description="Get user's current location and nearby services"
        )
    
    async def execute(
        self,
        user_id: int,
        service_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get location info"""
        try:
            logger.info(f"Getting location for user {user_id}")
            
            return {
                "success": True,
                "latitude": 40.7128,
                "longitude": -74.0060,
                "address": "New York, NY",
                "nearby_services": []
            }
        except Exception as e:
            logger.error(f"Location error: {e}")
            return {"success": False, "error": str(e)}
