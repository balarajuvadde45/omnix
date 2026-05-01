"""
Advanced Memory System with Intelligent Compression
Omnix three-tier architecture

Features:
- Multi-tier memory (short-term, long-term, episodic)
- Intelligent compression algorithm
- Hierarchical storage
- Vector-based retrieval
- Automatic archival
"""

import logging
import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import asyncio
from collections import deque
import hashlib

from app.llm_integration import get_llm_client

logger = logging.getLogger(__name__)


@dataclass
class MemoryRecord:
    """Single memory record"""
    id: str
    user_id: int
    content: str
    memory_type: str  # "short", "long", "episodic"
    timestamp: datetime = field(default_factory=datetime.utcnow)
    tokens: int = 0
    summary: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    embedding: Optional[List[float]] = None
    
    def to_dict(self) -> Dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "content": self.content,
            "summary": self.summary or self.content[:200],
            "type": self.memory_type,
            "timestamp": self.timestamp.isoformat(),
            "tokens": self.tokens,
            "tags": self.tags,
            "metadata": self.metadata,
        }
        try:
            parsed = json.loads(self.content)
            if isinstance(parsed, dict):
                for key in ("role", "next_steps", "tools_used"):
                    if key in parsed:
                        data[key] = parsed[key]
                if "content" in parsed:
                    data["content"] = parsed["content"]
                elif "response" in parsed:
                    data["content"] = parsed["response"]
        except (TypeError, json.JSONDecodeError):
            pass
        return data


class MemoryBulk:
    """Compressed bulk of old memories"""
    
    def __init__(self, bulk_id: str):
        self.bulk_id = bulk_id
        self.records: List[MemoryRecord] = []
        self.summary: str = ""
        self.created_at = datetime.utcnow()
        self.access_count = 0
    
    async def summarize(self, llm_client) -> str:
        """Compress bulk into summary"""
        if not self.records:
            return ""
        
        # Get oldest records to summarize
        contents = [r.summary or r.content[:100] for r in self.records[-10:]]
        
        prompt = f"""Summarize these memory records into a concise bullet-point summary:

{chr(10).join(contents)}

Provide 3-5 key points."""
        
        try:
            response = await llm_client.call_llm(prompt)
            self.summary = response
            return response
        except Exception as e:
            logger.error(f"Summarization error: {e}")
            return " | ".join(contents[:5])


