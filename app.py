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
        return None
    return genai.Client(api_key=key)


class NoticeData(BaseModel):
    title: str = Field(description="Short notice title")
    category: str = Field(description="Category such as Exam, Event, Placement, Fee, General")
    summary: str = Field(description="Clear short summary")
    department: str = Field(description="Departments mentioned, or All")
    year: str = Field(description="Academic year mentioned, or All")
    deadline: str = Field(description="Registration or submission deadline in YYYY-MM-DD, otherwise empty")
    event_date: str = Field(description="Event date in YYYY-MM-DD, otherwise empty")
    eligibility: str = Field(description="Who is eligible")
    required_actions: List[str] = Field(description="Action items students must complete")
    importance: str = Field(description="Exactly High, Normal, or Low")


def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()


def analyze_notice(text):
    client = get_gemini_client()
    if client is None:
        raise ValueError("Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Settings → Secrets.")

    prompt = f"""
You are NoticeMind, a college notice intelligence assistant.
Read the notice and extract the requested fields accurately.
Never invent details. If a date is absent or unclear, return an empty string.
Use YYYY-MM-DD for dates when the year/month/day are clear.
