import sys
import os
from pathlib import Path

from fastapi import FastAPI

SERVER_ROOT = Path(__file__).resolve().parents[1]
if str(SERVER_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVER_ROOT))

from app.api.v1 import api_router
from app.db.session import engine
from app.db.base import base
import app.models
import uvicorn

base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(api_router)

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.getenv("BACKEND_HOST", "127.0.0.1"),
        port=int(os.getenv("BACKEND_PORT", "8001")),
        reload=True,
    )