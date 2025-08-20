# pages/02_Ideas_Captions.py
import json
from datetime import datetime
import streamlit as st
from sqlmodel import select as sql_select
from core.db import get_session
from core.models import ClientProfile, Industry, Audience, GeneratedSession
from core.generators import make_posts, make_hashtags

st.set_page_config(page_title="Ideas & Captions", page_icon="📝", layout="wide")
st.title("📝 Ideas & Captions")

# -------------- Helpers -------------- #
def _format_hashtag_block(tags_dict: dict) -> dict[str, str]:
    """Return three strings with # prefixed and space-separated."""
    def fmt(arr):
        return " ".join("#" + t.lstrip("#").lower() for t in (arr or []))
    return {
        "broad": fmt(tags_dict.get("broad")),
        "niche": fmt(tags_dict.get("niche")),
        "trending": fmt(tags_dict.get("trending")),
    }

def _load_clients():
    with get_session() as s:
        return s.exec(sql_select(ClientProfile).order_by(ClientProfile.name)).all()

def _get_taxonomy_labels(client: ClientProfile):
    with get_session() as s:
        industry = s.exec(sql_select(Industry).where(Industry.id == client.industry_id)).first()
        audience = s.exec(sql_select(Audience).where(Audience.id == client.audience_id)).first()
    return industry.name if industry else "generic", (audience.name if audience else client.target_audience_desc or "audience")

def _save_history(client_id: str, theme: str, posts: list[dict]) -> str:
    entry = GeneratedSession(client_id=client_id, campaign_theme=theme, posts_json=json.dumps(posts))
    with get_session() as s:
        s.add(entry)
        s.commit()
        return entry.id

def _list_history(client_id: str):
    with get_session() as s:
        rows = s.exec(
            sql_select(GeneratedSession)
            .where(GeneratedSession.client_id == client_id)
            .order_by(GeneratedSession.created_at.desc())
        ).all()
    return rows

def _load_history(session_id: str) -> tuple[str, list[dict]]:
    with get_session() as s:
        row = s.get(GeneratedSession, session_id)
        if not row:
            return "", []
        return row.campaign_theme, json.loads(row.posts_json)

def _clear_all_state():
    for k in ["campaign_theme", "posts", "loaded_history_id"]:
        if k in st.session_state:
            st.session_state.pop(k)
    st.rerun()

# -------------- Load clients -------------- #
clients = _load_clients()
if not clients:
    st.info("No clients yet. Go to the **Clients** page first.")
    st.stop()

client_map = {c.name: c for c in clients}
client_name = st.selectbox("Select client", options=list(client_map.keys()))
client = client_map[client_name]
industry_label, audience_label = _get_taxonomy_labels(client)

# -------------- Inputs & actions -------------- #
left, right = st.columns([0.6, 0.4])

with left:
    st.subheader("Generate")
    campaign_theme = st.text_input(
        "Campaign theme",
        value=st.session_state.get("campaign_theme", ""),
        placeholder="e.g., Wedding season offer / Monsoon safety tips",
        key="campaign_theme",
    )
    count = st.slider("Number of posts", min_value=3, max_value=12, value=8, key="post_count")

    col_g1, col_g2 = st.columns([0.5, 0.5])
    if col_g1.button("🚀 Generate ideas & captions", type="primary", key="generate_btn"):
        if not campaign_theme.strip():
            st.warning("Please enter a campaign theme.")
            st.stop()
        posts = make_posts(
            industry=industry_label,
            brand_voice=client.brand_voice or "casual",
            target_audience=audience_label,
            theme=campaign_theme.strip(),
            count=count,
        )
        st.session_state["posts"] = posts
        st.session_state["loaded_history_id"] = None

    if col_g2.button("🧼 Clear", key="clear_btn"):
        _clear_all_state()

with right:
    st.subheader("History")

    # Always show a Save button (enabled only if there is content to save)
    posts_now = st.session_state.get("posts", [])
    if st.button("💾 Save current as new entry", key="save_as_new_btn", disabled=not posts_now):
        sid = _save_history(client.id, st.session_state.get("campaign_theme", "(no theme)"), posts_now)
        st.success("Saved current generation to history ✅")

    history_rows = _list_history(client.id)
    if not history_rows:
        st.caption("No saved history yet for this client.")
    else:
        options = [f"{h.created_at.strftime('%Y-%m-%d %H:%M')} — {h.campaign_theme}" for h in history_rows]
        idx = st.selectbox(
            "Saved sessions",
            options=list(range(len(options))),
            format_func=lambda i: options[i],
            key="history_select",
        )
        hist = history_rows[idx]
        c1, c2 = st.columns(2)
        if c1.button("📥 Load into editor", key="load_hist_btn"):
            theme, posts = _load_history(hist.id)
            st.session_state["campaign_theme"] = theme
            st.session_state["posts"] = posts
            st.session_state["loaded_history_id"] = hist.id
            st.success("Loaded saved session.")
            st.rerun()
        if c2.button("📝 Update loaded session", key="update_hist_btn", disabled=not st.session_state.get("loaded_history_id")):
            # Only updates the currently-loaded history entry (if any)
            with get_session() as s:
                row = s.get(GeneratedSession, st.session_state.get("loaded_history_id"))
                if row:
                    row.campaign_theme = st.session_state.get("campaign_theme", row.campaign_theme)
                    row.posts_json = json.dumps(st.session_state.get("posts", []))
                    s.add(row)
                    s.commit()
                    st.success("Updated the loaded history entry ✅")

# -------------- Posts display -------------- #
posts = st.session_state.get("posts", [])

if posts:
    st.subheader("Generated posts")
    for i, p in enumerate(posts):
        with st.expander(f"Post {i+1}: {p.get('idea','')[:64]}"):
            st.write("**Idea**:", p.get("idea", ""))
            st.write("**Caption**:")
            st.write(p.get("caption", ""))

            # Hashtag generation
            hc1, hc2 = st.columns(2)
            if hc1.button(f"Generate hashtags #{i+1}", key=f"hashtags_{i}"):
                tags = make_hashtags(
                    caption=p.get("caption", ""),
                    industry=industry_label,
                )
                p["hashtags"] = tags
                st.session_state["posts"][i] = p
                st.rerun()

            if p.get("hashtags"):
                st.write("**Hashtags** (copy-ready)")
                formatted = _format_hashtag_block(p["hashtags"])
                st.text_area("Broad", value=formatted["broad"], height=70, key=f"broad_{i}")
                st.text_area("Niche", value=formatted["niche"], height=90, key=f"niche_{i}")
                st.text_area("Trending", value=formatted["trending"], height=70, key=f"trending_{i}")
