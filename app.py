import streamlit as st
from core.db import init_db
from core.seed import seed_taxonomies


st.set_page_config(page_title="SMM Tool", page_icon="📣", layout="wide")


# Initialize DB and seed taxonomies on app start
init_db()
seed_taxonomies()


st.title("📣 Social Media Management Tool — Phase 1")
st.write(
"Use the left sidebar to navigate: Clients → Ideas & Captions → Export.\n"
)


st.info(
"This is the home page. Go to **Clients** to create a profile, then **Ideas & Captions** to generate content."
)