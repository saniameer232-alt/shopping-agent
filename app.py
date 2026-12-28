import os
import uuid
import requests
import streamlit as st

API_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Shopping Agent",
    page_icon="🛍️",
    layout="centered"
)

st.title("🛍️ Conversational Shopping Agent")
st.write("Your AI-powered personal shopping assistant.")

WELCOME = (
    "Hi! Tell me what you're looking for, for example: "
    "'a lightweight waterproof running shoe under $80'."
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": WELCOME}
    ]

if st.sidebar.button("New conversation"):
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = [
        {"role": "assistant", "content": WELCOME}
    ]
    st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("What are you shopping for?"):
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Finding the best products for you..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "message": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=120
                )

                response.raise_for_status()
                reply = response.json()["reply"]

            except requests.RequestException as e:
                reply = f"Backend connection error: {e}"

            except (ValueError, KeyError):
                reply = "Sorry, the backend returned an invalid response."

            st.markdown(reply)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply}
    )
