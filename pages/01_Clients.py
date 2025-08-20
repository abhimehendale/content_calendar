# pages/01_Clients.py
import streamlit as st
from sqlmodel import select
from core.db import get_session
from core.models import ClientProfile, Industry, Audience

st.set_page_config(page_title="Clients", page_icon="👥", layout="wide")
st.title("👥 Clients")

ADD_NEW = "➕ Add new…"


# ---------- Helpers ----------
def _list_names(rows):
    return [r.name for r in rows]


def taxonomy_selector(label: str, model, key_prefix: str) -> str:
    """
    Dropdown backed by a taxonomy table (Industry/Audience) with an 'Add new…' flow.
    Returns the selected existing value (or '➕ Add new…' if still in add flow).
    """
    with get_session() as s:
        rows = s.exec(select(model).where(model.is_active == True).order_by(model.name)).all()

    options = _list_names(rows) + [ADD_NEW]
    choice = st.selectbox(label, options=options, key=f"{key_prefix}_select")

    # Always define new_val to avoid UnboundLocalError
    new_val = ""

    if choice == ADD_NEW:
        new_val = st.text_input(f"New {label.lower()}", key=f"{key_prefix}_new")
        if st.button(f"Save {label.lower()}", key=f"{key_prefix}_save") and new_val.strip():
            with get_session() as s:
                exists = s.exec(select(model).where(model.name == new_val.strip())).first()
                if exists:
                    st.info(f'{label} “{new_val}” already exists.')
                else:
                    s.add(model(name=new_val.strip()))
                    s.commit()
                    st.success(f'{label} “{new_val}” added.')
            st.rerun()  # refresh the select with the new option

    return choice


def client_name_selector() -> tuple[str, str]:
    """
    Returns a tuple: (mode, value)
    - ("__new__", new_name)  when adding a new client
    - ("__existing__", name) when selecting an existing client
    """
    with get_session() as s:
        names = _list_names(s.exec(select(ClientProfile).order_by(ClientProfile.name)).all())

    choice = st.selectbox("Client name", options=names + [ADD_NEW], key="client_select")

    if choice == ADD_NEW:
        new_name = st.text_input("Enter new client name", key="client_new")
        return "__new__", new_name
    return "__existing__", choice


def resolve_taxonomy_id(name: str, model):
    """Return the ID for a taxonomy row given its name."""
    if not name or name == ADD_NEW:
        return None
    with get_session() as s:
        row = s.exec(select(model).where(model.name == name)).first()
        return row.id if row else None


def upsert_client(name_mode: str, name_value: str, industry_name: str, audience_name: str,
                  brand_voice: str, notes: str | None):
    """Create or update a client; returns the client id or None on failure."""
    if name_mode == "__new__":
        if not name_value or not name_value.strip():
            st.warning("Please enter a new client name.")
            return None

    with get_session() as s:
        if name_mode == "__existing__":
            client = s.exec(select(ClientProfile).where(ClientProfile.name == name_value)).first()
            if not client:
                st.error("Selected client not found.")
                return None
        else:
            # check duplicate
            dup = s.exec(select(ClientProfile).where(ClientProfile.name == name_value.strip())).first()
            if dup:
                st.warning("Client with this name already exists. Select it from the dropdown.")
                return dup.id
            client = ClientProfile(name=name_value.strip())

        client.industry_id = resolve_taxonomy_id(industry_name, Industry)
        client.audience_id = resolve_taxonomy_id(audience_name, Audience)
        client.brand_voice = brand_voice
        client.target_audience_desc = notes or None

        s.add(client)
        s.commit()
        st.success("Client saved.")
        return client.id


# ---------- UI ----------
left, right = st.columns([0.6, 0.4])

with left:
    st.subheader("Create or update a client")

    name_mode, name_value = client_name_selector()

    industry_name = taxonomy_selector("Industry", Industry, key_prefix="industry")
    audience_name = taxonomy_selector("Target Audience", Audience, key_prefix="audience")

    brand_voice = st.selectbox(
        "Brand voice",
        ["formal", "casual", "witty", "luxury", "playful", "authoritative"],
        key="brand_voice",
    )
    notes = st.text_area("Audience notes (optional)", key="audience_notes")

    if st.button("💾 Save client", type="primary", key="save_client_btn"):
        cid = upsert_client(
            name_mode=name_mode,
            name_value=name_value,
            industry_name=industry_name,
            audience_name=audience_name,
            brand_voice=brand_voice,
            notes=notes,
        )
        if cid:
            st.session_state["current_client_id"] = cid

with right:
    st.subheader("Tip")
    st.info(
        "Use **➕ Add new…** in Industry/Target Audience to add reusable values. "
        "After saving, the dropdown refreshes automatically."
    )

    # Optional: show current client id
    if "current_client_id" in st.session_state:
        st.caption(f"Current client id: `{st.session_state['current_client_id']}`")
