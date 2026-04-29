"""
Example of using Omnix Agent

This shows how to use the refactored Omnix Agent with:
- Context-based storage (no database)
- LLM-only tools
- Markdown-based prompts
- Learning from interactions
"""

import asyncio
import logging
from app.god_level_agent import OmnixAgent

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def example_1_find_service():
    """Example 1: Find a plumber"""
    
    print("\n" + "="*70)
    print("EXAMPLE 1: Find a Plumber")
    print("="*70 + "\n")
    
    # Create agent for user 1
    agent = OmnixAgent(user_id=1)
    
    # Start a new session
    context_id = await agent.start_session()
    print(f"✅ Session started: {context_id}\n")
    
    # Ask for a plumber
    response = await agent.process_request(
        user_request="Find me a plumber in Ongole, AP",
        user_location="Ongole, AP",
        user_preferences={"min_rating": 4.0}
    )
    
    print(f"\n🤖 Agent Response:")
    print(f"   {response['response']}\n")
    
    return context_id


async def example_2_follow_up(context_id):
    """Example 2: Follow-up question using same context"""
    
    print("\n" + "="*70)
    print("EXAMPLE 2: Follow-up Question")
    print("="*70 + "\n")
    
    agent = OmnixAgent(user_id=1)
    
    # Restore previous session
    if await agent.restore_session(context_id):
        print(f"✅ Session restored: {context_id}\n")
        
        # Ask a follow-up question
        response = await agent.handle_follow_up(
            "What about electricians in the same area?"
        )
        
        print(f"\n🤖 Agent Response:")
        print(f"   {response['response']}\n")


async def example_3_food_ordering():
    """Example 3: Order food"""
    
    print("\n" + "="*70)
    print("EXAMPLE 3: Order Food")
    print("="*70 + "\n")
    
    agent = OmnixAgent(user_id=2)
    
    context_id = await agent.start_session()
    print(f"✅ Session started: {context_id}\n")
    
    response = await agent.process_request(
        user_request="Order me chicken biryani from nearby restaurants",
        user_location="Ongole, AP"
    )
    
    print(f"\n🤖 Agent Response:")
    print(f"   {response['response']}\n")
    
    return context_id


async def example_4_learning():
    """Example 4: Agent learning from interactions"""
    
    print("\n" + "="*70)
    print("EXAMPLE 4: Agent Learning")
    print("="*70 + "\n")
    
    agent = OmnixAgent(user_id=3)
    context_id = await agent.start_session()
    
    # First interaction - looking for plumber
    print("🔍 First interaction - searching for plumber\n")
    await agent.process_request(
        user_request="Find a plumber near me",
        user_location="Hyderabad, TS"
    )
    
    # Second interaction - looking for electrician
    print("\n🔍 Second interaction - searching for electrician\n")
    response2 = await agent.process_request(
        user_request="Now find an electrician",
        user_location="Hyderabad, TS"
    )
    
    3. Third interaction - follow-up
    print("\n🔍 Third interaction - follow-up on services\n")
    response3 = await agent.handle_follow_up(
        "I'm also interested in plumbing repairs, can you suggest the best option?"
    )
    
    print("\n✅ Agent learned from interactions:")
    print("   - User's location: Hyderabad, TS")
    print("   - User interests: plumbing, electrical work")
    print("   - User behavior: follows up with related services")


async def main():
    """Run all examples"""
    
    print("\n" + "█"*70)
    print("█ OMNIX AGENT = GOD - USAGE EXAMPLES")
    print("█"*70 + "\n")
    
    # Example 1: Find service
    context_id_1 = await example_1_find_service()
    
    # Example 2: Follow-up
    await example_2_follow_up(context_id_1)
    
    # Example 3: Food ordering
    context_id_3 = await example_3_food_ordering()
    
    # Example 4: Learning
    await example_4_learning()
    
    print("\n" + "█"*70)
    print("█ ALL EXAMPLES COMPLETED")
    print("█"*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
