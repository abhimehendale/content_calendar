# pages/03_Export.py
import csv
import io
import json
import streamlit as st
from sqlmodel import select as sql_select
from core.db import get_session
from core.models import ClientProfile, GeneratedSession
from core.export.sheets import (
    export_posts,
    export_posts_with_key_b64,
    is_configured,
    service_email,
)

st.set_page_config(page_title="Export", page_icon="📤", layout="wide")
st.title("📤 Export to Google Sheets")

# --- Helpers ---
def _load_clients():
    with get_session() as s:
        return s.exec(sql_select(ClientProfile).order_by(ClientProfile.name)).all()

def _list_history(client_id: str):
    with get_session() as s:
        return s.exec(
            sql_select(GeneratedSession)
            .where(GeneratedSession.client_id == client_id)
            .order_by(GeneratedSession.created_at.desc())
        ).all()

def _posts_from_history(row: GeneratedSession):
    return json.loads(row.posts_json)

# --- Client selection ---
clients = _load_clients()
if not clients:
    st.info("No clients found. Create one in the **Clients** page.")
    st.stop()
client_map = {c.name: c for c in clients}
client_name = st.selectbox("Select client", options=list(client_map.keys()), key="export_client")
client = client_map[client_name]

# --- Source selection ---
source = st.radio(
    "What do you want to export?",
    ["Current (unsaved) in editor", "Saved history"],
    horizontal=True,
)
posts_to_export = []
if source == "Current (unsaved) in editor":
    posts_to_export = st.session_state.get("posts", [])
    if not posts_to_export:
        st.warning("No posts in editor session. Go to **Ideas & Captions** and generate or load a saved session.")
else:
    hist_rows = _list_history(client.id)
    if not hist_rows:
        st.warning("No saved history entries for this client.")
    else:
        labels = [f"{h.created_at.strftime('%Y-%m-%d %H:%M')} — {h.campaign_theme}" for h in hist_rows]
        idx = st.selectbox("Pick a saved session", options=list(range(len(labels))), format_func=lambda i: labels[i], key="export_hist_pick")
        chosen = hist_rows[idx]
        posts_to_export = _posts_from_history(chosen)

st.divider()

# --- Preflight status + optional paste key ---
col_a, col_b = st.columns([0.5, 0.5])
with col_a:
    st.subheader("Status")
    if is_configured():
        email = service_email() or "(unknown)"
        st.success(f"Google Sheets is configured ✅ (service account: **{email}**)")
    else:
        st.warning("Google Sheets is **not configured**. Paste a Base64 key below or set it in `.env`.")

with col_b:
    st.subheader("Session key (optional)")
    key_b64 = st.text_area(
        "Paste Base64 service account JSON",
        help="Paste only if .env is not set. This is used for this session only.",
        height=90,
        key="paste_b64",
    )
    pasted_email = service_email(key_b64) if key_b64 else None
    if pasted_email:
        st.caption(f"Detected service account: **{pasted_email}**")

st.divider()

# --- Existing spreadsheet target (preferred to avoid quota) ---
st.subheader("Target spreadsheet (recommended)")
sheet_hint = (
    "Paste a Google Sheets URL or spreadsheet ID **that YOU own** (created in your Google account), "
    "and share it with the service account as Editor. The app will write into a monthly tab."
)
spreadsheet_url_or_key = st.text_input("Spreadsheet URL or ID", help=sheet_hint, key="target_sheet")

st.divider()

# --- Export buttons ---
disabled = not posts_to_export
c1, c2, c3 = st.columns([0.38, 0.32, 0.30])

with c1:
    if st.button("📤 Export to Google Sheets", type="primary", disabled=disabled):
        try:
            if key_b64:
                url = export_posts_with_key_b64(
                    key_b64,
                    client_name,
                    posts_to_export,
                    spreadsheet_url_or_key=spreadsheet_url_or_key or None,
                )
            else:
                url = export_posts(
                    client_name,
                    posts_to_export,
                    spreadsheet_url_or_key=spreadsheet_url_or_key or None,
                )
            st.success("Export completed successfully ✅")
            st.markdown(f"**Open spreadsheet:** {url}")
        except Exception as e:
            st.error(f"Export failed: {e}")

with c2:
    # CSV fallback
    if st.button("⬇️ Download CSV (fallback)", disabled=disabled):
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["Date", "Idea", "Caption", "Hashtags (broad)", "Hashtags (niche)", "Hashtags (trending)", "Status"])
        for p in posts_to_export:
            tags = p.get("hashtags", {}) or {}
            writer.writerow([
                "",
                p.get("idea", ""),
                p.get("caption", ""),
                " ".join("#" + t.lstrip("#") for t in tags.get("broad", [])),
                " ".join("#" + t.lstrip("#") for t in tags.get("niche", [])),
                " ".join("#" + t.lstrip("#") for t in tags.get("trending", [])),
                "draft",
            ])
        st.download_button(
            "Download CSV",
            buf.getvalue().encode("utf-8"),
            file_name=f"{client_name.replace(' ','_')}_export.csv",
            mime="text/csv",
        )

with c3:
    st.caption("Tip: Create a sheet in your account, share with the service account (Editor), paste its URL above.")
