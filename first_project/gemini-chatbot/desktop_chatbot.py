import tkinter as tk
from tkinter import scrolledtext
from google import genai
from google.genai.errors import APIError
import threading

# --- Configuration ---
MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = "You are a friendly desktop assistant that specializes in Python and general coding questions. Be helpful and encouraging."
# ---------------------

class DesktopChatbot:
    """A Tkinter-based desktop chatbot powered by the Gemini API."""
    
    def __init__(self, master):
        self.master = master
        master.title("Gemini Desktop Chatbot")
        master.geometry("600x500") # Set initial window size

        # 1. Initialize Gemini Client and Chat Session
        try:
            self.client = genai.Client()
            self.chat_session = self.client.chats.create(
                model=MODEL_NAME,
                config={
                    "system_instruction": SYSTEM_PROMPT
                }
            )
        except Exception as e:
            error_message = f"ERROR: Failed to initialize Gemini Client.\nDetails: {e}"
            self.display_message("System", error_message)
            self.send_button.config(state=tk.DISABLED)
            return

        # --- UI Components ---
        
        # 2. Chat History Display Area
        self.chat_history = scrolledtext.ScrolledText(
            master, 
            state='disabled', 
            wrap=tk.WORD, 
            font=('Arial', 10)
        )
        self.chat_history.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Add a welcome message
        self.display_message("AI", "Hello! I'm your coding assistant. How can I help you today?")
        
        # 3. Input Frame (to hold the input field and button)
        input_frame = tk.Frame(master)
        input_frame.pack(padx=10, pady=(0, 10), fill=tk.X)

        # 4. User Input Field
        self.user_input = tk.Entry(
            input_frame, 
            font=('Arial', 11)
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Bind the Enter key to the send_message method
        self.user_input.bind("<Return>", lambda event: self.send_message())

        # 5. Send Button
        self.send_button = tk.Button(
            input_frame, 
            text="Send", 
            command=self.send_message
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Set focus to the input field when the app starts
        self.user_input.focus_set()

    def display_message(self, sender, message):
        """Helper function to format and display messages in the chat history area."""
        self.chat_history.config(state='normal')
        
        if sender == "AI":
            tag = 'ai_msg'
            self.chat_history.insert(tk.END, f"{sender}: ", 'ai_tag')
        elif sender == "System":
            tag = 'system_msg'
            self.chat_history.insert(tk.END, f"--- {sender} ---\n", 'system_tag')
        else: # User
            tag = 'user_msg'
            self.chat_history.insert(tk.END, f"{sender}: ", 'user_tag')
            
        self.chat_history.insert(tk.END, f"{message}\n\n", tag)
        self.chat_history.config(state='disabled')
        # Auto-scroll to the bottom
        self.chat_history.yview(tk.END)

    def send_message(self):
        """Retrieves user input, displays it, and starts a thread to get the AI response."""
        user_query = self.user_input.get().strip()
        if not user_query:
            return

        # 1. Display user message and clear input field
        self.display_message("You", user_query)
        self.user_input.delete(0, tk.END)
        
        # 2. Disable input/button while waiting for response
        self.send_button.config(state=tk.DISABLED)
        self.user_input.config(state=tk.DISABLED)

        # 3. Start a new thread for the API call 
        # API calls can block the UI, so threading is essential for desktop apps.
        threading.Thread(target=self._get_ai_response, args=(user_query,)).start()

    def _get_ai_response(self, prompt):
        """Handles the actual API call in a separate thread."""
        try:
            # Send message using the persistent chat session (handles memory)
            response = self.chat_session.send_message(prompt)
            ai_response = response.text
            
        except APIError as e:
            ai_response = f"API Error: Failed to get response. Details: {e}"
        except Exception as e:
            ai_response = f"Unexpected Error: {e}"

        # 4. Update the UI from the main thread (required by Tkinter)
        self.master.after(0, lambda: self._update_ui_after_response(ai_response))

    def _update_ui_after_response(self, ai_response):
        """Displays the AI response and re-enables controls."""
        self.display_message("AI", ai_response)
        
        # Re-enable input/button
        self.send_button.config(state=tk.NORMAL)
        self.user_input.config(state=tk.NORMAL)
        self.user_input.focus_set()


# --- Main Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = DesktopChatbot(root)
    root.mainloop()