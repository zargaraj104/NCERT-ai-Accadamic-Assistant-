import streamlit as st

st.set_page_config(
    page_title="AI Educational Resource System",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI-Based Educational Resource Generation System")

st.sidebar.title("Navigation")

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

if menu == "Home":

    st.header("Welcome to the Educational Resource Generation System")
    st.write("Educational Support for Teachers of Classes VI–VIII")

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
            ["English", "Urdu", "Mathematics", "Science", "Social Studies"]
        )

        chapter = st.text_input("Enter Chapter / Unit Name")

    with col2:
        total_marks = st.selectbox(
            "Total Marks",
            [20, 30, 40, 50, 60, 80, 100]
        )

        duration = st.selectbox(
            "Time Duration",
            ["30 Minutes", "1 Hour", "1.5 Hours", "2 Hours", "3 Hours"]
        )

        difficulty = st.selectbox(
            "Difficulty Level",
            ["Easy", "Moderate", "Difficult", "Mixed"]
        )

    st.divider()

    st.subheader("Step 2: Question Distribution")

    question_mode = st.radio(
        "Select Question Type",
        ["Individual Questions", "Mixed Questions"],
        horizontal=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        mcq = st.number_input(
            "Number of MCQs",
            min_value=0,
            max_value=50,
            value=5
        )

    with col2:
        short = st.number_input(
            "Short Answer Questions",
            min_value=0,
            max_value=30,
            value=3
        )

    with col3:
        long = st.number_input(
            "Long Answer Questions",
            min_value=0,
            max_value=20,
            value=2
        )

    st.divider()

    st.subheader("Step 3: Marks Distribution")

    mcq_marks = st.number_input(
        "Marks per MCQ",
        min_value=1,
        max_value=10,
        value=1
    )

    short_marks = st.number_input(
        "Marks per Short Answer",
        min_value=1,
        max_value=20,
        value=2
    )

    long_marks = st.number_input(
        "Marks per Long Answer",
        min_value=1,
        max_value=30,
        value=5
    )

    calculated_marks = (
        mcq * mcq_marks +
        short * short_marks +
        long * long_marks
    )

    st.metric("Calculated Total Marks", calculated_marks)

    if calculated_marks == total_marks:

        st.success("Marks distribution is valid.")

    else:

        st.warning(
            f"Question marks total {calculated_marks}, "
            f"but selected total marks are {total_marks}."
        )

    st.divider()

    if st.button("Generate Question Paper"):

        if not chapter.strip():

            st.error("Please enter a chapter or unit name.")

        elif mcq + short + long == 0:

            st.error("Please select at least one question.")

        elif calculated_marks != total_marks:

            st.error("Please correct the marks distribution.")

        else:

            st.success("Question paper settings are ready!")

            st.write("Class:", class_name)
            st.write("Subject:", subject)
            st.write("Chapter:", chapter)
            st.write("Difficulty:", difficulty)
            st.write("Total Marks:", total_marks)

            st.info(
                "AI question generation will be connected in the next step."
            )

elif menu == "Activity Generator":
    st.header("Activity Generator")

elif menu == "Assessment Questions":
    st.header("Assessment Questions")

elif menu == "Assessment Rubrics":
    st.header("Assessment Rubrics")

elif menu == "HPC Support":
    st.header("Holistic Progress Card Support")

elif menu == "Add Educational Content":
    st.header("Add Educational Content")
    content = st.text_area("Enter Educational Content")

    if st.button("Save Content"):
        if content.strip():
            st.success("Content entered successfully.")
        else:
            st.warning("Please enter educational content.")
