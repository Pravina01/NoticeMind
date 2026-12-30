
import streamlit as st
import json
from agent import get_urgency

from agent import (
    extract_pdf_text,
    analyze_notice,
    answer_question,
    match_student,
    get_urgency
)

from database import (
    create_tables,
    get_notices,
    get_tasks,
    update_task,
    save_notice
)

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="NoticeMind",
    page_icon="🎓",
    layout="wide"
)

create_tables()

# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("🎓 NoticeMind")
st.sidebar.caption("College Notice Intelligence Agent")

st.sidebar.markdown("---")
st.sidebar.subheader("👨‍🎓 Student Profile")

student_department = st.sidebar.text_input(
    "Your Department",
    placeholder="Example: AIDS"
)

student_year = st.sidebar.selectbox(
    "Your Year",
    [
        "Select Year",
        "1st Year",
        "2nd Year",
        "3rd Year",
        "4th Year"
    ]
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Notifications",
        "Action Planner",
        "Ask Notice AI"
    ]
)

# --------------------------------
# PDF UPLOAD
# --------------------------------

st.sidebar.markdown("---")
st.sidebar.subheader("📤 Upload Notice")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF notice",
    type=["pdf"]
)

if uploaded_file is not None:

    st.sidebar.success(
        f"Selected: {uploaded_file.name}"
    )

    if st.sidebar.button("🤖 Analyze Notice"):

        try:

            with st.spinner("Extracting PDF text..."):

                text = extract_pdf_text(uploaded_file)

            if not text.strip():

                st.sidebar.error(
                    "No readable text found in PDF."
                )

            else:

                with st.spinner("Gemini AI is analyzing..."):

                    result = analyze_notice(text)

                with st.spinner("Saving notice..."):

                    save_notice(
                        result,
                        uploaded_file.name
                    )

                st.session_state["analysis_result"] = result

                st.sidebar.success(
                    "Notice analyzed and saved successfully!"
                )

                st.rerun()

        except Exception as e:

            st.sidebar.error(
                f"Error processing PDF: {e}"
            )

# --------------------------------
# DATABASE INFORMATION
# --------------------------------

notices = get_notices()
tasks = get_tasks()



# --------------------------------
# PERSONALIZED NOTICE FILTER
# --------------------------------

personalized_notices = []

if student_department.strip():

    for notice in notices:

        is_relevant = match_student(
            notice,
            student_department,
            student_year
        )

        if is_relevant:
            personalized_notices.append(notice)

else:

    personalized_notices = notices


# --------------------------------
# LATEST AI ANALYSIS
# --------------------------------

if "analysis_result" in st.session_state:

    st.subheader("🤖 Latest AI Analysis")

    st.json(st.session_state["analysis_result"])

    if st.button("Close Analysis"):

        del st.session_state["analysis_result"]

        st.rerun()

# --------------------------------
# DASHBOARD
# --------------------------------


