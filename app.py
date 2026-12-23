import streamlit as st
import json
import os
import re

from pypdf import PdfReader
from google import genai


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="AI Educational Resource System",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI-Based Educational Resource Generation System")

st.sidebar.title("Navigation")


# ---------------------------------
# GEMINI AI CONNECTION
# ---------------------------------

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)

except Exception:
    client = None
    st.error("Gemini API Key is not configured properly.")


# ---------------------------------
# LOAD CHAPTER DATA
# ---------------------------------

chapters_data = {}

if os.path.exists("chapters.json"):

    try:
        with open("chapters.json", "r", encoding="utf-8") as file:
            chapters_data = json.load(file)

    except Exception:
        st.error("Error reading chapters.json file.")

else:
    st.warning("chapters.json file not found.")


# ---------------------------------
# READ NCERT TEXTBOOK PDF
# ---------------------------------

PDF_FILE = "English_Textbook.pdf"


@st.cache_data
def read_textbook():

    if not os.path.exists(PDF_FILE):
        return ""

    reader = PdfReader(PDF_FILE)

    pages = []

    for page in reader.pages:

        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n".join(pages)


def normalize_text(text):

    text = text.lower()

    text = re.sub(r"[^a-z0-9 ]", " ", text)

    return " ".join(text.split())


def get_chapter_content(chapter, all_chapters):

    textbook = read_textbook()

    if not textbook:
        return None

    import re

    # Normalize complete textbook
    lines = textbook.splitlines()

    normalized_chapter = normalize_text(chapter)

    if not normalized_chapter:
        return None

    normalized_lines = [
        normalize_text(line) for line in lines
    ]

    # Find chapter heading
    start_index = -1

    for i, line in enumerate(normalized_lines):

        if not line:
            continue

        # Exact match
        if line == normalized_chapter:

            start_index = i
            break

        # Match heading with numbering
        cleaned_line = re.sub(
            r'^\s*(?:unit|chapter)?\s*\d+[\s.:)\-]*',
            '',
            line
        ).strip()

        if cleaned_line == normalized_chapter:

            start_index = i
            break

    if start_index == -1:
        return None

    # Find next chapter heading
    next_chapter_positions = []

    for next_chapter in all_chapters:

        if normalize_text(next_chapter) == normalized_chapter:
            continue

        next_name = normalize_text(next_chapter)

        if not next_name:
            continue

        for i in range(start_index + 1, len(lines)):

            line = normalized_lines[i]

            cleaned_line = re.sub(
                r'^\s*(?:unit|chapter)?\s*\d+[\s.:)\-]*',
                '',
                line
            ).strip()

            if (
                line == next_name
                or cleaned_line == next_name
            ):

                next_chapter_positions.append(i)
                break

    # Determine chapter ending
    if next_chapter_positions:

        end_index = min(next_chapter_positions)

    else:

        end_index = len(lines)

    # Extract chapter content
    chapter_text = "\n".join(
        lines[start_index:end_index]
    )

    chapter_text = chapter_text.strip()

    if not chapter_text:
        return None

    return chapter_text


# ---------------------------------
# NAVIGATION
# ---------------------------------

menu = st.sidebar.selectbox(
    "Select Module",
    [
        "Home",
        "Question Paper Generator",
        "Activity Generator",
        "Assessment Questions",
        "Assessment Rubrics",
        "HPC Support",
        "Add Educational Content"
    ]
)


# ---------------------------------
# HOME
# ---------------------------------

if menu == "Home":

    st.header("Welcome to the Educational Resource Generation System")

    st.write(
        "Educational Support for Teachers of Classes VI–VIII"
    )

    st.info(
        "AI-Based Educational Resource Generation for NCERT Curriculum"
    )


# ---------------------------------
# QUESTION PAPER GENERATOR
# ---------------------------------

