import asyncio
import random
from datetime import datetime
from app.core.config import LOG_FILE


def log_event(message: str):
    """In ra terminal và ghi vào file log để Frontend đọc theo thời gian thực."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def clear_logs():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("")


async def human_delay(min_sec: float = 2.0, max_sec: float = 4.5):
    """Tạo độ trễ ngẫu nhiên giống thao tác người dùng thật."""
    await asyncio.sleep(random.uniform(min_sec, max_sec))


async def safe_goto(page, url: str, retries: int = 4):
    """Truy cập URL ổn định cao, chống ERR_CONNECTION_CLOSED từ CDN LinkedIn."""
    for attempt in range(1, retries + 1):
        try:
            # Dùng wait_until="commit" để tránh kẹt bởi các script tracking nền của LinkedIn
            await page.goto(url, wait_until="commit", timeout=20000)
            await page.wait_for_load_state("domcontentloaded", timeout=15000)
            return True
        except Exception as e:
            err_msg = str(e).splitlines()[0]
            # Nếu trang thực chất đã điều hướng sang đúng URL LinkedIn thì bỏ qua lỗi timeout tài nguyên phụ
            if (
                "linkedin.com" in page.url
                and url.split("?")[0] in page.url
                and "Timeout" in err_msg
            ):
                return True

            log_event(
                f"[Cảnh báo] Kết nối chưa ổn định tới {url} (Lần {attempt}/{retries}) -> Đang thử lại..."
            )
            if attempt < retries:
                await asyncio.sleep(1.5 * attempt)
            else:
                raise e
