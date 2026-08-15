from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from app.config import get_settings
from app.api import (
    auth, users, species, observations, relationships,
    achievements, missions, community, search, ai, knowledge_graph,
    image_proxy,
    admin,
)

settings = get_settings()
resource_pic_root = Path(__file__).resolve().parents[2] / "resource_pic"
resource_pic_root.mkdir(parents=True, exist_ok=True)
resource_user_data_root = Path(__file__).resolve().parents[2] / "resource_user_data"
resource_user_data_root.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Earth Atlas API",
    description="AI-powered Global Biodiversity Intelligence Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/resource_pic",
    StaticFiles(directory=resource_pic_root),
    name="resource_pic",
)
app.mount("/resource_user_data", StaticFiles(directory=resource_user_data_root), name="resource_user_data")

app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(users.router, prefix=settings.API_V1_PREFIX)
app.include_router(species.router, prefix=settings.API_V1_PREFIX)
app.include_router(observations.router, prefix=settings.API_V1_PREFIX)
app.include_router(relationships.router, prefix=settings.API_V1_PREFIX)
app.include_router(achievements.router, prefix=settings.API_V1_PREFIX)
app.include_router(missions.router, prefix=settings.API_V1_PREFIX)
app.include_router(community.router, prefix=settings.API_V1_PREFIX)
app.include_router(search.router, prefix=settings.API_V1_PREFIX)
app.include_router(ai.router, prefix=settings.API_V1_PREFIX)
app.include_router(knowledge_graph.router, prefix=settings.API_V1_PREFIX)
app.include_router(image_proxy.router, prefix=settings.API_V1_PREFIX)
app.include_router(admin.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def root():
    return {
        "name": "Earth Atlas API",
        "version": "1.0.0",
        "description": "AI-powered Global Biodiversity Intelligence Platform",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