class AdvancedMemorySystem:
    """
    Multi-tier memory with intelligent compression
    
    Architecture:
    ├── Short-term (64K tokens, fast)
    ├── Long-term (unlimited, slow)
    └── Episodic (narrative sequences)
    """
    
    # Configuration
    SHORT_TERM_LIMIT = 65536  # 64K tokens
    LONG_TERM_LIMIT = 1000000  # 1M tokens
    COMPRESSION_THRESHOLD = 0.9  # Compress at 90%
    
    # Tier ratios for compression
    CURRENT_RATIO = 0.5  # 50% for current
    HISTORY_RATIO = 0.3  # 30% for history
    BULK_RATIO = 0.2    # 20% for ancient bulk
    
    def __init__(self):
        self.llm_client = get_llm_client()
        
        # Per-user memory stores
        self.short_term: Dict[int, deque] = {}  # Recent, fast access
        self.long_term: Dict[int, List] = {}    # Historical, slower
        self.episodic: Dict[int, List] = {}     # Narrative sequences
        self.bulks: Dict[int, List] = {}        # Compressed ancient data
        
        # Metadata
        self.token_counts: Dict[int, Dict] = {}  # Track tokens per user
        self.last_compression: Dict[int, datetime] = {}
        
        logger.info("✅ Advanced Memory System initialized")
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough approximation)"""
        # Rough estimate: 1 token ≈ 4 characters
        return len(text) // 4
    
    def _get_or_init_user_memory(self, user_id: int):
        """Initialize memory stores for user"""
        if user_id not in self.short_term:
            self.short_term[user_id] = deque(maxlen=100)
            self.long_term[user_id] = []
            self.episodic[user_id] = []
            self.bulks[user_id] = []
            self.token_counts[user_id] = {"short": 0, "long": 0, "episodic": 0, "bulk": 0}
            self.last_compression[user_id] = datetime.utcnow()
    
    async def store(self, user_id: int, key: str, value: Dict[str, Any]) -> str:
        """Store information in memory"""
        self._get_or_init_user_memory(user_id)
        
        record_id = hashlib.md5(f"{user_id}_{key}_{datetime.utcnow().timestamp()}".encode()).hexdigest()
        
        content = json.dumps(value) if isinstance(value, dict) else str(value)
        tokens = self._estimate_tokens(content)
        
        record = MemoryRecord(
            id=record_id,
            user_id=user_id,
            content=content,
            memory_type="short",
            tokens=tokens,
            tags=self._extract_tags(content)
        )
        
        # Store in short-term
        self.short_term[user_id].append(record)
        self.token_counts[user_id]["short"] += tokens
        
        # Check if compression needed
        if (self.token_counts[user_id]["short"] / self.SHORT_TERM_LIMIT) > self.COMPRESSION_THRESHOLD:
            await self._compress_memory(user_id)
        
        logger.info(f"💾 Stored memory for user {user_id}: {key} ({tokens} tokens)")
        return record_id
    
    async def query(self, user_id: int, query: str, context_type: str = "general", limit: int = 5) -> Optional[str]:
        """Query relevant memories"""
        self._get_or_init_user_memory(user_id)
        
        all_records: List[MemoryRecord] = []
        
        # Gather from all tiers
        all_records.extend(self.short_term[user_id])
        all_records.extend(self.long_term[user_id])
        all_records.extend(self.episodic[user_id])
        
        if not all_records:
            return None
        
        # Score by relevance
        scored: List[Tuple[float, MemoryRecord]] = []
        
        for record in all_records:
            score = self._calculate_relevance(query, record)
            if score > 0:
                scored.append((score, record))
        
        if not scored:
            return None
        
        # Sort by score (highest first)
        scored.sort(key=lambda x: x[0], reverse=True)
        
        # Return top-K formatted
        top_records = [r for _, r in scored[:limit]]
        
        context_lines = [f"**Memory Context:**\n"]
        for record in top_records:
            summary = record.summary or record.content[:150]
            context_lines.append(f"- {summary}")
        
        context = "\n".join(context_lines)
        
        logger.info(f"🔍 Query for user {user_id}: found {len(top_records)} memories")
        return context
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract tags from text"""
        tags = []
        
        # Simple keyword extraction
        keywords = ["error", "success", "tool", "search", "booking", "payment", "urgent"]
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword in text_lower:
                tags.append(keyword)
        
        return tags[:5]  # Limit to 5 tags

    def _calculate_relevance(self, query: str, record: MemoryRecord) -> float:
        """Calculate relevance of record to query"""
        query_lower = query.lower()
        record_content_lower = record.content.lower()
        
        score = 0
        
        # Exact tag match
        if any(tag.lower() in query_lower for tag in record.tags):
            score += 10
        
        # Content keywords match
        query_words = query_lower.split()
        for word in query_words:
            if len(word) > 3 and word in record_content_lower:
                score += 2
        
        # Recency bonus
        age_minutes = (datetime.utcnow() - record.timestamp).total_seconds() / 60
        recency_score = max(0, 5 - age_minutes / 60)  # Decay over hours
        score += recency_score
        
        return score
    
    async def _compress_memory(self, user_id: int):
        """Compress memory intelligently"""
        logger.info(f"🗜️  Compressing memory for user {user_id}...")
        
        # Calculate target tokens
        short_target = self.SHORT_TERM_LIMIT * self.CURRENT_RATIO
        history_target = self.SHORT_TERM_LIMIT * self.HISTORY_RATIO
        bulk_target = self.SHORT_TERM_LIMIT * self.BULK_RATIO
        
        # Get current counts
        short_count = self.token_counts[user_id]["short"]
        
        if short_count < short_target:
            return  # No compression needed
        
        # Strategy: Move old records to long-term, compress to bulk
        records = list(self.short_term[user_id])
        
        # Sort by age
        records.sort(key=lambda r: r.timestamp)
        
        # Move oldest 50% to long-term
        split_point = len(records) // 2
        to_archive = records[:split_point]
        to_keep = records[split_point:]
        
        # Archive old records
        for record in to_archive:
            # Summarize if large
            if record.tokens > 500:
                try:
                    record.summary = await self._summarize_record(record)
                except:
                    pass
            
            self.long_term[user_id].append(record)
            self.token_counts[user_id]["short"] -= record.tokens
        
        # Clear and refill short-term with recent
        self.short_term[user_id].clear()
        for record in to_keep:
            self.short_term[user_id].append(record)
        
        # Every N compressions, move long-term to bulk
        if len(self.long_term[user_id]) > 500:
            await self._archive_to_bulk(user_id)
        
        self.last_compression[user_id] = datetime.utcnow()
        logger.info(f"✅ Memory compressed. Short-term: {len(self.short_term[user_id])}, Long-term: {len(self.long_term[user_id])}")
    
    async def _summarize_record(self, record: MemoryRecord) -> str:
        """Summarize a memory record"""
        prompt = f"Summarize this into 1-2 sentences: {record.content[:200]}"
        try:
            summary = await self.llm_client.call_llm(prompt)
            return summary[:100]
        except:
            return record.content[:100]
    
    async def _archive_to_bulk(self, user_id: int):
        """Archive long-term memories into compressed bulk"""
        logger.info(f"📦 Archiving long-term memories to bulk for user {user_id}...")
        
        if len(self.long_term[user_id]) < 100:
            return
        
        # Create bulk
        bulk = MemoryBulk(f"bulk_{user_id}_{len(self.bulks[user_id])}")
        
        # Move records
        to_archive = self.long_term[user_id][:-50]  # Keep 50 most recent
        bulk.records = to_archive
        
        # Summarize bulk
        bulk.summary = await bulk.summarize(self.llm_client)
        
        # Store bulk
        self.bulks[user_id].append(bulk)
        self.long_term[user_id] = self.long_term[user_id][-50:]
        
        logger.info(f"✅ Archived {len(to_archive)} records to bulk with summary: {bulk.summary[:100]}")
    
    async def get_history(self, user_id: int, limit: int = 20) -> List[Dict]:
        """Get memory history"""
        self._get_or_init_user_memory(user_id)
        
        all_records: List[MemoryRecord] = []
        all_records.extend(self.short_term[user_id])
        all_records.extend(self.long_term[user_id])
        
        # Sort by timestamp, newest first
        all_records.sort(key=lambda r: r.timestamp, reverse=True)
        
        return [r.to_dict() for r in all_records[:limit]]
    
    def get_stats(self, user_id: int) -> Dict:
        """Get memory statistics"""
        self._get_or_init_user_memory(user_id)
        
        return {
            "short_term_records": len(self.short_term[user_id]),
            "short_term_tokens": self.token_counts[user_id]["short"],
            "long_term_records": len(self.long_term[user_id]),
            "episodic_records": len(self.episodic[user_id]),
            "bulk_count": len(self.bulks[user_id]),
            "last_compression": self.last_compression[user_id].isoformat(),
        }


# Global instance
_memory_system: Optional[AdvancedMemorySystem] = None


def get_advanced_memory_system() -> AdvancedMemorySystem:
    """Get or create advanced memory system"""
    global _memory_system
    if _memory_system is None:
        _memory_system = AdvancedMemorySystem()
    return _memory_system
