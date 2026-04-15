#!/usr/bin/env python
"""
Verification script - Check if all modules can be imported
Run this before starting the server to catch any import errors
"""

import sys
import traceback

def verify_imports():
    """Verify all imports work correctly"""
    
    print("🔍 Omnix Agent - Import Verification")
    print("=" * 50)
    
    tests = []
    
    # Test 1: Config
    try:
        from app.config import settings
        print("✅ Configuration loaded")
        print(f"   Database: {settings.DATABASE_URL}")
        print(f"   Environment: {settings.ENVIRONMENT}")
        tests.append(True)
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 2: Database
    try:
        from app.database import Base, SessionLocal, get_db, init_db
        print("✅ Database setup loaded")
        tests.append(True)
    except Exception as e:
        print(f"❌ Database import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 3: Models
    try:
        from app.models import (
            User, Conversation, Message, Booking,
            APIKey, ServiceProvider, AuditLog
        )
        print("✅ All 7 models imported successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ Models import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 4: Schemas
    try:
        from app.schemas import (
            UserCreate, UserUpdate,
            ChatRequest, ChatResponse,
            BookingCreate
        )
        print("✅ All schemas imported successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ Schemas import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 5: Tools
    try:
        from app.tools import AVAILABLE_TOOLS, get_tool, list_tools
        tools = list_tools()
        print(f"✅ Tools loaded ({len(tools)} tools available)")
        for tool in tools:
            print(f"   - {tool['name']}")
        tests.append(True)
    except Exception as e:
        print(f"❌ Tools import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 6: Services
    try:
        from app.services import UserService, ConversationService, BookingService
        print("✅ All services imported successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ Services import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 7: Agent
    try:
        from app.agents import OmnixAgent, get_omnix_agent, IntentRecognizer, Planner
        print("✅ Agent components imported successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ Agent import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 8: API Routes
    try:
        from app.api import router
        print("✅ API router imported successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ API router import failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Test 9: FastAPI App
    try:
        from main import app
        print("✅ FastAPI app created successfully")
        tests.append(True)
    except Exception as e:
        print(f"❌ FastAPI app failed: {e}")
        traceback.print_exc()
        tests.append(False)
    
    # Summary
    print("\n" + "=" * 50)
    passed = sum(tests)
    total = len(tests)
    
    if passed == total:
        print(f"✅ All {total} import tests passed!")
        print("\n🚀 Ready to start the server!")
        return 0
    else:
        print(f"❌ {total - passed} test(s) failed, {passed} passed")
        print("\n📝 Fix the import errors above before running the server")
        return 1

if __name__ == "__main__":
    sys.exit(verify_imports())
