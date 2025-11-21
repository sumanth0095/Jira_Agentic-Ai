import streamlit as st
import requests

st.title("💡 Agentic AI Test Case Generation Chatbot")

query = st.text_input("Ask something about Jira stories:")

if st.button("Submit"):
    if query.strip():
        response = requests.get("http://127.0.0.1:8000/health")
        st.write(response.json())
    else:
        st.warning("Please enter a query.")
