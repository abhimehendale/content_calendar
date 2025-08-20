# core/export/sheets.py
import base64
import datetime as dt
import json
import re
from typing import List, Dict, Optional

import gspread
from google.oauth2.service_account import Credentials

from ..config import settings

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

def _creds_from_b64(b64: str) -> Credentials:
    data = base64.b64decode(b64)
    info = json.loads(data)
    return Credentials.from_service_account_info(info, scopes=SCOPES)

def _client(b64_override: Optional[str] = None):
    b64 = b64_override or settings.GOOGLE_SERVICE_ACCOUNT_JSON_B64
    if not b64:
        raise RuntimeError(
            "Google service account not configured. "
            "Set GOOGLE_SERVICE_ACCOUNT_JSON_B64 in .env or provide a Base64 key at runtime."
        )
    creds = _creds_from_b64(b64)
    return gspread.authorize(creds)

def is_configured() -> bool:
    return bool(settings.GOOGLE_SERVICE_ACCOUNT_JSON_B64)

def service_email(b64_override: Optional[str] = None) -> Optional[str]:
    try:
        b64 = b64_override or settings.GOOGLE_SERVICE_ACCOUNT_JSON_B64
        if not b64:
            return None
        info = json.loads(base64.b64decode(b64))
        return info.get("client_email")
    except Exception:
        return None

# ---- Spreadsheet helpers ----
_KEY_RE = re.compile(r"/spreadsheets/d/([A-Za-z0-9-_]+)")

def parse_spreadsheet_key(url_or_key: str) -> str:
    """Accept a full Sheets URL or a bare spreadsheet key and return the key."""
    url_or_key = (url_or_key or "").strip()
    if not url_or_key:
        return ""
    m = _KEY_RE.search(url_or_key)
    return m.group(1) if m else url_or_key  # if user pasted a key already

def _open_or_create(gc, client_name: str, spreadsheet_key: str | None):
    """Open an existing spreadsheet by key if provided, else open/create by title."""
    if spreadsheet_key:
        return gc.open_by_key(spreadsheet_key)
    # Fallback: open or create by title (owned by service account — may hit quota)
    title = f"{client_name} – Content"
    try:
        return next((s for s in gc.openall() if s.title == title))
    except StopIteration:
        return gc.create(title)

def _get_or_create_tab(sh, client_name: str, month: dt.date | None):
    month = month or dt.date.today().replace(day=1)
    tab_name = f"{client_name}_{month.strftime('%Y_%m')}"
    try:
        ws = sh.worksheet(tab_name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=tab_name, rows=500, cols=12)
        ws.append_row(
            [
                "Date",
                "Idea",
                "Caption",
                "Hashtags (broad)",
                "Hashtags (niche)",
                "Hashtags (trending)",
                "Status",
            ]
        )
    return ws

def _write_rows(ws, posts: List[Dict]):
    today = dt.date.today().isoformat()
    for p in posts:
        tags = (p.get("hashtags", {}) or {})
        ws.append_row(
            [
                today,
                p.get("idea", ""),
                p.get("caption", ""),
                ", ".join(tags.get("broad", [])),
                ", ".join(tags.get("niche", [])),
                ", ".join(tags.get("trending", [])),
                "draft",
            ]
        )

def export_posts(
    client_name: str,
    posts: List[Dict],
    month: dt.date | None = None,
    spreadsheet_url_or_key: str | None = None,
) -> str:
    """Export using env key; if spreadsheet_url_or_key is provided, write into that sheet."""
    gc = _client()
    key = parse_spreadsheet_key(spreadsheet_url_or_key or "")
    sh = _open_or_create(gc, client_name, key or None)
    ws = _get_or_create_tab(sh, client_name, month)
    _write_rows(ws, posts)
    return sh.url

def export_posts_with_key_b64(
    key_b64: str,
    client_name: str,
    posts: List[Dict],
    month: dt.date | None = None,
    spreadsheet_url_or_key: str | None = None,
) -> str:
    """Export using a provided Base64 key (session-only)."""
    gc = _client(b64_override=key_b64)
    key = parse_spreadsheet_key(spreadsheet_url_or_key or "")
    sh = _open_or_create(gc, client_name, key or None)
    ws = _get_or_create_tab(sh, client_name, month)
    _write_rows(ws, posts)
    return sh.url
