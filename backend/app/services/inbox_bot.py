import asyncio
from app.core.utils import human_delay, safe_goto, log_event
from app.services.ai_service import generate_inbox_reply


async def process_unread_messages(
    page, brand_voice: str, dry_run: bool = True, max_threads: int = 3
) -> list:
    log_event("--- QUÉT HỘP THƯ ĐẾN (INBOUND MESSAGING) ---")
    await safe_goto(page, "https://www.linkedin.com/messaging/")
    await human_delay(3, 5)

    unread_filter = page.locator('button:has-text("Unread")').first
    if await unread_filter.count() > 0:
        await unread_filter.click()
        await human_delay(2, 3)

    threads = await page.locator("li.msg-conversation-listitem").all()
    if not threads:
        log_event("Không có tin nhắn mới chưa đọc.")
        return []

    inbox_logs = []
    for thread in threads[:max_threads]:
        try:
            await thread.click()
            await human_delay(2, 3)

            name_el = page.locator(
                "h2.msg-entity-lockup__entity-title, .msg-thread__link-to-profile"
            ).first
            sender_name = (
                (await name_el.inner_text()).strip()
                if await name_el.count() > 0
                else "LinkedIn Contact"
            )

            messages = await page.locator("p.msg-s-event-listitem__body").all()
            if not messages:
                continue
            incoming_text = (await messages[-1].inner_text()).strip()

            log_event(f"  -> Tin nhắn mới từ [{sender_name}]: {incoming_text[:60]}...")
            ai_reply = generate_inbox_reply(sender_name, incoming_text, brand_voice)
            log_event(f"     [AI Trả lời]: {ai_reply}")

            chat_box = page.locator(
                'div.msg-form__contenteditable[role="textbox"]'
            ).first
            status = "Drafted Only"

            if await chat_box.count() > 0:
                await chat_box.click()
                await chat_box.fill(ai_reply)
                await human_delay(1.5, 2.5)

                if dry_run:
                    log_event(
                        f"     [DRY-RUN INBOX] Đã điền sẵn câu trả lời cho {sender_name} (KHÔNG bấm Send)."
                    )
                    await asyncio.sleep(2)
                    await chat_box.fill("")
                    status = "Dry-Run Drafted"
                else:
                    send_btn = page.locator("button.msg-form__send-button").first
                    if await send_btn.count() > 0 and await send_btn.is_enabled():
                        await send_btn.click()
                        log_event(
                            f"     [THÀNH CÔNG] Đã gửi trả lời cho {sender_name}!"
                        )
                        status = "Replied Live"

            inbox_logs.append(
                {
                    "sender": sender_name,
                    "incoming": incoming_text,
                    "ai_reply": ai_reply,
                    "status": status,
                }
            )
            await human_delay(2, 4)
        except Exception as e:
            log_event(f"     [Lỗi Inbox]: {e}")
            continue

    return inbox_logs
