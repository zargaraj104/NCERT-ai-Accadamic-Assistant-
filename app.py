import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="AI Educational Resource Generation System",
    page_icon="📚",
    layout="wide"
)

# Main Heading
st.title("📚 AI-Based Educational Resource Generation System")

st.subheader(
    "An Educational Support System for Teachers of Classes VI–VIII"
)

st.write(
    "This system supports teachers in question paper preparation, "
    "activity-based learning, assessment and HPC implementation."
)

st.divider()

# Sidebar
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

# Home Page
if menu == "Home":

    st.header("Welcome to the Educational Resource Generation System")

    st.write("Select a module from the navigation menu.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📄 Question Paper Generation")

    with col2:
        st.success("🎯 Activity Generation")

    with col3:
        st.warning("📊 Assessment and HPC Support")

    st.subheader("Target Classes")

    st.write("Class VI | Class VII | Class VIII")

    st.subheader("Subjects Covered")

    st.write(
        "English | Urdu | Mathematics | Science | Social Studies"
    )

# Other Modules
elif menu == "Question Paper Generator":
    st.header("Question Paper Generator")
    st.info("Question paper generation module will be developed here.")

elif menu == "Activity Generator":
    st.header("Activity Generator")
    st.info("Activity generation module will be developed here.")

elif menu == "Assessment Questions":
    st.header("Assessment Questions")
    st.info("Assessment question generation module will be developed here.")

elif menu == "Assessment Rubrics":
    st.header("Assessment Rubrics")
    st.info("Assessment rubric generation module will be developed here.")

elif menu == "HPC Support":
    st.header("Holistic Progress Card (HPC) Support")
    st.info("HPC support module will be developed here.")

elif menu == "Add Educational Content":
    st.header("Add Educational Content")

    content = st.text_area(
        "Enter Educational Content",
        height=200
    )

    if st.button("Save Content"):
        if content.strip():
            st.success("Content entered successfully.")
        else:
            st.warning("Please enter educational content.")
