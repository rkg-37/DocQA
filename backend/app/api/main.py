from fastapi import APIRouter
from app.api.routes import ask , upload

api_router = APIRouter()
api_router.include_router(ask.router)
api_router.include_router(upload.router)