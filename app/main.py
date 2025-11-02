from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routes import webhook
from app.services.database import init_db
from app.services.logger import logger
from app.config.settings import settings


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Realflow Webhook Server...")
    init_db()
    logger.info("Database initialized successfully")
    logger.info(f"Webhook URL: http://localhost:{settings.port}/webhook/vapi")
    logger.info(f"Dashboard: http://localhost:{settings.port}/webhook/calls")
    yield
    # Shutdown
    logger.info("Shutting down server...")


# Create FastAPI app
app = FastAPI(
    title="Vapi Realflow Webhook",
    description="Webhook endpoint for Apex Property Group AI voice agent - receives and logs all inbound calls",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(webhook.router)


# Root endpoint
@app.get("/")
async def root():
    return {
        "status": "running",
        "service": "Vapi Realflow Webhook",
        "version": "1.0.0",
        "endpoints": {
            "webhook": "/webhook/vapi",
            "view_all_calls": "/webhook/calls",
            "get_call": "/webhook/calls/{call_id}",
            "hot_leads": "/webhook/leads/hot",
            "statistics": "/webhook/stats",
            "health": "/health"
        },
        "documentation": "/docs",
        "openapi": "/openapi.json"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Vapi Realflow Webhook"}

