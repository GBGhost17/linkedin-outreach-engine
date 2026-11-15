from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials
from app.core.config import CREDENTIALS_FILE, SHEET_NAME
from app.core.utils import log_event

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _get_spreadsheet():
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    gc = gspread.authorize(creds)
    return gc.open(SHEET_NAME)


def get_all_leads() -> list:
    try:
        sheet = _get_spreadsheet().sheet1
        return list(reversed(sheet.get_all_records()))
    except Exception as e:
        log_event(f"[Lỗi đọc Google Sheets]: {e}")
        return []


def get_inbox_logs() -> list:
    try:
        spreadsheet = _get_spreadsheet()
        ws = spreadsheet.worksheet("Inbox_Logs")
        return list(reversed(ws.get_all_records()))
    except Exception:
        return []


def save_prospects_to_sheet(prospects: list):
    if not prospects:
        return
    try:
        sheet = _get_spreadsheet().sheet1
        existing_records = sheet.get_all_values()
        if not existing_records:
            sheet.append_row(
                ["Name", "Headline", "Profile URL", "AI Message", "Status"]
            )
            existing_urls = set()
        else:
            existing_urls = {
                row[2].strip() for row in existing_records[1:] if len(row) > 2
            }

        added = 0
        for p in prospects:
            url = p.get("profile_url", "").strip()
            if url in existing_urls:
                log_event(f"  - Bỏ qua {p['name']} (đã có sẵn trên CRM).")
                continue

            sheet.append_row(
                [
                    p.get("name", ""),
                    p.get("headline", ""),
                    url,
                    p.get("ai_message", ""),
                    p.get("status", "Pending"),
                ]
            )
            existing_urls.add(url)
            added += 1
            log_event(f"  + Đã lưu CRM: {p['name']} ({p.get('status')})")

        log_event(f"Hoàn tất đồng bộ CRM! Đã thêm mới {added} khách hàng.")
    except Exception as e:
        log_event(f"[Lỗi lưu Google Sheets]: {e}")


def save_inbox_logs_to_sheet(inbox_logs: list):
    if not inbox_logs:
        return
    try:
        spreadsheet = _get_spreadsheet()
        try:
            ws = spreadsheet.worksheet("Inbox_Logs")
        except gspread.WorksheetNotFound:
            ws = spreadsheet.add_worksheet(title="Inbox_Logs", rows="500", cols="5")
            ws.append_row(
                ["Timestamp", "Contact Name", "Incoming Message", "AI Reply", "Status"]
            )

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for item in inbox_logs:
            ws.append_row(
                [
                    now_str,
                    item.get("sender", ""),
                    item.get("incoming", ""),
                    item.get("ai_reply", ""),
                    item.get("status", ""),
                ]
            )
        log_event(
            f"Đã ghi nhận {len(inbox_logs)} hội thoại hộp thư vào tab 'Inbox_Logs'."
        )
    except Exception as e:
        log_event(f"[Lỗi lưu Inbox Logs]: {e}")
