import os
import json
import sqlite3
from datetime import date
from typing import List

import streamlit as st
from google import genai
from pydantic import BaseModel, Field
from pypdf import PdfReader


# ============================================================
# NOTICE MIND - SINGLE FILE STREAMLIT APPLICATION
# Required Streamlit Secret:
# GEMINI_API_KEY = "your-key"
# ============================================================

st.set_page_config(
    page_title="NoticeMind | College Notice Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_NAME = "noticemind.db"
MODEL_NAME = "gemini-3.8-flash"


# ------------------------- GEMINI ----------------------------

def get_api_key():
    """Read the key from Streamlit Cloud Secrets or local environment."""
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("GEMINI_API_KEY", "")


def get_gemini_client():
    key = get_api_key()
    if not key:
