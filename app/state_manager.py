"""Lightweight in-process user state manager."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from threading import RLock
from typing import Any, Dict, Optional


@dataclass
class UserState:
    """Per-user conversational and orchestration state."""

    user_id: int
    preferences: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    last_action: Optional[str] = None
    last_execution: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "preferences": self.preferences,
            "context": self.context,
            "last_action": self.last_action,
            "last_execution": self.last_execution.isoformat() if self.last_execution else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class StateManager:
    """Thread-safe in-memory state store."""

    def __init__(self) -> None:
        self._states: Dict[int, UserState] = {}
        self._lock = RLock()

    def get_user_state(self, user_id: int) -> UserState:
        with self._lock:
            state = self._states.get(user_id)
            if state is None:
                state = UserState(user_id=user_id)
                self._states[user_id] = state
            return state

    def update_user_state(self, user_id: int, state: UserState) -> UserState:
        with self._lock:
            state.updated_at = datetime.utcnow()
            self._states[user_id] = state
            return state


_state_manager: Optional[StateManager] = None


def get_state_manager() -> StateManager:
    """Get or create a shared state manager instance."""
    global _state_manager
    if _state_manager is None:
        _state_manager = StateManager()
    return _state_manager
