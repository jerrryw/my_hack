import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, courses, chat, instructor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified")

app = FastAPI(
    title="AI Teaching Assistant Platform",
    description="AI-powered teaching assistant for courses",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(chat.router)
app.include_router(instructor.router)


@app.on_event("startup")
async def startup_event():
    """Log configuration on startup"""
    from app.config import get_settings
    settings = get_settings()
    
    logger.info("="*50)
    logger.info("Application Configuration:")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug: {settings.debug}")
    logger.info(f"Database URL: {settings.database_url}")
    
    api_key = settings.openai_api_key
    if api_key and api_key not in ["your_openai_api_key_here", "your_claude_api_key_here"]:
        logger.info(f"✅ OpenAI API Key: {api_key[:15]}...{api_key[-4:]}")
    else:
        logger.error("❌ OpenAI API Key: NOT SET or using placeholder!")
        logger.error("⚠️  Chat and AI features will NOT work!")
        logger.error("⚠️  Please set OPENAI_API_KEY in .env file")
    
    logger.info("="*50)


@app.get("/")
def root():
    return {
        "message": "AI Teaching Assistant Platform API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting AI Teaching Assistant Platform API")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
