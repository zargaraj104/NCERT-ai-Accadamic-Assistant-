import streamlit as st
from google import genai

# Page Configuration
st.set_page_config(
    page_title="NCERT AI Academic Assistant",
    page_icon="📚",
    layout="wide"
)

# Title
st.title("📚 NCERT AI Academic Assistant")
st.subheader("AI Powered NCERT Question Bank Generator")

st.write(
    "Generate NCERT-based questions for students "
    "using Artificial Intelligence."
)

# API Key
api_key = st.sidebar.text_input(
    "Enter Gemini API Key",
    type="password"
)

# Student Details
st.header("🎓 Student Information")

class_name = st.selectbox(
    "Select Class",
    ["6", "7", "8", "9", "10", "11", "12"]
)

subject = st.selectbox(
    "Select Subject",
    [
        "Science",
        "Mathematics",
        "Physics",
        "Chemistry",
        "Biology",
        "History",
        "Geography",
        "English",
        "Political Science"
    ]
)

chapter = st.text_input("Enter Chapter Name")

difficulty = st.selectbox(
    "Select Difficulty",
    ["Easy", "Medium", "Hard"]
)

question_type = st.selectbox(
    "Question Type",
    [
        "Multiple Choice Questions (MCQ)",
        "Short Answer Questions",
        "Long Answer Questions",
        "Mixed Questions"
    ]
)

number = st.slider(
    "Number of Questions",
    5, 30, 10
)

# NCERT Content
st.header("📖 NCERT Chapter Content")

chapter_content = st.text_area(
    "Paste your NCERT chapter text here",
    height=200,
    placeholder="Paste chapter content here..."
)

# Generate Button
if st.button("🚀 Generate Questions"):

    if not api_key:
        st.error("Please enter your Gemini API Key.")

    elif not chapter.strip():
        st.warning("Please enter chapter name.")

    else:
        try:
            with st.spinner("AI is generating questions..."):

                client = genai.Client(api_key=api_key)

                # Check Chapter Context
                if chapter_content.strip():

                    context_instruction = f"""
                    Use the following NCERT chapter content
                    as the primary source.

                    Base questions on the supplied content.
                    Do not introduce unsupported facts.

                    NCERT CONTENT:
                    {chapter_content}
                    """

                    source_message = (
                        "Questions generated using provided "
                        "NCERT chapter content."
                    )

                else:

                    context_instruction = """
                    No NCERT chapter content has been provided.

                    Use your internal subject knowledge to
                    generate NCERT-aligned questions.

                    Follow the prescribed NCERT syllabus,
                    concepts and learning objectives for
                    the selected class, subject and chapter.

                    Do not claim that you accessed the
                    original NCERT textbook.

                    If any information is uncertain,
                    avoid inventing facts.
                    """

                    source_message = (
                        "Chapter context unavailable. "
                        "Questions generated using AI knowledge."
                    )

                # Question Generation Prompt
                prompt = f"""
                You are an expert NCERT AI Academic Assistant.

                Class: {class_name}
                Subject: {subject}
                Chapter: {chapter}
                Difficulty: {difficulty}
                Question Type: {question_type}
                Number of Questions: {number}

                {context_instruction}

                Generate a high-quality question bank with:

                1. Clear question numbering.
                2. Correct answers.
                3. MCQ options wherever required.
                4. Explanations for answers.
                5. Appropriate difficulty level.
                6. NCERT-aligned concepts.
                7. No repeated questions.

                Make sure the questions are suitable
                for the selected class.
                """

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

                st.success("Questions Generated Successfully!")

                st.info(source_message)

                st.header("📝 Generated Question Bank")

                st.markdown(response.text)

                st.download_button(
                    label="⬇️ Download Question Bank",
                    data=response.text,
                    file_name="NCERT_Question_Bank.txt",
                    mime="text/plain"
                )

        except Exception as e:
            st.error(f"Error: {e}")
# Footer
st.divider()

st.caption(
    "NCERT AI Academic Assistant | "
    "Made for Students and Teachers"
)
