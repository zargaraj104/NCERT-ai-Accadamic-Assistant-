import streamlit as st
import json
import os
import re
import io

from difflib import SequenceMatcher
from google import genai


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="AI Educational Resource System",
    page_icon="📚",
    layout="wide"
)
st.markdown(
    """
    <style>

    [data-testid="stSidebar"] {
        min-width: 20% !important;
        max-width: 20% !important;
    }

    </style>
    """,
    unsafe_allow_html=True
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

    st.error(
        "Gemini API Key is not configured properly."
    )


# ---------------------------------
# LOAD CHAPTER DATA
# ---------------------------------

chapters_data = {}

if os.path.exists("chapters.json"):

    try:

        with open(
            "chapters.json",
            "r",
            encoding="utf-8"
        ) as file:

            chapters_data = json.load(file)

    except Exception:

        st.error("Error reading chapters.json file.")

else:

    st.warning("chapters.json file not found.")


# ---------------------------------
# PDF CONFIGURATION
# ---------------------------------

PDF_FILE = "English_Textbook.pdf"


# ---------------------------------
# READ TEXTBOOK WITH OCR SUPPORT
# ---------------------------------

@st.cache_data(show_spinner=False)
def read_textbook():

    if not os.path.exists(PDF_FILE):

        return ""

    try:

        import fitz

        from PIL import Image

        import pytesseract

    except ImportError as e:

        st.error(
            f"Required PDF/OCR package is missing: {e}"
        )

        return ""

    pages = []

    try:

        doc = fitz.open(PDF_FILE)

        for page_number, page in enumerate(doc):

            # ---------------------------------
            # NORMAL PDF TEXT EXTRACTION
            # ---------------------------------

            text = page.get_text("text").strip()

            # ---------------------------------
            # OCR FOR SCANNED PAGES
            # ---------------------------------

            if len(text) < 50:

                try:

                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        alpha=False
                    )

                    image = Image.open(
                        io.BytesIO(
                            pix.tobytes("png")
                        )
                    )

                    text = pytesseract.image_to_string(
                        image,
                        lang="eng",
                        config="--oem 3 --psm 6"
                    )

                except Exception as e:

                    st.warning(
                        f"OCR failed on page "
                        f"{page_number + 1}: {e}"
                    )

            if text.strip():

                pages.append(
                    f"\n--- PAGE {page_number + 1} ---\n"
                    + text.strip()
                )

        doc.close()

        return "\n".join(pages)

    except Exception as e:

        st.error(
            f"PDF reading error: {str(e)}"
        )

        return ""


# ---------------------------------
# NORMALIZE TEXT
# ---------------------------------

def normalize_text(text):

    text = str(text).lower()

    text = re.sub(
        r"[^a-z0-9 ]",
        " ",
        text
    )

    return " ".join(text.split())


# ---------------------------------
# CLEAN CHAPTER HEADING
# ---------------------------------

def clean_heading(text):

    text = normalize_text(text)

    text = re.sub(
        r"^(unit|chapter)\s*\d+\s*",
        "",
        text
    )

    text = re.sub(
        r"^\d+\s*",
        "",
        text
    )

    return text.strip()


# ---------------------------------
# FIND CHAPTER HEADING POSITIONS
# ---------------------------------

def find_heading_positions(lines, chapter):

    target = clean_heading(chapter)

    if not target:

        return []

    positions = []

    for i in range(len(lines)):

        # Check up to three consecutive lines
        combined = ""

        for j in range(i, min(i + 3, len(lines))):

            current_line = clean_heading(lines[j])

            if current_line:

                combined += " " + current_line

            combined = combined.strip()

            if not combined:

                continue

            similarity = SequenceMatcher(
                None,
                target,
                combined
            ).ratio()

            # Exact or strong fuzzy matching
            if (

                combined == target

                or combined.startswith(target)

                or (
                    target in combined
                    and len(combined) <= len(target) + 20
                )

                or similarity >= 0.82

            ):

                positions.append(i)

                break

    return sorted(set(positions))


# ---------------------------------
# GET CHAPTER CONTENT
# ---------------------------------

