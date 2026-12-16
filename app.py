import streamlit as st
import sqlite3
import random

# DATABASE CONNECTION
conn = sqlite3.connect("teacher.db",
                       check_same_thread=False)

cur = conn.cursor()

# CREATE TABLES
cur.execute("""
CREATE TABLE IF NOT EXISTS questions (
id INTEGER PRIMARY KEY AUTOINCREMENT,
class TEXT,
subject TEXT,
chapter TEXT,
qtype TEXT,
difficulty TEXT,
question TEXT,
marks INTEGER
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS activities (
id INTEGER PRIMARY KEY AUTOINCREMENT,
class TEXT,
subject TEXT,
unit TEXT,
title TEXT,
description TEXT,
assessment TEXT,
rubric TEXT
)
""")

conn.commit()

# PAGE DESIGN
st.set_page_config(
    page_title="Smart Teacher Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Smart Teacher Assistant")
st.write("Question Bank & Activity Assessment System")

menu = st.sidebar.selectbox(
    "Select Module",
    ["Question Bank", "Generate Question Paper",
     "Activity Bank", "Activity Assessment"]
)

# MODULE 1: ADD QUESTIONS

if menu == "Question Bank":

    st.header("Add New Questions")

    cls = st.selectbox(
        "Select Class",
        ["8th", "9th", "10th"]
    )

    subject = st.text_input("Enter Subject")

    chapter = st.text_input("Enter Chapter")

    qtype = st.selectbox(
        "Question Type",
        ["MCQ", "Short", "Long"]
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["Easy", "Medium", "Hard"]
    )

    question = st.text_area("Enter Question")

    marks = st.number_input(
        "Enter Marks",
        min_value=1,
        max_value=20,
        value=2
    )

    if st.button("Save Question"):

        cur.execute("""
        INSERT INTO questions
        (class, subject, chapter, qtype,
        difficulty, question, marks)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            cls, subject, chapter, qtype,
            difficulty, question, marks
        ))

        conn.commit()

        st.success("Question Saved Successfully!")

# MODULE 2: GENERATE PAPER

elif menu == "Generate Question Paper":

    st.header("Generate Question Paper")

    cls = st.selectbox(
        "Class",
        ["8th", "9th", "10th"]
    )

    subject = st.text_input("Subject")

    chapter = st.text_input("Chapter")

    qtype = st.selectbox(
        "Question Type",
        ["All", "MCQ", "Short", "Long"]
    )

    difficulty = st.selectbox(
        "Difficulty",
        ["All", "Easy", "Medium", "Hard"]
    )

    number = st.number_input(
        "Number of Questions",
        min_value=1,
        max_value=100,
        value=5
    )

    if st.button("Generate Paper"):

        query = """
        SELECT question, marks FROM questions
        WHERE class=? AND subject=? AND chapter=?
        """

        values = [cls, subject, chapter]

        if qtype != "All":
            query += " AND qtype=?"
            values.append(qtype)

        if difficulty != "All":
            query += " AND difficulty=?"
            values.append(difficulty)

        cur.execute(query, values)

        questions = cur.fetchall()

        selected = random.sample(
            questions,
            min(number, len(questions))
        )

        if selected:

            st.subheader("QUESTION PAPER")

            total = 0

            for i, (q, marks) in enumerate(
                selected, 1
            ):

                st.write(f"{i}. {q}")
                st.write(f"Marks: {marks}")

                total += marks

            st.success(f"Total Marks: {total}")

            paper = "\n".join(
                f"{i}. {q} ({m} Marks)"
                for i, (q, m) in enumerate(
                    selected, 1
                )
            )

            st.download_button(
                "Download Question Paper",
                paper,
                file_name="question_paper.txt"
            )

        else:
            st.warning("No questions found!")

# MODULE 3: ACTIVITY BANK

elif menu == "Activity Bank":

    st.header("Add Classroom Activity")

    cls = st.selectbox(
        "Class",
        ["8th", "9th", "10th"]
    )

    subject = st.text_input("Subject")

    unit = st.text_input("Unit Name")

    title = st.text_input("Activity Title")

    description = st.text_area(
        "Activity Instructions"
    )

    assessment = st.text_area(
        "Assessment Questions"
    )

    rubric = st.text_area(
        "Assessment Rubrics"
    )

    if st.button("Save Activity"):

        cur.execute("""
        INSERT INTO activities
        (class, subject, unit, title,
        description, assessment, rubric)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            cls, subject, unit, title,
            description, assessment, rubric
        ))

        conn.commit()

        st.success("Activity Saved Successfully!")

# MODULE 4: ACTIVITY ASSESSMENT

elif menu == "Activity Assessment":

    st.header("Activity & Assessment Generator")

    cls = st.selectbox(
        "Select Class",
        ["8th", "9th", "10th"]
    )

    subject = st.text_input("Enter Subject")

    unit = st.text_input("Enter Unit")

    if st.button("Search Activity"):

        cur.execute("""
        SELECT title, description,
        assessment, rubric
        FROM activities
        WHERE class=? AND subject=? AND unit=?
        """, (cls, subject, unit))

        results = cur.fetchall()

        if results:

            for title, desc, assess, rubric in results:

                st.subheader(title)

                st.write("Activity:")
                st.write(desc)

                st.write("Assessment Questions:")
                st.write(assess)

                st.write("Assessment Rubrics:")
                st.write(rubric)

        else:
            st.warning("No Activity Found!")
