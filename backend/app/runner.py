import asyncio
import json
import os
from playwright.async_api import async_playwright
from app.core.config import STATE_FILE, USER_AGENT, RUNTIME_CONFIG_FILE
from app.core.utils import log_event, clear_logs, human_delay, safe_goto
from app.services.linkedin_bot import (
    search_prospects,
    extract_headline_and_draft,
    send_connection_request,
)
from app.services.inbox_bot import process_unread_messages
from app.services.sheets_service import (
    save_prospects_to_sheet,
    save_inbox_logs_to_sheet,
)


def load_runtime_config() -> dict:
    default_cfg = {
        "keyword": "Marketing Director",
        "max_results": 3,
        "page_num": 1,
        "dry_run": True,
        "daily_limit": 15,
        "enable_outbound": True,
        "enable_inbox": False,
        "value_prop": "I build lightweight Python & AI automation workflows that save teams 10+ hours a week.",
    }
    if os.path.exists(RUNTIME_CONFIG_FILE):
        try:
            with open(RUNTIME_CONFIG_FILE, "r", encoding="utf-8") as f:
                default_cfg.update(json.load(f))
        except Exception:
            pass
    return default_cfg


async def execute_campaign():
    clear_logs()
    cfg = load_runtime_config()
    log_event(
        f"Khởi động chiến dịch: '{cfg['keyword']}' | Trang: {cfg['page_num']} | Số lượng: {cfg['max_results']} | Dry-Run: {cfg['dry_run']}"
    )

    if not os.path.exists(STATE_FILE):
        log_event(f"[LỖI] Không tìm thấy file phiên đăng nhập '{STATE_FILE}'.")
        return

    launch_args = [
        "--disable-blink-features=AutomationControlled",
        "--disable-quic",
        "--no-sandbox",
        "--disable-dev-shm-usage",
    ]

    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(
                channel="chrome", headless=False, args=launch_args
            )
        except Exception:
            browser = await p.chromium.launch(headless=False, args=launch_args)

        context = await browser.new_context(
            storage_state=STATE_FILE,
            user_agent=USER_AGENT,
            viewport={"width": 1280, "height": 800},
        )
        page = await context.new_page()

        # Chặn tải video/media nặng để tăng tốc độ phản hồi và tránh rớt kết nối
        await page.route("**/*.{mp4,webm,avi,mov}", lambda route: route.abort())

        log_event("Đang xác thực phiên đăng nhập LinkedIn...")
        await safe_goto(page, "https://www.linkedin.com/mynetwork/")
        await human_delay(2, 3)

        if "login" in page.url or "checkpoint" in page.url:
            log_event(
                "[LỖI] Phiên đăng nhập đã hết hạn. Vui lòng cập nhật lại linkedin_state.json."
            )
            await browser.close()
            return

        log_event("Đăng nhập thành công!")

        # 1. Luồng Outbound Prospecting
        if cfg.get("enable_outbound", True):
            prospects = await search_prospects(
                page,
                keyword=cfg["keyword"],
                max_results=cfg["max_results"],
                page_num=cfg["page_num"],
            )
            enriched_prospects = []
            for idx, prospect in enumerate(prospects, 1):
                log_event(
                    f"[{idx}/{len(prospects)}] Xử lý khách hàng: {prospect['name']}"
                )
                enriched = await extract_headline_and_draft(
                    page, prospect, cfg["value_prop"]
                )
                status = await send_connection_request(
                    page, enriched, dry_run=cfg["dry_run"]
                )
                enriched["status"] = status
                enriched_prospects.append(enriched)
                await human_delay(2.5, 4)

            save_prospects_to_sheet(enriched_prospects)

        # 2. Luồng Inbound Messaging
        if cfg.get("enable_inbox", False):
            inbox_logs = await process_unread_messages(
                page,
                brand_voice=cfg["value_prop"],
                dry_run=cfg["dry_run"],
                max_threads=3,
            )
            save_inbox_logs_to_sheet(inbox_logs)

        log_event("HOÀN TẤT TOÀN BỘ CHIẾN DỊCH! Đóng trình duyệt sau 3 giây...")
        await asyncio.sleep(3)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(execute_campaign())
