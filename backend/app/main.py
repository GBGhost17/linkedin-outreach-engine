import os
import sys
import json
import subprocess
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from app.core.config import LOG_FILE, RUNTIME_CONFIG_FILE, BASE_DIR
from app.services.sheets_service import get_all_leads, get_inbox_logs

app = FastAPI(title="NexusAI LinkedIn Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

bot_process = None


class CampaignPayload(BaseModel):
    keyword: str
    max_results: int
    page_num: int
    dry_run: bool
    daily_limit: int
    enable_outbound: bool = True
    enable_inbox: bool = False
    value_prop: str


@app.get("/api/status")
def get_status():
    global bot_process
    is_running = bot_process is not None and bot_process.poll() is None
    logs = ""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            logs = f.read()
    return {
        "is_running": is_running,
        "logs": logs or "System standby. Configure your campaign and click Launch...",
    }


@app.post("/api/start")
def start_campaign(payload: CampaignPayload):
    global bot_process
    if bot_process is not None and bot_process.poll() is None:
        return {"status": "already_running"}

    with open(RUNTIME_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(payload.model_dump(), f, ensure_ascii=False, indent=2)

    # Chạy runner.py dưới dạng module từ thư mục backend/
    bot_process = subprocess.Popen(
        [sys.executable, "-m", "app.runner"], cwd=str(BASE_DIR)
    )
    return {"status": "started"}


@app.post("/api/stop")
def stop_campaign():
    global bot_process
    if bot_process is not None and bot_process.poll() is None:
        bot_process.terminate()
        bot_process = None
        return {"status": "stopped"}
    return {"status": "not_running"}


@app.get("/api/crm")
def get_crm_data():
    return {"leads": get_all_leads(), "inbox_logs": get_inbox_logs()}


# Phục vụ bản build React tĩnh khi đóng gói production
frontend_dist = BASE_DIR.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="static")
