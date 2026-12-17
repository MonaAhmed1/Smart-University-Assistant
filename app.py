"""Streamlit interface. Run with: streamlit run app.py"""
import os

import streamlit as st  # type: ignore[import-not-found]
from dotenv import load_dotenv

from src import ai_tools, student_analyzer as sa
from src.ai_assistant import AssistantError, ask
from src.cost_tracker import CostTracker
from src.document_processor import load_chunks, save_upload
from src.rag_engine import Retriever

load_dotenv()
st.set_page_config(page_title="Smart University Assistant", page_icon="🎓", layout="wide")


def price(name):
    try:
        return max(float(os.getenv(name, "0")), 0.0)
    except ValueError:
        return 0.0


state = st.session_state
if "tracker" not in state:
    state.tracker = CostTracker(price("INPUT_PRICE_PER_1M"), price("OUTPUT_PRICE_PER_1M"))
    state.history = []
tracker = state.tracker

st.sidebar.title("🎓 Smart University Assistant")
page = st.sidebar.radio("Go to", ["Chatbot", "Documents", "Student analytics", "Academic tools"])
st.sidebar.caption("All university and student data is fictional.")
usage_panel = st.sidebar.container()
st.title(page)

try:
    students = sa.load_students()
except (OSError, ValueError) as error:
    st.error(f"Could not load data/students.csv: {error}")
    st.stop()
chunks = load_chunks()

if page == "Chatbot":
    if st.button("Clear conversation"):
        state.history = []
    for message in state.history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("note"):
                st.caption(message["note"])
    if question := st.chat_input("Ask about exams, registration, grades..."):
        st.chat_message("user").markdown(question)
        try:
            with st.spinner("Searching university documents..."):
                answer, sources, used = ask(question, state.history, Retriever(chunks),
                                            students, tracker)
            note = "Sources consulted: " + (", ".join(sources) or "none")
            if used:
                note += " | Tools used: " + ", ".join(used)
            state.history += [{"role": "user", "content": question},
                              {"role": "assistant", "content": answer, "note": note}]
            with st.chat_message("assistant"):
                st.markdown(answer)
                st.caption(note)
        except AssistantError as error:
            st.error(str(error))

elif page == "Documents":
    upload = st.file_uploader("Add a university document", type=["pdf", "txt", "docx"])
    if upload and st.button("Add to knowledge base"):
        try:
            save_upload(upload.name, upload.getvalue())
            st.success("Document added. It is searchable now.")
            chunks = load_chunks()
        except ValueError as error:
            st.error(str(error))
    st.metric("Text chunks indexed", len(chunks))
    for name in sorted({c["source"] for c in chunks}):
        with st.expander(name):
            st.text("\n\n".join(c["text"] for c in chunks if c["source"] == name))

elif page == "Student analytics":
    stats = sa.class_statistics(students)
    summary = sa.summarise_students(students)
    top = stats["top_student"]
    for column, (label, value) in zip(st.columns(4), [
            ("Students", stats["students"]), ("Class average", stats["class_average"]),
            ("Failed students", len(stats["failed"])),
            (f"Top: {top['student_name']}", round(top["average"], 1))]):
        column.metric(label, value)
    left, right = st.columns(2)
    left.subheader("Grade distribution")
    left.bar_chart(summary["grade"].value_counts().reindex(list("ABCDF"), fill_value=0))
    right.subheader("Pass and fail")
    right.bar_chart(summary["status"].value_counts())
    st.subheader("Student performance")
    st.bar_chart(summary, x="student_name", y="average")
    st.subheader("Records")
    search = st.text_input("Search by name or ID")
    courses = st.multiselect("Course", sorted(students["course"].unique()))
    statuses = st.multiselect("Status", ["Pass", "Fail"])
    view = students
    if search:
        view = view[(view["student_name"] + " " + view["student_id"]).str.contains(
            search, case=False, regex=False)]
    if courses:
        view = view[view["course"].isin(courses)]
    if statuses:
        view = view[view["status"].isin(statuses)]
    st.dataframe(view, hide_index=True)
    st.subheader("Failed students")
    st.dataframe(stats["failed"], hide_index=True)
    st.subheader("Statistical summary")
    st.dataframe(students[[*sa.MARKS, "total"]].describe().round(2))

else:
    student_id = st.text_input("Student ID", placeholder="S001")
    for column, (label, tool) in zip(st.columns(2), [
            ("Calculate average", ai_tools.calculate_student_average),
            ("Check passing status", ai_tools.check_passing_status)]):
        if column.button(label):
            column.json(tool(student_id, students))

with usage_panel:
    st.subheader("API usage")
    st.metric("Tokens, last interaction", tracker.last_tokens)
    st.metric("Input tokens, session", tracker.input_tokens)
    st.metric("Output tokens, session", tracker.output_tokens)
    st.metric("Total tokens, session", tracker.total_tokens)
    if tracker.input_price or tracker.output_price:
        st.metric("Estimated cost (USD)", f"${tracker.cost:.6f}")
    else:
        st.caption("Estimated cost: set token prices in .env")