def get_chapter_content(chapter, all_chapters):

    textbook = read_textbook()

    if not textbook:

        return None

    lines = textbook.splitlines()

    normalized_chapter = clean_heading(chapter)

    if not normalized_chapter:

        return None

    # ---------------------------------
    # FIND SELECTED CHAPTER
    # ---------------------------------

    chapter_positions = find_heading_positions(
        lines,
        chapter
    )

    if not chapter_positions:

        return None

    # ---------------------------------
    # FIND ALL OTHER CHAPTERS
    # ---------------------------------

    other_chapter_positions = {}

    for next_chapter in all_chapters:

        if clean_heading(next_chapter) == normalized_chapter:

            continue

        positions = find_heading_positions(
            lines,
            next_chapter
        )

        if positions:

            other_chapter_positions[
                next_chapter
            ] = positions

    # ---------------------------------
    # FIND BEST CHAPTER START
    # ---------------------------------

    best_start = None

    best_span = -1

    for candidate_start in chapter_positions:

        next_positions = []

        for positions in other_chapter_positions.values():

            for position in positions:

                if position > candidate_start:

                    next_positions.append(position)

        if next_positions:

            candidate_end = min(next_positions)

        else:

            candidate_end = len(lines)

        span = candidate_end - candidate_start

        if span > best_span:

            best_span = span

            best_start = candidate_start

    if best_start is None:

        return None

    # ---------------------------------
    # FIND NEXT CHAPTER
    # ---------------------------------

    next_positions = []

    for positions in other_chapter_positions.values():

        for position in positions:

            if position > best_start:

                next_positions.append(position)

    if next_positions:

        end_index = min(next_positions)

    else:

        end_index = len(lines)

    # ---------------------------------
    # EXTRACT COMPLETE CHAPTER
    # ---------------------------------

    chapter_text = "\n".join(
        lines[best_start:end_index]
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

    st.header(
        "Welcome to the Educational Resource Generation System"
    )

    st.write(
        "Educational Support for Teachers of Classes VI–VIII"
    )

    st.info(
        "AI-Based Educational Resource Generation "
        "for NCERT Curriculum"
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
            [
                "Class VI",
                "Class VII",
                "Class VIII"
            ]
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
            [
                20,
                30,
                40,
                50,
                60,
                80,
                100
            ]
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

    # ---------------------------------
    # QUESTION DISTRIBUTION
    # ---------------------------------

    st.subheader("Step 2: Question Distribution")

    col1, col2, col3 = st.columns(3)

    with col1:

        mcq = st.number_input(
            "Number of MCQs",
            0,
            50,
            5
        )

    with col2:

        short = st.number_input(
            "Short Answer Questions",
            0,
            30,
            3
        )

    with col3:

        long = st.number_input(
            "Long Answer Questions",
            0,
            20,
            2
        )

    st.divider()

    # ---------------------------------
    # MARKS DISTRIBUTION
    # ---------------------------------

    st.subheader("Step 3: Marks Distribution")

    mcq_marks = st.number_input(
        "Marks per MCQ",
        1,
        10,
        1
    )

    short_marks = st.number_input(
        "Marks per Short Answer",
        1,
        20,
        2
    )

    long_marks = st.number_input(
        "Marks per Long Answer",
        1,
        30,
        5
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

        st.success(
            "Marks distribution is valid."
        )

    else:

        st.warning(
            f"Question marks total {calculated_marks}, "
            f"but selected total marks are {total_marks}."
        )

    st.divider()

    # ---------------------------------
    # GENERATE QUESTION PAPER
    # ---------------------------------

    if st.button(
        "🤖 Generate AI Question Paper"
    ):

        if not chapter.strip():

            st.error(
                "Please select a chapter."
            )

        elif mcq + short + long == 0:

            st.error(
                "Please select questions."
            )

        elif calculated_marks != total_marks:

            st.error(
                "Please correct marks distribution."
            )

        elif client is None:

            st.error(
                "Gemini API connection is not available."
            )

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
                        "in the PDF. Please check the PDF extraction "
                        "and chapter heading."
                    )

                else:

                    st.success(
                        "Chapter content extracted successfully!"
                    )

                    st.write(
                        "Extracted Chapter Text Length:",
                        len(chapter_content)
                    )

                    st.text_area(
                        "Extracted Chapter Content",
                        chapter_content,
                        height=400
                    )

                    # ---------------------------------
                    # GEMINI PROMPT
                    # ---------------------------------

                    prompt = f"""

You are an expert NCERT school teacher.

Prepare a complete question paper using ONLY
the supplied NCERT textbook chapter content.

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

2. Cover the entire supplied chapter.

3. Do not generate generic questions.

4. Do not introduce information outside the textbook.

5. MCQs must contain four options.

6. Provide correct answers for all MCQs.

7. Provide answers for short questions.

8. Provide detailed answers for long questions.

9. Include a marking scheme.

10. Use clear school-level English.

11. Avoid repeating questions.

12. Maintain the selected difficulty level.

TEXTBOOK CONTENT:

{chapter_content}

Prepare the complete question paper.

Include a separate ANSWER KEY.

"""

                    # ---------------------------------
                    # GEMINI GENERATION
                    # ---------------------------------

                    try:

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                        generated_paper = response.text

                        if generated_paper:

                            st.session_state["paper"] = (
                                generated_paper
                            )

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

        st.header(
            "📄 Generated Question Paper"
        )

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

    st.info(
        "AI Activity Generator development is coming next."
    )


elif menu == "Assessment Questions":

    st.header("📋 Assessment Questions")

    st.info(
        "Assessment Questions module is coming next."
    )


elif menu == "Assessment Rubrics":

    st.header("📊 Assessment Rubrics")

    st.info(
        "Assessment Rubrics module is coming next."
    )


elif menu == "HPC Support":

    st.header("📚 Holistic Progress Card Support")

    st.info(
        "HPC Support module is coming next."
    )


elif menu == "Add Educational Content":

    st.header("📖 Add Educational Content")

    st.info(
        "Educational Content Management module is coming next."
    )
