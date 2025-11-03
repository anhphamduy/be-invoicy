import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.containers import Container
from app.api.routes import invoices, upload, settings as settings_routes, sap, logs

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)

container = Container()
container.config.from_dict(settings.model_dump())
app.container = container

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(invoices.router, prefix="/api/invoices", tags=["invoices"])
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(settings_routes.router, prefix="/api/settings", tags=["settings"])
app.include_router(sap.router, prefix="/api/sap", tags=["sap"])
app.include_router(logs.router, prefix="/api/logs", tags=["logs"])


@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.app_name}"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

