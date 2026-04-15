"""
Advanced Plugin & Extension System
Based on Agent Zero's extensibility patterns

Features:
- Extension hooks for customization
- Plugin discovery and loading
- Hook-based architecture
- Pre/post execution customization
- Tool/Memory/Agent extensions
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Callable, Awaitable
from dataclasses import dataclass
from pathlib import Path
from enum import Enum
import importlib.util
import inspect

logger = logging.getLogger(__name__)


class ExtensionHook(Enum):
    """Pre-defined extension hooks"""
    # Agent lifecycle
    AGENT_INIT = "agent_init"
    AGENT_READY = "agent_ready"
    AGENT_SHUTDOWN = "agent_shutdown"
    
    # Request handling
    REQUEST_START = "request_start"
    REQUEST_END = "request_end"
    
    # Tool execution
    TOOL_BEFORE = "tool_before"
    TOOL_AFTER = "tool_after"
    TOOL_ERROR = "tool_error"
    
    # Memory operations
    MEMORY_STORE = "memory_store"
    MEMORY_QUERY = "memory_query"
    MEMORY_COMPRESS = "memory_compress"
    
    # LLM calls
    LLM_BEFORE = "llm_before"
    LLM_AFTER = "llm_after"
    LLM_STREAM = "llm_stream"
    
    # Custom
    CUSTOM = "custom"


@dataclass
class HookContext:
    """Context passed to hooks"""
    hook: ExtensionHook
    agent_id: str
    user_id: int
    data: Dict[str, Any]
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            import time
            self.timestamp = time.time()


class Extension:
    """Base class for extensions"""
    
    def __init__(self, name: str):
        self.name = name
        self.enabled = True
        self.hooks: Dict[ExtensionHook, List[Callable]] = {}
        
        logger.info(f"✅ Extension initialized: {name}")
    
    def register_hook(self, hook: ExtensionHook, handler: Callable):
        """Register a hook handler"""
        if hook not in self.hooks:
            self.hooks[hook] = []
        self.hooks[hook].append(handler)
        logger.debug(f"📌 Registered hook {hook.value} for extension {self.name}")
    
    async def execute_hook(self, context: HookContext) -> Optional[Any]:
        """Execute hooks for a given event"""
        if not self.enabled or context.hook not in self.hooks:
            return None
        
        results = []
        for handler in self.hooks[context.hook]:
            try:
                if asyncio.iscoroutinefunction(handler):
                    result = await handler(context)
                else:
                    result = handler(context)
                
                if result is not None:
                    results.append(result)
            except Exception as e:
                logger.error(f"Error in hook handler {self.name}: {e}")
        
        return results if results else None


class ExtensionManager:
    """Manage extensions and hooks"""
    
    def __init__(self):
        self.extensions: Dict[str, Extension] = {}
        self.hook_handlers: Dict[ExtensionHook, List[Extension]] = {}
        self.hook_history: List[HookContext] = []
        self.discovery_paths: List[Path] = []
        
        logger.info("✅ Extension Manager initialized")
    
    def register_extension(self, extension: Extension):
        """Register extension"""
        self.extensions[extension.name] = extension
        
        # Index hooks
        for hook in extension.hooks.keys():
            if hook not in self.hook_handlers:
                self.hook_handlers[hook] = []
            self.hook_handlers[hook].append(extension)
        
        logger.info(f"✅ Registered extension: {extension.name}")
    
    def unregister_extension(self, name: str):
        """Unregister extension"""
        if name in self.extensions:
            del self.extensions[name]
            logger.info(f"🗑️ Unregistered extension: {name}")
    
    async def trigger_hook(self, hook: ExtensionHook, agent_id: str, user_id: int, 
                           data: Dict[str, Any]) -> Dict[str, Any]:
        """Trigger a hook and collect results"""
        context = HookContext(
            hook=hook,
            agent_id=agent_id,
            user_id=user_id,
            data=data.copy()
        )
        
        results = {}
        
        # Execute all registered extensions for this hook
        for extension in self.hook_handlers.get(hook, []):
            try:
                hook_result = await extension.execute_hook(context)
                if hook_result:
                    results[extension.name] = hook_result
            except Exception as e:
                logger.error(f"Error executing hook {hook.value} in {extension.name}: {e}")
        
        # Store in history
        self.hook_history.append(context)
        
        return results
    
    def discover_extensions(self, path: str) -> List[Extension]:
        """Discover extension plugins"""
        plugin_path = Path(path)
        if not plugin_path.exists():
            logger.warning(f"Plugin path doesn't exist: {path}")
            return []
        
        discovered = []
        
        # Find all .py files in plugins directory
        for plugin_file in plugin_path.glob("*.py"):
            if plugin_file.name.startswith("_"):
                continue
            
            try:
                # Load module
                spec = importlib.util.spec_from_file_location(plugin_file.stem, plugin_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Find Extension subclasses
                for name, obj in inspect.getmembers(module):
                    if inspect.isclass(obj) and issubclass(obj, Extension) and obj is not Extension:
                        ext = obj()
                        discovered.append(ext)
                        self.register_extension(ext)
                        logger.info(f"✅ Discovered plugin: {ext.name}")
            
            except Exception as e:
                logger.error(f"Error loading plugin {plugin_file}: {e}")
        
        return discovered
    
    def add_discovery_path(self, path: str):
        """Add path for plugin discovery"""
        self.discovery_paths.append(Path(path))
        logger.info(f"📂 Added plugin discovery path: {path}")
    
    def get_hook_history(self, limit: int = 100) -> List[HookContext]:
        """Get hook execution history"""
        return self.hook_history[-limit:]
    
    def get_stats(self) -> Dict:
        """Get manager statistics"""
        return {
            "extensions_count": len(self.extensions),
            "hooks_registered": len(self.hook_handlers),
            "hook_executions": len(self.hook_history),
            "discovery_paths": len(self.discovery_paths),
            "enabled_extensions": sum(1 for e in self.extensions.values() if e.enabled),
        }


class ToolExtension(Extension):
    """Extension for tool customization"""
    
    def register_tool_handler(self, before: Optional[Callable] = None, 
                             after: Optional[Callable] = None,
                             error: Optional[Callable] = None):
        """Register tool handlers"""
        if before:
            self.register_hook(ExtensionHook.TOOL_BEFORE, before)
        if after:
            self.register_hook(ExtensionHook.TOOL_AFTER, after)
        if error:
            self.register_hook(ExtensionHook.TOOL_ERROR, error)


class MemoryExtension(Extension):
    """Extension for memory customization"""
    
    def register_memory_handler(self, store: Optional[Callable] = None,
                               query: Optional[Callable] = None,
                               compress: Optional[Callable] = None):
        """Register memory handlers"""
        if store:
            self.register_hook(ExtensionHook.MEMORY_STORE, store)
        if query:
            self.register_hook(ExtensionHook.MEMORY_QUERY, query)
        if compress:
            self.register_hook(ExtensionHook.MEMORY_COMPRESS, compress)


class AgentExtension(Extension):
    """Extension for agent customization"""
    
    def register_agent_handler(self, init: Optional[Callable] = None,
                              ready: Optional[Callable] = None,
                              shutdown: Optional[Callable] = None):
        """Register agent handlers"""
        if init:
            self.register_hook(ExtensionHook.AGENT_INIT, init)
        if ready:
            self.register_hook(ExtensionHook.AGENT_READY, ready)
        if shutdown:
            self.register_hook(ExtensionHook.AGENT_SHUTDOWN, shutdown)


# Built-in extensions

class LoggingExtension(Extension):
    """Built-in logging extension"""
    
    def __init__(self):
        super().__init__("logging")
        
        # Log all hooks
        for hook in ExtensionHook:
            self.register_hook(hook, self._log_hook)
    
    async def _log_hook(self, context: HookContext):
        """Log hook execution"""
        logger.debug(f"🎣 Hook {context.hook.value} triggered for agent {context.agent_id} (user {context.user_id})")


class MetricsExtension(Extension):
    """Built-in metrics collection extension"""
    
    def __init__(self):
        super().__init__("metrics")
        self.metrics: Dict[str, int] = {}
        
        # Track all hooks
        for hook in ExtensionHook:
            self.register_hook(hook, self._record_metric)
    
    async def _record_metric(self, context: HookContext):
        """Record metric"""
        key = f"hook_{context.hook.value}"
        self.metrics[key] = self.metrics.get(key, 0) + 1
    
    def get_metrics(self) -> Dict:
        """Get collected metrics"""
        return self.metrics.copy()


# Global manager
_extension_manager: Optional[ExtensionManager] = None


def get_extension_manager() -> ExtensionManager:
    """Get or create extension manager"""
    global _extension_manager
    if _extension_manager is None:
        _extension_manager = ExtensionManager()
        
        # Register built-in extensions
        _extension_manager.register_extension(LoggingExtension())
        _extension_manager.register_extension(MetricsExtension())
    
    return _extension_manager


async def trigger_hook(hook: ExtensionHook, agent_id: str, user_id: int, 
                      data: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function to trigger a hook"""
    manager = get_extension_manager()
    return await manager.trigger_hook(hook, agent_id, user_id, data)
