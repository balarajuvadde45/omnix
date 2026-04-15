"""
SKILL.md Standard Implementation
Based on Agent Zero's skill system

Features:
- SKILL.md standard support
- Dynamic skill discovery and loading
- Hierarchical skill resolution
- Skill-based knowledge injection
- Trigger-based skill activation
"""

import logging
import yaml
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class Skill:
    """Skill definition based on SKILL.md standard"""
    name: str
    description: str
    version: str
    author: str
    tags: List[str]
    triggers: List[str]
    allowed_tools: List[str]
    content: str  # Markdown body
    compatibility: str
    license: str
    path: Path
    discovered_at: datetime = None
    
    def __post_init__(self):
        if self.discovered_at is None:
            self.discovered_at = datetime.utcnow()
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "author": self.author,
            "tags": self.tags,
            "triggers": self.triggers,
            "allowed_tools": self.allowed_tools,
            "compatibility": self.compatibility,
            "license": self.license,
            "content_preview": self.content[:200] + "..." if len(self.content) > 200 else self.content,
        }


class SkillParser:
    """Parse SKILL.md files"""
    
    @staticmethod
    def split_frontmatter(content: str) -> tuple[Dict, str]:
        """Split SKILL.md into frontmatter and body"""
        lines = content.split("\n")
        
        if not lines or lines[0].strip() != "---":
            return {}, content
        
        # Find ending ---
        end_idx = None
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end_idx = i
                break
        
        if end_idx is None:
            return {}, content
        
        # Parse frontmatter
        fm_text = "\n".join(lines[1:end_idx])
        try:
            frontmatter = yaml.safe_load(fm_text) or {}
        except:
            frontmatter = {}
        
        # Get body
        body = "\n".join(lines[end_idx + 1:]).strip()
        
        return frontmatter, body
    
    @staticmethod
    def parse_skill_md(file_path: str) -> Optional[Skill]:
        """Parse a SKILL.md file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.error(f"Error reading skill file {file_path}: {e}")
            return None
        
        frontmatter, body = SkillParser.split_frontmatter(content)
        
        # Extract fields with defaults
        skill = Skill(
            name=frontmatter.get("name") or frontmatter.get("skill", "unknown"),
            description=frontmatter.get("description") or frontmatter.get("when_to_use", ""),
            version=str(frontmatter.get("version", "1.0.0")),
            author=str(frontmatter.get("author", "unknown")),
            tags=SkillParser._coerce_list(frontmatter.get("tags", [])),
            triggers=SkillParser._coerce_list(frontmatter.get("triggers", [])),
            allowed_tools=SkillParser._coerce_list(frontmatter.get("allowed-tools", [])),
            content=body,
            compatibility=str(frontmatter.get("compatibility", "Claude Code, Cursor")),
            license=str(frontmatter.get("license", "MIT")),
            path=Path(file_path),
        )
        
        logger.info(f"✅ Parsed skill: {skill.name} (v{skill.version})")
        return skill
    
    @staticmethod
    def _coerce_list(value: Any) -> List[str]:
        """Convert value to list of strings"""
        if isinstance(value, list):
            return [str(v) for v in value]
        if isinstance(value, str):
            return [value]
        return []


class SkillRegistry:
    """Registry for discovered and loaded skills"""
    
    def __init__(self):
        self.skills: Dict[str, Skill] = {}
        self.by_trigger: Dict[str, List[Skill]] = {}
        self.by_tag: Dict[str, List[Skill]] = {}
        self.discovery_paths: List[Path] = []
        
        logger.info("✅ Skill Registry initialized")
    
    def add_discovery_path(self, path: str):
        """Add path for skill discovery"""
        p = Path(path)
        if p not in self.discovery_paths:
            self.discovery_paths.append(p)
            logger.info(f"📂 Added skill discovery path: {path}")
    
    def discover_skills(self) -> List[Skill]:
        """Discover all SKILL.md files in registered paths"""
        discovered = []
        
        for path in self.discovery_paths:
            if not path.exists():
                continue
            
            # Recursively find SKILL.md files
            for skill_file in path.rglob("SKILL.md"):
                try:
                    skill = SkillParser.parse_skill_md(str(skill_file))
                    if skill:
                        discovered.append(skill)
                        self._index_skill(skill)
                except Exception as e:
                    logger.error(f"Error discovering skill {skill_file}: {e}")
        
        logger.info(f"✅ Discovered {len(discovered)} skills")
        return discovered
    
    def _index_skill(self, skill: Skill):
        """Index skill by name, triggers, and tags"""
        # Index by name
        key = skill.name.lower().replace(" ", "_")
        self.skills[key] = skill
        
        # Index by triggers
        for trigger in skill.triggers:
            trigger_lower = trigger.lower()
            if trigger_lower not in self.by_trigger:
                self.by_trigger[trigger_lower] = []
            self.by_trigger[trigger_lower].append(skill)
        
        # Index by tags
        for tag in skill.tags:
            tag_lower = tag.lower()
            if tag_lower not in self.by_tag:
                self.by_tag[tag_lower] = []
            self.by_tag[tag_lower].append(skill)
    
    def search_skills(self, query: str, limit: int = 10) -> List[Skill]:
        """Search skills by name, description, or trigger"""
        query_lower = query.lower()
        scored: List[tuple[int, Skill]] = []
        
        for skill in self.skills.values():
            score = 0
            
            # Name match
            if query_lower == skill.name.lower():
                score += 100
            elif query_lower in skill.name.lower():
                score += 50
            
            # Description match
            if query_lower in skill.description.lower():
                score += 30
            
            # Trigger match
            if any(query_lower in t.lower() for t in skill.triggers):
                score += 40
            
            # Tag match
            if any(query_lower in t.lower() for t in skill.tags):
                score += 20
            
            if score > 0:
                scored.append((score, skill))
        
        # Sort by score
        scored.sort(key=lambda x: x[0], reverse=True)
        
        return [skill for _, skill in scored[:limit]]
    
    def get_skills_for_task(self, task_description: str) -> List[Skill]:
        """Get relevant skills for a task"""
        relevant = []
        
        # Search by keywords
        keywords = task_description.lower().split()
        
        for keyword in keywords:
            if len(keyword) > 3:  # Skip short words
                # Check triggers
                if keyword in self.by_trigger:
                    relevant.extend(self.by_trigger[keyword])
                
                # Check tags
                if keyword in self.by_tag:
                    relevant.extend(self.by_tag[keyword])
        
        # Deduplicate and sort by relevance
        unique = {}
        for skill in relevant:
            if skill.name not in unique:
                unique[skill.name] = skill
        
        return list(unique.values())
    
    def format_skill_for_context(self, skill: Skill) -> str:
        """Format skill for inclusion in agent context"""
        lines = [
            f"# Skill: {skill.name}",
            f"**Version:** {skill.version}",
            f"**Author:** {skill.author}",
            f"**Tags:** {', '.join(skill.tags)}",
            f"**Allowed Tools:** {', '.join(skill.allowed_tools)}",
            "",
            f"## Description",
            skill.description,
            "",
            f"## Implementation",
            skill.content,
        ]
        
        return "\n".join(lines)


class SkillLoader:
    """Load and inject skills into agent context"""
    
    def __init__(self, registry: SkillRegistry):
        self.registry = registry
        self.loaded_skills: Dict[str, Skill] = {}
        self.agent_skills: Dict[int, List[Skill]] = {}  # user_id -> skills
        
        logger.info("✅ Skill Loader initialized")
    
    def load_skill(self, skill_name: str) -> Optional[str]:
        """Load a skill and return formatted content"""
        # Search for skill
        matches = self.registry.search_skills(skill_name, limit=1)
        
        if not matches:
            logger.warning(f"⚠️ Skill not found: {skill_name}")
            return None
        
        skill = matches[0]
        self.loaded_skills[skill.name] = skill
        
        formatted = self.registry.format_skill_for_context(skill)
        logger.info(f"✅ Loaded skill: {skill.name}")
        
        return formatted
    
    def get_skills_for_agent(self, user_id: int, task_description: str) -> str:
        """Get relevant skills for agent and task"""
        relevant_skills = self.registry.get_skills_for_task(task_description)
        
        if not relevant_skills:
            return ""
        
        # Store for user
        if user_id not in self.agent_skills:
            self.agent_skills[user_id] = []
        
        self.agent_skills[user_id].extend(relevant_skills)
        
        # Format all relevant skills
        skill_content = "\n\n---\n\n".join(
            self.registry.format_skill_for_context(skill)
            for skill in relevant_skills[:5]  # Limit to 5 skills
        )
        
        return f"""## Available Skills

The following skills can help with this task:

{skill_content}"""


# Global instances
_skill_registry: Optional[SkillRegistry] = None
_skill_loader: Optional[SkillLoader] = None


def get_skill_registry() -> SkillRegistry:
    """Get or create skill registry"""
    global _skill_registry
    if _skill_registry is None:
        _skill_registry = SkillRegistry()
    return _skill_registry


def get_skill_loader() -> SkillLoader:
    """Get or create skill loader"""
    global _skill_loader
    if _skill_loader is None:
        _skill_loader = SkillLoader(get_skill_registry())
    return _skill_loader


def discover_skills_in_path(path: str):
    """Register path for skill discovery"""
    registry = get_skill_registry()
    registry.add_discovery_path(path)
    return registry.discover_skills()
