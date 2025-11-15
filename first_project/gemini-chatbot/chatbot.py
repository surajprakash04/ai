import os
from google import genai
from google.genai.errors import APIError

# --- Configuration ---
# The client automatically picks up the GEMINI_API_KEY environment variable.
try:
    client = genai.Client()
except Exception as e:
    print("Error initializing Gemini Client. Make sure your GEMINI_API_KEY is set correctly.")
    print(f"Details: {e}")
    exit()

# Use a model suitable for chat, like gemini-2.5-flash
MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = "You are a friendly and helpful programming assistant. Keep your answers concise and encouraging for a beginner."
# ---------------------

def run_chatbot():
    """
    Main function to run the console chatbot.
    """
    print("🤖 Welcome to your Generative AI Chatbot!")
    print("Type 'quit' or 'exit' to end the session.")
    print("-" * 50)
    
    # 1. Start a Chat Session (This handles the memory/history)
    # The system instruction sets the initial personality/role.
    chat = client.chats.create(
        model=MODEL_NAME,
        config={
            "system_instruction": SYSTEM_PROMPT
        }
    )

    while True:
        # 2. Get User Input
        user_input = input("You: ").strip()

        if user_input.lower() in ["quit", "exit"]:
            print("\nGoodbye! Happy coding!")
            break

        if not user_input:
            continue

        try:
            # 3. Send Message and Get Generative Response
            # The .send_message() method automatically sends the conversation history.
            response = chat.send_message(user_input)
            
            # 4. Print the Model's Response
            print(f"AI: {response.text}")
            
        except APIError as e:
            print(f"An API Error occurred: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            break

# Execute the chatbot function
if __name__ == "__main__":
    run_chatbot()