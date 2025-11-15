import streamlit as st
from google import genai
from google.genai.errors import APIError
import os

# --- Configuration ---
MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = "You are a friendly and helpful programming assistant designed for beginners. Keep your answers clear, concise, and encouraging."
# ---------------------

# ----------------------------------------------------
# 1. Use st.cache_resource to create and persist the client
# The @st.cache_resource decorator ensures this function only runs once
@st.cache_resource
def get_gemini_client():
    """Initializes and caches the Gemini client."""
    try:
        # Client creation will only happen on the first run
        return genai.Client()
    except Exception as e:
        # Handle key errors or initialization problems here
        st.error(f"Error: Failed to initialize the Gemini Client.")
        st.warning("Please ensure the GEMINI_API_KEY environment variable is set correctly.")
        st.stop()
        
client = get_gemini_client()
# ----------------------------------------------------

# --- Streamlit UI Setup ---
st.set_page_config(page_title="Beginner AI Assistant", layout="wide")
st.title("🤖 Beginner Generative AI Chatbot")
st.caption(f"Powered by Google Gemini ({MODEL_NAME})")

# --- Conversation Memory Management ---
# Use Streamlit's session_state to store the chat history.
# Check if the chat session object exists in the session state.
if "chat_session" not in st.session_state:
    # If not, create a new chat session with system instructions
    try:
        st.session_state.chat_session = client.chats.create(
            model=MODEL_NAME,
            config={
                "system_instruction": SYSTEM_PROMPT
            }
        )
    except Exception as e:
        st.error(f"Error creating chat session: {e}")
        st.stop()

# --- Display Conversation History (FIXED) ---
# Iterate through the history and display messages
for message in st.session_state.chat_session.get_history():
    # Determine the role for display
    role = "user" if message.role == "user" else "assistant"
    
    # Extract the text content from the first 'part' of the message
    # We assume simple text-only chats, so we look at the first part.
    # The 'parts' list contains the actual data (text, images, etc.)
    message_text = ""
    if message.parts and hasattr(message.parts[0], 'text'):
        message_text = message.parts[0].text
    
    if message_text:
        with st.chat_message(role):
            st.markdown(message_text)

# --- User Input and Response Generation ---
# Get user input from the chat input box
if prompt := st.chat_input("Ask me a coding question..."):
    # 1. Display the user's message immediately
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate the response
    try:
        with st.chat_message("assistant"):
            # Use st.spinner for a loading indicator while waiting for the API
            with st.spinner("Thinking..."):
                # Send message using the persistent chat session
                response = st.session_state.chat_session.send_message(prompt)
                
                # Display the response text
                st.markdown(response.text)
                
    except APIError as e:
        st.error(f"An API Error occurred: {e}")
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")