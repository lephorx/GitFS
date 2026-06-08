import time
import platform
import sqlite3
from datetime import datetime, timezone

import psutil
from fastapi import APIRouter, FastAPI
from pydantic import BaseModel

app = FastAPI()        # add this
router = APIRouter() 
    
START_TIME = time.time()


class HealthResponse(BaseModel):
    status: str
    uptime_seconds: float
    timestamp: str
    system: dict
    storage: dict


def check_sqlite(db_path: str) -> dict:
    try:
        conn = sqlite3.connect(db_path, timeout=2)
        conn.execute("SELECT 1")
        conn.close()
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.get("/health", response_model=HealthResponse)
def health():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return HealthResponse(
        status="healthy",
        uptime_seconds=round(time.time() - START_TIME, 2),
        timestamp=datetime.now(timezone.utc).isoformat(),
        system={
            "python": platform.python_version(),
            "platform": platform.system(),
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_used_mb": round(mem.used / 1024 / 1024, 1),
            "memory_total_mb": round(mem.total / 1024 / 1024, 1),
            "memory_percent": mem.percent,
        },
        storage={
            "sqlite": check_sqlite("gitfs.db"),
            "disk_free_gb": round(disk.free / 1024 ** 3, 2),
            "disk_percent": disk.percent,
        },
    )