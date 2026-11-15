import asyncio
import urllib.parse
from app.core.utils import human_delay, safe_goto, log_event
from app.services.ai_service import generate_connection_note


async def search_prospects(
    page, keyword: str, max_results: int = 3, page_num: int = 1
) -> list:
    log_event(f"--- TÌM KIẾM KHÁCH HÀNG: '{keyword}' (Trang {page_num}) ---")
    encoded_kw = urllib.parse.quote(keyword)
    search_url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_kw}&page={page_num}"

    await safe_goto(page, search_url)
    await human_delay(3, 5)
    await page.mouse.wheel(0, 600)
    await human_delay(2, 3)

    prospects = []
    seen_urls = set()
    profile_links = await page.locator('a[href*="/in/"]').all()

    for link in profile_links:
        if len(prospects) >= max_results:
            break
        href = await link.get_attribute("href")
        if not href:
            continue

        clean_url = href.split("?")[0]
        if not clean_url.startswith("http"):
            clean_url = "https://www.linkedin.com" + clean_url

        if clean_url in seen_urls or "/in/me" in clean_url:
            continue

        raw_text = (await link.inner_text()).strip()
        if not raw_text:
            continue

        name = raw_text.split("\n")[0].split("•")[0].strip()
        if not name or "Status is" in name or len(name) < 2:
            continue

        seen_urls.add(clean_url)
        prospects.append({"name": name, "profile_url": clean_url})

    log_event(f"Tìm thấy {len(prospects)} khách hàng tiềm năng.")
    return prospects


async def extract_headline_and_draft(page, prospect: dict, brand_voice: str) -> dict:
    log_event(f"  -> Đang phân tích profile: {prospect['name']}...")
    await safe_goto(page, prospect["profile_url"])
    await human_delay(3, 5)

    headline = "Professional on LinkedIn"
    try:
        # Ưu tiên 1: Lấy chức danh từ thẻ mô tả ngay dưới tên (h1) trong khu vực đầu trang
        top_section = page.locator("main section").first
        headline_candidates = await top_section.locator("div.text-body-medium, p").all()
        for el in headline_candidates:
            txt = (await el.inner_text()).strip()
            if (
                txt
                and prospect["name"].lower() not in txt.lower()
                and 5 <= len(txt) <= 180
            ):
                headline = txt.split("\n")[0].strip()
                break

        # Ưu tiên 2: Thử tách từ tiêu đề trang nếu có dấu '-'
        if headline == "Professional on LinkedIn":
            page_title = await page.title()
            if " - " in page_title:
                parts = page_title.split(" - ")
                if len(parts) >= 2:
                    candidate = parts[1].replace("| LinkedIn", "").strip()
                    if candidate and candidate.lower() != "linkedin":
                        headline = candidate
    except Exception:
        pass

    log_event(f"     [Headline]: {headline}")
    ai_msg = generate_connection_note(prospect["name"], headline, brand_voice)
    log_event(f"     [AI Note]: {ai_msg}")

    prospect["headline"] = headline
    prospect["ai_message"] = ai_msg
    return prospect


async def _close_active_modal(page):
    """Đóng an toàn hộp thoại popup đang hiển thị trên màn hình."""
    try:
        modal_close = page.locator(
            'div[role="dialog"] button[aria-label="Dismiss"]'
        ).first
        if await modal_close.count() > 0 and await modal_close.is_visible():
            await modal_close.click(timeout=3000)
            return
        await page.keyboard.press("Escape")
    except Exception:
        pass


async def send_connection_request(page, prospect: dict, dry_run: bool = True) -> str:
    log_event(f"  -> Thao tác Connect với: {prospect['name']}...")
    try:
        top_section = page.locator("main section").first
        connect_btn = top_section.locator('button:has-text("Connect")').first

        if await connect_btn.count() == 0:
            more_btn = top_section.locator(
                'button[aria-label*="More actions"], button:has-text("More")'
            ).first
            if await more_btn.count() > 0:
                await more_btn.click()
                await human_delay(1, 2)
                connect_btn = top_section.locator(
                    'div[role="button"]:has-text("Connect"), span:has-text("Connect")'
                ).first

        if await connect_btn.count() == 0:
            log_event("     [Bỏ qua] Không tìm thấy nút Connect công khai.")
            return "Skipped (No Connect)"

        # Nếu ở chế độ Dry-Run mà LinkedIn không mở popup (tức là bấm Connect sẽ gửi thẳng luôn),
        # kiểm tra trước xem có hộp thoại modal nào mở ra sau khi click không.
        await connect_btn.click()
        await human_delay(1.5, 2.5)

        dialog = page.locator('div[role="dialog"]').first
        if await dialog.count() == 0 or not await dialog.is_visible():
            log_event(
                f"     [THÀNH CÔNG] LinkedIn đã gửi trực tiếp lời mời kết nối tới {prospect['name']}!"
            )
            return "Sent (Direct)"

        add_note_btn = dialog.locator(
            'button[aria-label="Add a note"], button:has-text("Add a note")'
        ).first

        if await add_note_btn.count() > 0 and await add_note_btn.is_enabled():
            await add_note_btn.click()
            await human_delay(1, 2)

            note_box = dialog.locator(
                'textarea[name="message"], textarea#custom-message'
            ).first
            await note_box.fill(prospect["ai_message"])
            await human_delay(2, 3)

            if dry_run:
                log_event(
                    "     [DRY-RUN] Đã điền sẵn lời nhắn AI lên popup! (Dừng trước nút Send)."
                )
                await asyncio.sleep(2)
                await _close_active_modal(page)
                return "Dry-Run Ready"
            else:
                send_btn = dialog.locator(
                    'button[aria-label="Send invitation"], button:has-text("Send")'
                ).first
                await send_btn.click()
                log_event(
                    f"     [THÀNH CÔNG] Đã gửi lời mời kết nối tới {prospect['name']}!"
                )
                return "Sent"
        else:
            # Fallback khi hết lượt "Add a note" của tài khoản Free: tìm nút "Send without a note"
            send_no_note_btn = dialog.locator(
                'button[aria-label="Send without a note"], button:has-text("Send without a note")'
            ).first

            if await send_no_note_btn.count() > 0:
                if dry_run:
                    log_event(
                        "     [DRY-RUN] Sẵn sàng gửi kết nối (Không kèm ghi chú - Hết quota Note)."
                    )
                    await asyncio.sleep(1.5)
                    await _close_active_modal(page)
                    return "Dry-Run (No Note)"
                else:
                    await send_no_note_btn.click()
                    log_event(
                        f"     [THÀNH CÔNG] Đã gửi lời mời kết nối (không ghi chú) tới {prospect['name']}!"
                    )
                    return "Sent (No Note)"

            await _close_active_modal(page)
            return "No Note Option"
    except Exception as e:
        log_event(f"     [Lỗi Connect]: {str(e).splitlines()[0]}")
        await _close_active_modal(page)
        return "Error"
