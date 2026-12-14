import streamlit as st
import json
import random
import uuid
from datetime import datetime
from google import genai

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="NCERT AI Academic Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 NCERT AI Academic Assistant")
st.write("Generate fresh question papers for your students with AI.")

# ---------------------------------
# SETTINGS
# ---------------------------------

MODEL_NAME = "gemini-3.8-flash"

# ---------------------------------
# LOAD CHAPTER DATABASE
# ---------------------------------

try:
    with open("chapters.json", "r", encoding="utf-8") as file:
        NCERT_CHAPTERS = json.load(file)
except Exception:
    NCERT_CHAPTERS = {}

# ---------------------------------
# SUBJECTS
# ---------------------------------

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
    class_data = NCERT_CHAPTERS.get(str(class_name), {})

    if class_data:
        return list(class_data.keys())

    return DEFAULT_SUBJECTS


# ---------------------------------
# GET CHAPTERS
# ---------------------------------

@st.cache_data(ttl=86400)
def get_chapters(class_name, subject, api_key):

    class_data = NCERT_CHAPTERS.get(str(class_name), {})

    # Use local JSON for Classes 6 and 7
    if subject in class_data:
        return class_data[subject]

    # Use Gemini for other classes
    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
        Give the chapter names of NCERT Class {class_name}
        Subject: {subject}

        Return only a valid JSON array of chapter names.
        Do not include explanations or markdown.
        """

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        chapters = json.loads(response.text)

        if isinstance(chapters, list):
            return chapters

        return []

    except Exception:
        return []


# ---------------------------------
# SESSION HISTORY
# ---------------------------------

if "paper_history" not in st.session_state:
    st.session_state.paper_history = []


# ---------------------------------
# API KEY
# ---------------------------------

st.sidebar.header("⚙️ Settings")

api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password",
    help="Enter your Google Gemini API key."
)

# ---------------------------------
# PAPER SETTINGS
# ---------------------------------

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

# ---------------------------------
# CHAPTER SELECTION
# ---------------------------------

chapters = get_chapters(
    class_name,
    subject,
    api_key
)

if chapters:
    selected_chapters = st.multiselect(
        "Select Chapters",
        chapters
    )
else:
    selected_chapters = []

manual_chapter = st.text_input(
    "Or enter chapter name manually (optional)"
)

# ---------------------------------
# EXTRA CONTENT
# ---------------------------------

chapter_content = st.text_area(
    "Paste chapter content (optional)",
    height=150,
    placeholder="Paste NCERT chapter content here..."
)

# ---------------------------------
# GENERATE PAPER
# ---------------------------------

if st.button("🚀 Generate Fresh Question Paper", use_container_width=True):

    if not api_key:
        st.error("Please enter your Gemini API Key in Settings.")
        st.stop()

    if not selected_chapters and not manual_chapter.strip() and not chapter_content.strip():
        st.warning("Please select a chapter or enter chapter content.")
        st.stop()

    if selected_chapters:
        chapter_names = ", ".join(selected_chapters)
    else:
        chapter_names = manual_chapter.strip()

    if manual_chapter.strip() and selected_chapters:
        chapter_names += ", " + manual_chapter.strip()

    # Unique request ID for every generation
    request_id = str(uuid.uuid4())

    # Recent papers from this session
    previous_papers = st.session_state.paper_history[-2:]

    previous_questions = ""

    for old_paper in previous_papers:
        previous_questions += (
            "\n\nPrevious paper to avoid repeating:\n"
            + old_paper["content"][:4000]
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert NCERT school examination paper setter.

Create a completely fresh question paper.

REQUEST ID: {request_id}

CLASS: {class_name}
SUBJECT: {subject}
CHAPTERS: {chapter_names}
PAPER TYPE: {paper_type}
NUMBER OF QUESTIONS: {number_of_questions}

CHAPTER CONTENT:
{chapter_content}

IMPORTANT INSTRUCTIONS:

1. Generate exactly {number_of_questions} questions.
2. Create original questions for this new request.
3. Do not copy questions from previous papers.
4. Avoid repeating the same questions with only changed wording.
5. Use different concepts, examples and question styles.
6. Keep questions appropriate for the selected NCERT class.
7. Maintain a proper school examination format.
8. Include answers and explanations.
9. Include marks for each question.
10. For MCQs, provide four options and identify the correct answer.
11. For short and long questions, provide suitable model answers.
12. Make the paper clear and properly numbered.
13. Do not include unnecessary introductory discussion.

{previous_questions}

Generate the new question paper now.
"""

    try:
        with st.spinner("Generating a fresh question paper... Please wait."):

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            paper_content = response.text

        if not paper_content:
            st.error("AI returned an empty response. Please try again.")
            st.stop()

        # Save paper in current session history
        paper_record = {
            "id": request_id,
            "class": class_name,
            "subject": subject,
            "chapter": chapter_names,
            "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
            "content": paper_content
        }

        st.session_state.paper_history.append(paper_record)

        st.success("Your fresh question paper has been generated!")

        st.markdown("---")
        st.subheader("📄 Generated Question Paper")

        st.markdown(paper_content)

        st.download_button(
            label="⬇️ Download Question Paper",
            data=paper_content,
            file_name=f"Class_{class_name}_{subject}_Question_Paper.txt",
            mime="text/plain",
            use_container_width=True
        )

    except Exception as e:

        error_message = str(e)

        if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:
            st.error(
                "Gemini API quota or rate limit has been reached. "
                "Please check your API usage and try again later."
            )

        elif "API_KEY_INVALID" in error_message or "API key not valid" in error_message:
            st.error("Your Gemini API key is invalid. Please check it.")

        else:
            st.error(
                "Question paper could not be generated. "
                "Please try again later."
            )

# ---------------------------------
# PAPER HISTORY
# ---------------------------------

st.markdown("---")
st.subheader("📚 Previously Generated Papers")

if st.session_state.paper_history:

    for index, paper in enumerate(
        reversed(st.session_state.paper_history)
    ):

        with st.expander(
            f"Class {paper['class']} | {paper['subject']} | {paper['date']}"
        ):

            st.write("**Chapters:**", paper["chapter"])

            st.markdown(paper["content"])

            st.download_button(
                label="⬇️ Download This Paper",
                data=paper["content"],
                file_name=f"Saved_Paper_{index + 1}.txt",
                mime="text/plain",
                key=f"download_{paper['id']}"
            )

else:
    st.info("No question papers generated in this session yet.")

# ---------------------------------
# FOOTER
# ---------------------------------

st.markdown("---")

st.caption(
    "NCERT AI Academic Assistant | Powered by Google Gemini"
)
