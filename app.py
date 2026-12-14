import streamlit as st
import json
import re
from google import genai

# =====================================
# LOAD NCERT CHAPTER DATABASE
# =====================================

with open("chapters.json", "r", encoding="utf-8") as file:
    NCERT_CHAPTERS = json.load(file)


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="NCERT AI Academic Assistant",
    page_icon="📚",
    layout="wide"
)

MODEL_NAME = "gemini-3.8-flash"


# =====================================
# SUBJECT DATABASE
# =====================================

SUBJECTS_BY_CLASS = {

    "6": list(NCERT_CHAPTERS.get("6", {}).keys()),

    "7": list(NCERT_CHAPTERS.get("7", {}).keys()),

    "8": [
        "Science",
        "Mathematics",
        "Social Science",
        "English",
        "Hindi",
        "Sanskrit"
    ],

    "9": [
        "Science",
        "Mathematics",
        "Social Science",
        "English",
        "Hindi"
    ],

    "10": [
        "Science",
        "Mathematics",
        "Social Science",
        "English",
        "Hindi"
    ],

    "11": [
        "Physics",
        "Chemistry",
        "Biology",
        "Mathematics",
        "English",
        "History",
        "Geography",
        "Political Science",
        "Economics",
        "Accountancy",
        "Business Studies",
        "Sociology",
        "Psychology",
        "Computer Science"
    ],

    "12": [
        "Physics",
        "Chemistry",
        "Biology",
        "Mathematics",
        "English",
        "History",
        "Geography",
        "Political Science",
        "Economics",
        "Accountancy",
        "Business Studies",
        "Sociology",
        "Psychology",
        "Computer Science"
    ]
}


# =====================================
# AI CHAPTER GENERATOR
# =====================================

@st.cache_data(ttl=86400, show_spinner=False)
def get_chapters(class_name, subject, api_key):

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an NCERT textbook curriculum assistant.

    Class: {class_name}
    Subject: {subject}
    Academic Session: 2026-27
    Medium: English

    Generate the chapter names from the relevant
    NCERT textbook for this class and subject.

    IMPORTANT:
    1. Use the latest applicable NCERT textbook.
    2. Do not mix old and new textbook editions.
    3. Do not invent chapter names.
    4. If uncertain, return an empty list.
    5. Return only valid JSON.

    Required format:

    {{
        "chapters": [
            "Chapter 1",
            "Chapter 2",
            "Chapter 3"
        ]
    }}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    text = response.text.strip()

    text = re.sub(
        r"```json|```",
        "",
        text
    ).strip()

    data = json.loads(text)

    chapters = data.get("chapters", [])

    return [
        str(chapter).strip()
        for chapter in chapters
        if str(chapter).strip()
    ]


# =====================================
# TITLE
# =====================================

st.title("📚 NCERT AI Academic Assistant")

st.subheader(
    "AI Powered NCERT Question Bank Generator"
)

st.write(
    "Generate NCERT-based questions for students "
    "using Artificial Intelligence."
)


# =====================================
# API KEY
# =====================================

api_key = st.sidebar.text_input(
    "Enter Gemini API Key",
    type="password"
)


# =====================================
# STUDENT INFORMATION
# =====================================

st.header("🎓 Student Information")

class_name = st.selectbox(
    "Select Class",
    ["6", "7", "8", "9", "10", "11", "12"]
)


# =====================================
# SUBJECT SELECTION
# =====================================

subject = st.selectbox(
    "Select Subject",
    SUBJECTS_BY_CLASS.get(class_name, [])
)


# =====================================
# AUTOMATIC CHAPTER SELECTION
# =====================================

st.header("📖 Chapter Selection")

chapter = ""

# CLASS 6 AND 7: JSON DATABASE

if class_name in ["6", "7"]:

    chapters = NCERT_CHAPTERS.get(
        class_name, {}
    ).get(subject, [])

    if chapters:

        st.success(
            f"{len(chapters)} chapters loaded successfully!"
        )

        chapter_options = (
            ["Select Chapter"]
            + chapters
            + ["Other / Enter Manually"]
        )

        selected_chapter = st.selectbox(
            "Select Chapter",
            chapter_options
        )

        if selected_chapter == "Other / Enter Manually":

            chapter = st.text_input(
                "Enter Chapter Name"
            )

        elif selected_chapter != "Select Chapter":

            chapter = selected_chapter

    else:

        st.warning(
            "No chapters found for this subject."
        )

        chapter = st.text_input(
            "Enter Chapter Name"
        )


# OTHER CLASSES: GEMINI AI