elif menu == "Question Paper Generator":

    st.header("📝 Question Paper Generator")

    st.subheader("Step 1: Basic Information")

    col1, col2 = st.columns(2)

    with col1:

        class_name = st.selectbox(
            "Select Class",
            ["Class VI", "Class VII", "Class VIII"]
        )

        subject = st.selectbox(
            "Select Subject",
            [
                "English",
                "Urdu",
                "Mathematics",
                "Science",
                "Social Studies"
            ]
        )

        class_number = {
            "Class VI": "6",
            "Class VII": "7",
            "Class VIII": "8"
        }

        selected_class = class_number[class_name]

        subject_key = (
            "Social Science"
            if subject == "Social Studies"
            else subject
        )

        subject_chapters = (
            chapters_data
            .get(selected_class, {})
            .get(subject_key, [])
        )

        if subject_chapters:

            chapter = st.selectbox(
                "Select Chapter / Unit",
                subject_chapters
            )

        else:

            chapter = st.text_input(
                "Enter Chapter / Unit Name"
            )

            st.info(
                "Chapter data is not available for this subject."
            )

    with col2:

        total_marks = st.selectbox(
            "Total Marks",
            [20, 30, 40, 50, 60, 80, 100]
        )

        duration = st.selectbox(
            "Time Duration",
            [
                "30 Minutes",
                "1 Hour",
                "1.5 Hours",
                "2 Hours",
                "3 Hours"
            ]
        )

        difficulty = st.selectbox(
            "Difficulty Level",
            [
                "Easy",
                "Moderate",
                "Difficult",
                "Mixed"
            ]
        )

    st.divider()

    # QUESTION DISTRIBUTION

    st.subheader("Step 2: Question Distribution")

    col1, col2, col3 = st.columns(3)

    with col1:

        mcq = st.number_input(
            "Number of MCQs",
            0, 50, 5
        )

    with col2:

        short = st.number_input(
            "Short Answer Questions",
            0, 30, 3
        )

    with col3:

        long = st.number_input(
            "Long Answer Questions",
            0, 20, 2
        )

    st.divider()

    # MARKS DISTRIBUTION

    st.subheader("Step 3: Marks Distribution")

    mcq_marks = st.number_input(
        "Marks per MCQ", 1, 10, 1
    )

    short_marks = st.number_input(
        "Marks per Short Answer", 1, 20, 2
    )

    long_marks = st.number_input(
        "Marks per Long Answer", 1, 30, 5
    )

    calculated_marks = (
        mcq * mcq_marks
        + short * short_marks
        + long * long_marks
    )

    st.metric(
        "Calculated Total Marks",
        calculated_marks
    )

    if calculated_marks == total_marks:

        st.success("Marks distribution is valid.")

    else:

        st.warning(
            f"Question marks total {calculated_marks}, "
            f"but selected total marks are {total_marks}."
        )

    st.divider()

    # ---------------------------------
    # GENERATE QUESTION PAPER
    # ---------------------------------

    if st.button("🤖 Generate AI Question Paper"):

        if not chapter.strip():

            st.error("Please select a chapter.")

        elif mcq + short + long == 0:

            st.error("Please select questions.")

        elif calculated_marks != total_marks:

            st.error("Please correct marks distribution.")

        elif client is None:

            st.error("Gemini API connection is not available.")

        elif subject != "English":

            st.error(
                "Currently, textbook-based AI generation "
                "is configured for English."
            )

        else:

            with st.spinner(
                "Gemini AI is reading the NCERT textbook..."
            ):

                chapter_content = get_chapter_content(
                    chapter,
                    subject_chapters
                )

                if not chapter_content:

                    st.error(
                        "Chapter content could not be identified "
                        "in the PDF. Please check the chapter title "
                        "and PDF text extraction."
                    )

                else:

                    st.write(
                        "Extracted Chapter Text Length:",
                        len(chapter_content)
                    )

                    st.text_area(
                        "Extracted Chapter Content",
                        chapter_content,
                        height=400
                    )

                    prompt = f"""
You are an expert NCERT school teacher.

Prepare a question paper using ONLY the
provided NCERT textbook chapter content.

CLASS: {class_name}

SUBJECT: {subject}

CHAPTER: {chapter}

DIFFICULTY: {difficulty}

TIME: {duration}

TOTAL MARKS: {total_marks}

QUESTION DISTRIBUTION:

MCQs: {mcq}
Short Questions: {short}
Long Questions: {long}

MARKS:

Each MCQ: {mcq_marks}
Each Short Question: {short_marks}
Each Long Question: {long_marks}

INSTRUCTIONS:

1. Generate exactly the requested number of questions.
2. Questions must be based on the chapter.
3. Avoid questions outside the supplied content.
4. MCQs must have four options.
5. Provide the correct answer for every MCQ.
6. Provide answers for short and long questions.
7. Include a marking scheme.
8. Use clear school-level English.

TEXTBOOK CONTENT:

{chapter_content[:25000]}

Prepare the question paper with proper headings.
Include a separate ANSWER KEY.
"""

                    try:

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                        generated_paper = response.text

                        if generated_paper:

                            st.session_state["paper"] = generated_paper

                            st.success(
                                "Question Paper Generated Successfully!"
                            )

                        else:

                            st.error(
                                "Gemini returned an empty response."
                            )

                    except Exception as e:

                        st.error(
                            f"Gemini AI Error: {str(e)}"
                        )

    # ---------------------------------
    # DISPLAY QUESTION PAPER
    # ---------------------------------

    if "paper" in st.session_state:

        st.divider()

        st.header("📄 Generated Question Paper")

        st.markdown(
            st.session_state["paper"]
        )

        st.download_button(
            label="⬇️ Download Question Paper",
            data=st.session_state["paper"],
            file_name="NCERT_Question_Paper.txt",
            mime="text/plain"
        )


# ---------------------------------
# OTHER MODULES
# ---------------------------------

elif menu == "Activity Generator":

    st.header("🎯 Activity Generator")

    st.info("AI Activity Generator development is coming next.")


elif menu == "Assessment Questions":

    st.header("📋 Assessment Questions")

    st.info("Assessment Questions module is coming next.")


elif menu == "Assessment Rubrics":

    st.header("📊 Assessment Rubrics")

    st.info("Assessment Rubrics module is coming next.")


elif menu == "HPC Support":

    st.header("📚 Holistic Progress Card Support")

    st.info("HPC Support module is coming next.")


elif menu == "Add Educational Content":

    st.header("📖 Add Educational Content")

    st.info("Educational Content Management module is coming next.")
