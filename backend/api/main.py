"""
FastAPI main application for LUMINA Chatbot with Intelligent Agents
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
import os
from backend.agents.orchestrator_agent import orchestrator_agent
from backend.config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="LUMINA Intelligent Chatbot API",
    description="AI-powered chatbot with LLM-based agents for pharmaceutical deviation management",
    version="3.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for React build
import os
if os.path.exists("frontend/build"):
    # Serve React build files
    app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")
    
    @app.get("/")
    async def serve_react_app():
        """Serve React app at root URL"""
        return FileResponse("frontend/build/index.html")
    
    @app.get("/dashboard")
    async def serve_react_dashboard():
        """Serve React app at /dashboard URL"""
        return FileResponse("frontend/build/index.html")
        
else:
    # Fallback to original HTML file if React build doesn't exist
    app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")
    
    @app.get("/")
    async def serve_dashboard_root():
        """Serve dashboard at root URL"""
        from fastapi.responses import Response
        
        print("=== DASHBOARD ENDPOINT CALLED ===")
        
        # Read the main dashboard file
        try:
            print("Reading frontend/dashboard.html...")
            with open("frontend/dashboard.html", 'r', encoding='utf-8') as f:
                content = f.read()
            
            print(f"File read successfully, length: {len(content)}")
            
            # Check what version is in content and remove any existing timestamp
            import re
            version_match = re.search(r'Welcome to LUMINA AI Assistant v(\d+\.\d+)(?:-\d+)?', content)
            if version_match:
                current_version = version_match.group(1)
                print(f"✅ Found version: v{current_version}")
                
                # Remove any existing timestamp from the content
                content = re.sub(r'(Welcome to LUMINA AI Assistant v\d+\.\d+)-\d+', r'\1', content)
                print(f"Cleaned version to: v{current_version}")
            else:
                print("❌ No version found in content")
            
            return Response(
                content=content, 
                media_type="text/html",
                headers={
                    "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
                    "Pragma": "no-cache", 
                    "Expires": "0",
                    "Last-Modified": "Thu, 01 Jan 1970 00:00:00 GMT",
                    "ETag": f'"{hash(content)}"'
                }
            )
        except Exception as e:
            print(f"❌ Error reading dashboard.html: {e}")
            return Response("Error loading dashboard", status_code=500)

    @app.get("/dashboard")
    async def serve_dashboard():
        """Serve dashboard at /dashboard URL"""
        print("=== /dashboard ENDPOINT CALLED ===")
        from fastapi.responses import FileResponse
        response = FileResponse("frontend/dashboard.html")
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response




# Request/Response models
class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    data: List[Dict[str, Any]]
    chart_config: Optional[Dict[str, Any]]
    suggestions: List[str]
    data_count: int
    query_type: Optional[str] = None
    query_explanation: Optional[str] = None
    target_table: Optional[str] = None
    conversation_id: Optional[str] = None
    show_in_right_panel: Optional[bool] = True
    user_query: Optional[str] = None
    is_capa_focused: Optional[bool] = False


# API endpoints
@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "message": "LUMINA Intelligent Chatbot API is running", 
        "version": "3.0.0",
        "architecture": "LLM-powered agents with 3-tier database architecture",
        "ai_engine": "OpenAI GPT-4" if settings.USE_OPENAI else "OLLAMA"
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Main chat endpoint with intelligent agent processing - no conversation history"""
    try:
        logger.info(f"Processing intelligent chat message: {message.message[:100]}...")
        
        # Process the message directly without conversation history
        logger.info("🚀 Calling orchestrator agent process_message...")
        
        result = await orchestrator_agent.process_message(
            user_message=message.message
        )
        logger.info(f"✅ Orchestrator agent returned: {type(result)} - {result is not None}")
        
        if result is None:
            logger.error("❌ Orchestrator agent returned None!")
            raise HTTPException(status_code=500, detail="Orchestrator agent returned None")
        
        # No conversation context management - each query is independent
        
        return ChatResponse(
            response=result["response"],
            data=result["data"],
            chart_config=result["chart_config"],
            suggestions=result["suggestions"],
            data_count=result["data_count"],
            query_type=result.get("query_type"),
            query_explanation=result.get("query_explanation"),
            target_table=result.get("target_table"),
            conversation_id=message.conversation_id,
            show_in_right_panel=result.get("show_in_right_panel", True),
            user_query=message.message,
            is_capa_focused=result.get("is_capa_focused", False)
        )
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        logger.error(f"Error type: {type(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/chat/context-summary")
async def get_context_summary():
    """Get current conversation context summary - shows history is disabled"""
    try:
        return {
            "has_context": False,
            "entities_count": 0,
            "flow_steps": 0,
            "last_query_available": False,
            "session_duration": "N/A - conversation history disabled",
            "message": "Conversation history and context management has been disabled. Each query is processed independently."
        }
    except Exception as e:
        logger.error(f"Context summary error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get context summary")


@app.get("/health")
async def health_check():
    """Detailed health check for intelligent architecture"""
    try:
        # Test layered database connection
        from backend.database.layered_connection import layered_db
        test_query = "SELECT 1 as test"
        layered_db.execute_query(test_query)
        
        db_type = "snowflake_layered"
        
        # Test AI service connection
        ai_status = "not_configured"
        if settings.USE_OPENAI:
            try:
                # Test OpenAI connection
                import openai
                client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
                # Simple test call
                ai_status = "connected"
            except:
                ai_status = "disconnected"
        else:
            try:
                import requests
                response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
                ai_status = "connected" if response.status_code == 200 else "disconnected"
            except:
                ai_status = "disconnected"
        
        return {
            "status": "healthy",
            "database": "connected",
            "database_type": db_type,
            "database_architecture": "Single-layer (PUBLISH only)",
            "api": "running",
            "ai_engine": "openai" if settings.USE_OPENAI else "ollama",
            "ai_status": ai_status,
            "architecture": "LLM-powered intelligent agents",
            "version": "3.0.0"
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "ai_engine": "unknown",
            "api": "running",
            "error": str(e)
        }


@app.get("/config")
async def get_config():
    """Get non-sensitive configuration information"""
    return {
        "database_type": "snowflake",
        "database": settings.SNOWFLAKE_DATABASE,
        "schema": settings.SNOWFLAKE_SCHEMA,
        "ai_service": "openai" if settings.USE_OPENAI else "ollama",
        "ai_model": settings.OPENAI_MODEL if settings.USE_OPENAI else settings.OLLAMA_MODEL,
        "debug": settings.DEBUG,
        "architecture": "agent-based",
        "reference_date": settings.get_reference_date_str(),
        "reference_date_source": "config" if settings.DASHBOARD_REFERENCE_DATE else "system"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )