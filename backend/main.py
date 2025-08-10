from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import campaigns, leads
from app.api import users  # Import users for authentication

app = FastAPI(
    title=settings.project_name,
    openapi_url=f"{settings.api_v1_str}/openapi.json"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users.router, prefix="/api/auth", tags=["authentication"])
app.include_router(campaigns.router, prefix="/api/campaigns", tags=["campaigns"])
app.include_router(leads.router, prefix="/api/leads", tags=["leads"])

# Include v2 endpoints for backward compatibility if needed
app.include_router(campaigns.router, prefix="/api/v2/campaigns", tags=["campaigns-v2"])
app.include_router(leads.router, prefix="/api/v2/leads", tags=["leads-v2"])


@app.get("/")
def read_root():
    return {"message": "Lead Generation Platform API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}