if page == "Dashboard":

    st.title("🎓 NoticeMind Dashboard")

    st.write(
        "Welcome to your College Notice Intelligence System!"
    )

    # Notice statistics
    total = len(notices)

    important = sum(
        1 for n in notices
        if (n["importance"] or "").lower() == "high"
    )

    # Task statistics
    total_tasks = len(tasks)

    pending = sum(
        1 for t in tasks
        if t["status"] == "Pending"
    )

    completed = sum(
        1 for t in tasks
        if t["status"] == "Completed"
    )

    completion = (
        (completed / total_tasks) * 100
        if total_tasks > 0 else 0
    )

    # Dashboard metrics
    st.subheader("📊 Notice Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Notices", total)
    col2.metric("Important Notices", important)
    col3.metric("Total Tasks", total_tasks)

    st.subheader("✅ Task Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric("Pending Tasks", pending)
    col2.metric("Completed Tasks", completed)
    col3.metric(
        "Completion",
        f"{completion:.1f}%"
    )

    st.progress(completion / 100)

    # Personalized notices
    st.subheader("🎯 Notices For You")

    if personalized_notices:

        for notice in personalized_notices[:5]:

            with st.container(border=True):

                st.write("**" + notice["title"] + "**")
                st.write("Category:", notice["category"])
                st.write("Department:", notice["department"])
                st.write("Importance:", notice["importance"])

    else:

        st.warning(
            "No notices found for your department."
        )

# --------------------------------
# MY NOTIFICATIONS
# --------------------------------


elif page == "My Notifications":

    st.title("📢 My Notifications")

    if personalized_notices:

        # Search box
        st.subheader("🔍 Search & Filter Notices")

        search_text = st.text_input(
            "Search notice",
            placeholder="Enter notice title or keyword..."
        )

        # Category filter
        categories = sorted(set(
            n["category"] or "Other"
            for n in personalized_notices
        ))

        category_options = ["All Categories"] + categories

        selected_category = st.selectbox(
            "Filter by Category",
            category_options
        )

        # Importance filter
        importance_options = [
            "All",
            "High",
            "Normal",
            "Low"
        ]

        selected_importance = st.selectbox(
            "Filter by Importance",
            importance_options
        )

        # Apply filters
        filtered_notices = []

        for notice in personalized_notices:

            title = notice["title"] or ""
            summary = notice["summary"] or ""
            category = notice["category"] or "Other"
            importance = notice["importance"] or ""

            search_match = (
                search_text.lower() in title.lower()
                or search_text.lower() in summary.lower()
            )

            category_match = (
                selected_category == "All Categories"
                or category == selected_category
            )

            importance_match = (
                selected_importance == "All"
                or importance.lower() == selected_importance.lower()
            )

            if search_match and category_match and importance_match:
                filtered_notices.append(notice)

        st.write(
            f"Found {len(filtered_notices)} notice(s)"
        )

        # Display filtered notices
        if filtered_notices:

            for notice in filtered_notices:

                with st.expander(notice["title"]):

                    st.write("**Category:**", notice["category"])
                    st.write("**Summary:**", notice["summary"])
                    st.write("**Department:**", notice["department"])
                    st.write("**Year:**", notice["year"])

                    st.write(
                        "**Deadline:**",
                        notice["deadline"] or "Not specified"
                    )

                    st.write(
                        "**Event Date:**",
                        notice["event_date"] or "Not specified"
                    )

                    st.write("**Eligibility:**", notice["eligibility"])
                    st.write("**Importance:**", notice["importance"])

                    st.write("**Required Actions:**")

                    try:
                        actions = json.loads(
                            notice["required_actions"] or "[]"
                        )

                        for action in actions:
                            st.write("- ", action)

                    except (json.JSONDecodeError, TypeError):
                        st.write("No actions available.")

        else:

            st.warning("No notices match your search or filters.")

    else:

        st.info("No relevant notifications found.")


# --------------------------------
# ACTION PLANNER
# --------------------------------

elif page == "Action Planner":

    st.title("✅ Action Planner")

    # Task Progress Tracker

    total_tasks = len(tasks)

    completed_tasks = sum(
        1 for task in tasks
        if task["status"] == "Completed"
    )

    pending_tasks = total_tasks - completed_tasks

    progress = (
        completed_tasks / total_tasks
        if total_tasks > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total_tasks)
    col2.metric("Completed Tasks", completed_tasks)
    col3.metric("Pending Tasks", pending_tasks)

    st.subheader("📊 Overall Progress")

    st.progress(progress)

    st.write(
        f"{completed_tasks} out of {total_tasks} tasks completed"
    )

    # Display Tasks

    if tasks:

        for task in tasks:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.write("**Task:**", task["task"])

                    deadline = task["deadline"] or ""

                    st.write(
                        "**Deadline:**",
                        deadline if deadline else "Not specified"
                    )

                    urgency = get_urgency(deadline)

                    if urgency == "Critical":
                        st.error("🔴 Critical: Deadline is very near!")

                    elif urgency == "Upcoming":
                        st.warning("🟡 Upcoming: Deadline is approaching!")

                    elif urgency == "Normal":
                        st.success("🟢 Normal")

                    elif urgency == "Past deadline":
                        st.error("⚠️ Past deadline")

                    else:
                        st.info("ℹ️ Date not specified")

                with col2:

                    status = st.selectbox(
                        "Status",
                        ["Pending", "Completed"],
                        index=(
                            0 if task["status"] == "Pending"
                            else 1
                        ),
                        key=f"task_{task['id']}"
                    )

                    if status != task["status"]:

                        update_task(task["id"], status)

                        st.rerun()

    else:

        st.info("No tasks available.")

# --------------------------------
# ASK NOTICE AI
# --------------------------------

elif page == "Ask Notice AI":

    st.title("🤖 Ask NoticeMind AI")

    st.write("Ask questions about your saved college notices!")

    if not notices:

        st.info("Please upload a college notice first.")

    else:

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.write(message["content"])

        question = st.chat_input(
            "Ask something about your college notices..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):

                with st.spinner("NoticeMind is thinking..."):

                    try:

                        answer = answer_question(
                            question,
                            notices
                        )

                        st.write(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(f"Unable to answer: {e}")
