import streamlit as st
from groq import Groq
from PyPDF2 import PdfReader
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Groq Client
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("API key not found in .env file")
    st.stop()

client = Groq(api_key=api_key)

def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""

    for page in reader.pages:
        content = page.extract_text()

        if content:
            text += content

    return text

def get_summary(text, length, is_bullet):
    format_type = "bullet points" if is_bullet else "a paragraph"

    prompt = f"""
    Summarize the following text in {length} length using {format_type}:

    {text}
    """

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.5
    )

    return completion.choices[0].message.content

# Streamlit UI
st.set_page_config(
    page_title="AI Summarizer",
    page_icon="📄"
)

st.title("📄 AI Text & PDF Summarizer")

# Sidebar
st.sidebar.header("Summarization Settings")

summary_length = st.sidebar.select_slider(
    "Length",
    options=["Short", "Medium", "Detailed"]
)

bullet_points = st.sidebar.checkbox(
    "Use Bullet Points",
    value=True
)

# Tabs
tab1, tab2 = st.tabs(["Text Input", "PDF Upload"])

with tab1:
    user_text = st.text_area(
        "Enter your text:",
        height=200
    )

with tab2:
    uploaded_pdf = st.file_uploader(
        "Upload a PDF",
        type="pdf"
    )

# Generate Summary
if st.button("Generate Summary"):

    final_text = ""

    if uploaded_pdf:
        final_text = extract_text_from_pdf(uploaded_pdf)

    elif user_text:
        final_text = user_text

    if final_text:

        with st.spinner("Writing summary..."):

            result = get_summary(
                final_text,
                summary_length,
                bullet_points
            )

            st.success("Done!")

            st.markdown("### Summary")

            st.write(result)

    else:
        st.warning("Please provide some input first.")