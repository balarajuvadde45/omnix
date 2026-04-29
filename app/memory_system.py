"""Compatibility async memory interface used by orchestration modules."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.memory_advanced import AdvancedMemorySystem, get_memory_system as get_advanced_memory_system


class AsyncMemorySystem:
    """Async adapter over the existing AdvancedMemorySystem implementation."""

    def __init__(self, backend: AdvancedMemorySystem) -> None:
        self.backend = backend

    async def store(self, user_id: int, key: str, value: Any) -> bool:
        return self.backend.store_long_term_memory(
            user_id=user_id,
            memory_type="general",
            key=key,
            value=value,
            metadata={},
        )

    async def query(
        self,
        user_id: int,
        query: str,
        context_type: str = "general",
        limit: int = 10,
    ) -> Dict[str, Any]:
        # Prefer exact key lookup first.
        exact = self.backend.retrieve_long_term_memory(user_id, context_type, query)
        if exact not in (None, [], {}):
            return {
                "query": query,
                "context_type": context_type,
                "matches": [{"key": query, "value": exact}],
            }

        # Fallback: substring match against known keys.
        memories = self.backend.list_user_memories(user_id, context_type)
        lowered = query.lower()
        matches: List[Dict[str, Any]] = []
        for item in memories:
            key = str(item.get("key", ""))
            if lowered in key.lower():
                value = self.backend.retrieve_long_term_memory(user_id, context_type, key)
                matches.append({"key": key, "value": value})
                if len(matches) >= limit:
                    break

        return {"query": query, "context_type": context_type, "matches": matches}

    async def get_history(self, user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        # The advanced backend does not expose a unified conversation history API yet.
        # Return an empty history instead of failing callers.
        _ = (user_id, limit)
        return []

    def get_stats(self, user_id: int) -> Dict[str, Any]:
        return self.backend.get_user_memory_stats(user_id)


_memory_adapter: Optional[AsyncMemorySystem] = None


def get_memory_system() -> AsyncMemorySystem:
    """Get or create shared async memory adapter."""
    global _memory_adapter
    if _memory_adapter is None:
        _memory_adapter = AsyncMemorySystem(get_advanced_memory_system())
    return _memory_adapter
