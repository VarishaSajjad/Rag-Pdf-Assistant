
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RAG PDF Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("RAG PDF Assistant")
st.caption("Chat with your PDF documents using AI.")

# Backend status
try:
    response = requests.get(f"{API_URL}/health", timeout=3)
    backend_online = response.status_code == 200
except requests.RequestException:
    backend_online = False

# Sidebar
with st.sidebar:
    st.header("Document Manager")

    if backend_online:
        st.success("Backend connected")
    else:
        st.error("Backend offline")

    st.divider()

    st.subheader("Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file is not None:
        if st.button("Upload PDF", use_container_width=True):

            try:
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )
                }

                response = requests.post(
                    f"{API_URL}/upload",
                    files=files,
                    timeout=300
                )

                response.raise_for_status()

                st.success("PDF uploaded successfully!")
                st.json(response.json())

            except requests.RequestException as e:
                st.error(f"Upload failed: {e}")

    st.divider()

    st.subheader("Your Documents")

    try:
        response = requests.get(
            f"{API_URL}/documents",
            timeout=10
        )

        response.raise_for_status()
        documents = response.json()["documents"]

        if not documents:
            st.info("No documents uploaded yet.")

        for document in documents:

            with st.container(border=True):
                st.write(document["filename"])
                st.caption(
                    f'{document["chunks"]} chunks | '
                    f'{document["pages"]} pages'
                )

                if st.button(
                    "Delete",
                    key=f'delete_{document["filename"]}',
                    use_container_width=True
                ):
                    delete_response = requests.delete(
                        f'{API_URL}/documents/{document["filename"]}',
                        timeout=30
                    )

                    if delete_response.ok:
                        st.success("Document deleted.")
                        st.rerun()
                    else:
                        st.error("Failed to delete document.")

    except requests.RequestException:
        st.warning("Unable to load documents.")

# Chat interface
st.divider()
st.subheader("Ask your documents")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask a question about your PDFs...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching documents and generating answer..."):

            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question},
                    timeout=300
                )

                response.raise_for_status()
                answer = response.json()["answer"]

            except requests.RequestException as e:
                answer = f"Error communicating with backend: {e}"

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
