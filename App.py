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

    elif not chapter_content.strip():
        st.warning("Please paste NCERT chapter content.")

    else:
        try:
            with st.spinner("AI is generating questions..."):

                client = genai.Client(api_key=api_key)

                prompt = f"""
                You are an expert NCERT question paper generator.

                Class: {class_name}
                Subject: {subject}
                Chapter: {chapter}
                Difficulty: {difficulty}
                Question Type: {question_type}
                Number of Questions: {number}

                IMPORTANT:
                Use only the NCERT content provided below.
                Do not invent facts outside the supplied text.
                If the content is insufficient, mention that.

                Generate questions with:
                1. Clear numbering
                2. Correct answers
                3. MCQ options wherever required
                4. Explanations for answers

                NCERT CONTENT:
                {chapter_content}
                """

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

                st.success("Questions Generated Successfully!")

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