else:

    if not api_key:

        st.info(
            "Enter your Gemini API Key in the sidebar "
            "to load chapter names automatically."
        )

        chapter = st.text_input(
            "Enter Chapter Name"
        )

    else:

        try:

            with st.spinner(
                f"Loading {subject} chapters for Class {class_name}..."
            ):

                chapters = get_chapters(
                    class_name,
                    subject,
                    api_key
                )

            if chapters:

                st.success(
                    f"{len(chapters)} chapter suggestions loaded."
                )

                st.warning(
                    "AI-generated chapter suggestions may need "
                    "verification against the official NCERT textbook."
                )

                chapter_options = (
                    ["Select Chapter"]
                    + chapters
                    + ["Other / Enter Manually"]
                )

                selected_chapter = st.selectbox(
                    "Select Chapter",
                    chapter_options
                )

                if selected_chapter == "Other / Enter Manually":

                    chapter = st.text_input(
                        "Enter Chapter Name"
                    )

                elif selected_chapter != "Select Chapter":

                    chapter = selected_chapter

            else:

                st.warning(
                    "Chapter list could not be verified. "
                    "Please enter the chapter manually."
                )

                chapter = st.text_input(
                    "Enter Chapter Name"
                )

        except Exception as e:

            st.warning(
                "Automatic chapter loading failed. "
                "Please enter the chapter manually."
            )

            chapter = st.text_input(
                "Enter Chapter Name"
            )

            with st.expander("Technical Details"):
                st.code(str(e))


# =====================================
# DIFFICULTY
# =====================================

difficulty = st.selectbox(
    "Select Difficulty",
    ["Easy", "Medium", "Hard"]
)


# =====================================
# QUESTION TYPE
# =====================================

question_type = st.selectbox(
    "Question Type",
    [
        "Multiple Choice Questions (MCQ)",
        "Short Answer Questions",
        "Long Answer Questions",
        "Mixed Questions"
    ]
)


# =====================================
# NUMBER OF QUESTIONS
# =====================================

number = st.slider(
    "Number of Questions",
    5,
    30,
    10
)


# =====================================
# NCERT CHAPTER CONTENT
# =====================================

st.header("📖 NCERT Chapter Content")

chapter_content = st.text_area(
    "Paste your NCERT chapter text here",
    height=200,
    placeholder="Paste chapter content here..."
)

st.caption(
    "Chapter content is optional. "
    "AI can also generate questions without it."
)


# =====================================
# GENERATE QUESTIONS
# =====================================

if st.button("🚀 Generate Questions"):

    if not api_key:

        st.error(
            "Please enter your Gemini API Key."
        )

    elif not chapter.strip():

        st.warning(
            "Please select or enter a chapter name."
        )

    else:

        try:

            with st.spinner(
                "AI is generating your question paper..."
            ):

                client = genai.Client(
                    api_key=api_key
                )

                # CONTEXT CHECK

                if chapter_content.strip():

                    context_instruction = f"""
                    Use the supplied NCERT chapter content
                    as the primary source.

                    Do not introduce unsupported facts.

                    NCERT CONTENT:

                    {chapter_content}
                    """

                    source_message = (
                        "Generated using provided NCERT content."
                    )

                else:

                    context_instruction = """
                    No chapter content was provided.

                    Use your subject knowledge to generate
                    NCERT-aligned questions.

                    Follow the selected class, subject,
                    chapter and applicable syllabus.

                    Do not claim to have accessed the
                    original NCERT textbook.

                    Avoid inventing facts.
                    """

                    source_message = (
                        "Generated using AI knowledge "
                        "because chapter context was unavailable."
                    )

                # QUESTION PAPER PROMPT

                prompt = f"""
                You are an expert NCERT AI Academic Assistant.

                Class: {class_name}
                Subject: {subject}
                Chapter: {chapter}
                Difficulty: {difficulty}
                Question Type: {question_type}
                Number of Questions: {number}

                {context_instruction}

                Generate a professional question bank.

                REQUIREMENTS:

                1. Clear question numbering.
                2. Correct answers.
                3. MCQ options wherever required.
                4. Explanations for answers.
                5. Appropriate difficulty.
                6. NCERT-aligned concepts.
                7. No repeated questions.
                8. Suitable for the selected class.
                9. Include marks for each question.
                10. Add a separate answer key.

                Generate exactly {number} questions.
                """

                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=prompt
                )

                if not response.text:

                    st.error(
                        "AI returned an empty response. "
                        "Please try again."
                    )

                else:

                    st.success(
                        "Questions Generated Successfully!"
                    )

                    st.info(source_message)

                    st.header(
                        "📝 Generated Question Bank"
                    )

                    st.markdown(
                        response.text
                    )

                    # DOWNLOAD

                    st.download_button(
                        label="⬇️ Download Question Bank",
                        data=response.text,
                        file_name="NCERT_Question_Bank.txt",
                        mime="text/plain"
                    )

        except Exception as e:

            st.error(
                f"Error: {e}"
            )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "NCERT AI Academic Assistant | "
    "Made for Students and Teachers"
)
