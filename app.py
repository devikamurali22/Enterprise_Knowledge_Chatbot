import streamlit as st
from src.config import DATA_DIR, CHROMA_DIR
from src.vector_store import build_index, get_collection
from src.answer_engine import generate_answer, NOT_FOUND


st.set_page_config(page_title="Enterprise Knowledge Assistant", layout="wide")

st.title("Enterprise Knowledge Assistant")
st.write("Ask questions about projects,resumes and budgets.")

query = st.text_input("Ask a question")


if st.button("Submit") or query:
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        result = generate_answer(query.strip())
        st.subheader("Answer")
        if result["answer"] == NOT_FOUND:
            st.warning(NOT_FOUND)
        else:
            st.markdown(result["answer"])
            st.subheader("Citations")
            for source in result["citations"]:
                st.write(f"- `{source}`")

        
