"""
Agent routes - Chat and conversation endpoints
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.conversation import ChatRequest, ChatResponse, Message
from app.database import get_db
from app.models.conversation import Conversation as ConversationModel
from app.models.message import Message as MessageModel
from app.models.user import User as UserModel
from app.agents.omnix_agent import get_omnix_agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agent", tags=["agent"])


def get_or_create_test_user(db: Session) -> UserModel:
    """Get or create a test user for conversations"""
    test_user = db.query(UserModel).filter(UserModel.username == "test_user").first()
    
    if not test_user:
        test_user = UserModel(
            email="test@omnix.local",
            username="test_user",
            hashed_password="hashed_test_password",
            full_name="Test User"
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        logger.info(f"Created test user with id={test_user.id}")
    
    return test_user


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Send message to agent and get response"""
    try:
        # Get agent
        agent = get_omnix_agent()
        
        # Get or create test user
        user = get_or_create_test_user(db)
        
        # Get or create conversation
        conversation_id = request.conversation_id
        if conversation_id:
            conversation = db.query(ConversationModel).filter(
                ConversationModel.id == conversation_id
            ).first()
            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found"
                )
        else:
            # Create new conversation
            conversation = ConversationModel(
                user_id=user.id,
                title=request.message[:50] + ("..." if len(request.message) > 50 else "")
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            conversation_id = conversation.id
        
        # Get conversation history
        messages = db.query(MessageModel).filter(
            MessageModel.conversation_id == conversation_id
        ).order_by(MessageModel.created_at).all()
        
        history = [
            {
                "role": m.role,
                "content": m.content,
                "meta": m.meta or {},
                "tools_used": m.tools_used or [],
            }
            for m in messages
        ]
        
        # Process request through agent
        result = await agent.handle_conversation(
            user_id=user.id,
            message=request.message,
            conversation_history=history
        )
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Failed to process request")
            )
        
        # Save user message
        user_msg = MessageModel(
            conversation_id=conversation_id,
            role="user",
            content=request.message
        )
        db.add(user_msg)
        db.commit()
        
        # Save assistant response
        assistant_msg = MessageModel(
            conversation_id=conversation_id,
            role="assistant",
            content=result["response"],
            tools_used=result.get("tools_used", []),
            meta={
                "next_steps": result.get("next_steps", []),
                "tool_results": result.get("tool_results", []),
                "resolved_message": result.get("resolved_message"),
            },
        )
        db.add(assistant_msg)
        db.commit()
        
        return ChatResponse(
            conversation_id=conversation_id,
            message_id=assistant_msg.id,
            response=result["response"],
            tools_used=result.get("tools_used", []),
            next_steps=result.get("next_steps", [])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/history")
async def get_conversation_history(db: Session = Depends(get_db)):
    """Get conversation history for current user (test user)"""
    try:
        # Get test user
        user = get_or_create_test_user(db)
        
        conversations = db.query(ConversationModel).filter(
            ConversationModel.user_id == user.id
        ).order_by(ConversationModel.created_at.desc()).all()
        
        return {
            "user_id": user.id,
            "conversations": [
                {
                    "id": c.id,
                    "title": c.title,
                    "created_at": c.created_at.isoformat(),
                    "message_count": len(c.messages)
                }
                for c in conversations
            ],
            "total": len(conversations)
        }
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_agent_status():
    """Get agent operational status"""
    try:
        agent = get_omnix_agent()
        return {
            "status": "🟢 operational",
            "version": "1.0.0",
            "model": agent.model_name,
            "tools_available": len(agent.tools)
        }
    except Exception as e:
        logger.error(f"Error getting agent status: {e}")
        return {
            "status": "🔴 offline",
            "error": str(e)
        }


@router.get("/tools")
async def list_agent_tools():
    """List all available tools"""
    try:
        agent = get_omnix_agent()
        return {
            "tools": agent.get_available_tools()
        }
    except Exception as e:
        logger.error(f"Error listing tools: {e}")
        raise HTTPException(status_code=500, detail=str(e))
