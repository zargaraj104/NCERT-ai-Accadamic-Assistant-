import streamlit as st
import json
import uuid
import io
from datetime import datetime
from google import genai
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="NCERT AI Academic Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 NCERT AI Academic Assistant")

st.write(
    "Your intelligent AI-powered NCERT "
    "Question Paper Generator."
)

MODEL_NAME = "gemini-3.8-flash"

# =====================================
# CHAPTER DATABASE
# =====================================

try:
    with open("chapters.json", "r", encoding="utf-8") as f:
        NCERT_CHAPTERS = json.load(f)

except Exception:
    NCERT_CHAPTERS = {}

# =====================================
# SUBJECTS
# =====================================

DEFAULT_SUBJECTS = [
    "English",
    "Hindi",
    "Mathematics",
    "Science",
    "Social Science",
    "Urdu",
    "Sanskrit"
]


def get_subjects(class_name):

    data = NCERT_CHAPTERS.get(str(class_name), {})

    if data:
        return list(data.keys())

    return DEFAULT_SUBJECTS


# =====================================
# SESSION HISTORY
# =====================================

if "paper_history" not in st.session_state:
    st.session_state.paper_history = []


# =====================================
# PDF GENERATOR
# =====================================

def create_pdf(content):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    body_style = styles["BodyText"]

    story = []

    title = Paragraph(
        "NCERT AI QUESTION PAPER",
        title_style
    )

    story.append(title)
    story.append(Spacer(1, 20))

    for line in content.split("\n"):

        safe_line = (
            line.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        if safe_line.strip():

            story.append(
                Paragraph(safe_line, body_style)
            )

            story.append(Spacer(1, 7))

        else:
            story.append(Spacer(1, 5))

    doc.build(story)

    buffer.seek(0)

    return buffer


# =====================================
# SIDEBAR SETTINGS
# =====================================

st.sidebar.header("⚙️ Settings")

saved_key = ""

try:
    saved_key = st.secrets.get(
        "GEMINI_API_KEY", ""
    )
except Exception:
    pass

api_key = st.sidebar.text_input(
    "Gemini API Key",
    value=saved_key,
    type="password"
)

st.sidebar.caption(
    "Your API key is used to connect with Google Gemini."
)

# =====================================
# PAPER SETTINGS
# =====================================

st.subheader("📝 Create Question Paper")

col1, col2 = st.columns(2)

with col1:

    class_name = st.selectbox(
        "Select Class",
        ["6", "7", "8", "9", "10", "11", "12"]
    )

    subject_list = get_subjects(class_name)

    subject = st.selectbox(
        "Select Subject",
        subject_list
    )

with col2:

    paper_type = st.selectbox(
        "Question Paper Type",
        [
            "Mixed",
            "MCQ",
            "Short Answer",
            "Long Answer"
        ]
    )

    number_of_questions = st.number_input(
        "Number of Questions",
        min_value=1,
        max_value=100,
        value=20
    )

# =====================================
# CHAPTER SELECTION
# =====================================

class_data = NCERT_CHAPTERS.get(
    str(class_name), {}
)

chapters = class_data.get(subject, [])

if chapters:

    selected_chapters = st.multiselect(
        "Select Chapters",
        chapters
    )

else:

    selected_chapters = []

    st.info(
        "Chapter list is not available in the local database. "
        "Enter the chapter name manually below."
    )


manual_chapter = st.text_input(
    "Enter Chapter Name"
)

chapter_content = st.text_area(
    "Paste Chapter Content (Optional)",
    height=150
)

# =====================================
# GENERATE QUESTION PAPER
# =====================================

if st.button(
    "🚀 Generate Fresh Question Paper",
    use_container_width=True
):

    if not api_key.strip():

        st.error(
            "Please enter your Gemini API Key."
        )

        st.stop()

    if (
        not selected_chapters
        and not manual_chapter.strip()
        and not chapter_content.strip()
    ):

        st.warning(
            "Please select a chapter or enter chapter content."
        )

        st.stop()

    chapter_names = ", ".join(selected_chapters)

    if manual_chapter.strip():

        if chapter_names:
            chapter_names += ", "

        chapter_names += manual_chapter.strip()

    if not chapter_names:
        chapter_names = "Based on supplied chapter content"

    request_id = str(uuid.uuid4())

    previous_questions = ""

    for old_paper in st.session_state.paper_history[-2:]:

        previous_questions += (
            "\nPrevious questions to avoid repeating:\n"
            + old_paper["content"][:2000]
        )

    prompt = f"""
You are an expert NCERT examination paper setter.

Create a completely fresh school examination paper.

CLASS: {class_name}
SUBJECT: {subject}
CHAPTERS: {chapter_names}
PAPER TYPE: {paper_type}
NUMBER OF QUESTIONS: {number_of_questions}

CHAPTER CONTENT:

{chapter_content}

IMPORTANT INSTRUCTIONS:

1. Generate exactly {number_of_questions} questions.
2. Follow NCERT class-level standards.
3. Generate original questions.
4. Avoid repeating previous questions.
5. Include marks for every question.
6. Include answers and explanations.
7. MCQs must have four options.
8. Clearly identify correct MCQ answers.
9. Include suitable model answers.
10. Use proper examination formatting.
11. Number all questions correctly.
12. Do not invent NCERT chapter-specific facts.
13. Base questions on the supplied chapter content
    whenever it is provided.

{previous_questions}

Generate the question paper now.
"""

    try:

        with st.spinner(
            "🤖 Gemini AI is preparing your question paper..."
        ):

            client = genai.Client(
                api_key=api_key.strip()
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            paper_content = response.text

        if not paper_content:

            st.error(
                "Gemini returned an empty response."
            )

            st.stop()

        paper_record = {

            "id": request_id,

            "class": class_name,

            "subject": subject,

            "chapter": chapter_names,

            "date": datetime.now().strftime(
                "%d-%m-%Y %I:%M %p"
            ),

            "content": paper_content
        }

        st.session_state.paper_history.append(
            paper_record
        )

        st.success(
            "🎉 Question Paper Generated Successfully!"
        )

        st.markdown("---")

        st.subheader(
            "📄 Your Generated Question Paper"
        )

        st.markdown(paper_content)

        # TXT DOWNLOAD

        st.download_button(
            "⬇️ Download TXT",
            data=paper_content,
            file_name=f"Class_{class_name}_Question_Paper.txt",
            mime="text/plain",
            use_container_width=True
        )

        # PDF DOWNLOAD

        pdf_file = create_pdf(paper_content)

        st.download_button(
            "📕 Download PDF",
            data=pdf_file,
            file_name=f"Class_{class_name}_Question_Paper.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as e:

        st.error(
            "❌ Question Paper Generation Failed!"
        )

        error_message = str(e)

        if "429" in error_message:

            st.warning(
                "Gemini API quota or rate limit reached."
            )

        elif "API_KEY_INVALID" in error_message:

            st.warning(
                "Your Gemini API key is invalid."
            )

        elif "404" in error_message:

            st.warning(
                "The selected Gemini model was not found "
                "or is unavailable to your API project."
            )

        st.code(error_message)

# =====================================
# PAPER HISTORY
# =====================================

st.markdown("---")

st.subheader(
    "📚 Previously Generated Papers"
)

if st.session_state.paper_history:

    for index, paper in enumerate(
        reversed(st.session_state.paper_history)
    ):

        with st.expander(
            f"Class {paper['class']} | "
            f"{paper['subject']} | {paper['date']}"
        ):

            st.write(
                "**Chapters:**",
                paper["chapter"]
            )

            st.markdown(
                paper["content"]
            )

            st.download_button(
                "⬇️ Download Paper",
                data=paper["content"],
                file_name=f"Saved_Paper_{index + 1}.txt",
                mime="text/plain",
                key=f"download_{paper['id']}"
            )

else:

    st.info(
        "No question papers generated yet."
    )

# =====================================
# FOOTER
# =====================================

st.markdown("---")

st.caption(
    "📚 NCERT AI Academic Assistant | "
    "Powered by Google Gemini"
)
