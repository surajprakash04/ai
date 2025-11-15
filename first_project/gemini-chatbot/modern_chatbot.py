import customtkinter as ctk
import tkinter as tk
from tkinter import scrolledtext
from google import genai
from google.genai.errors import APIError
import threading

# --- Configuration ---
MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = "You are a friendly desktop assistant that specializes in Python and general coding questions. Be helpful and encouraging."
# ---------------------

# Configure CustomTkinter appearance
ctk.set_appearance_mode("System")  # Options: "System", "Dark", "Light"
ctk.set_default_color_theme("blue") # Options: "blue", "dark-blue", "green"

class ModernChatbotApp(ctk.CTk):
    """A CustomTkinter-based modern desktop chatbot."""
    
    def __init__(self):
        super().__init__()
        
        self.title("Gemini AI Chatbot")
        self.geometry("700x550") # Set initial window size
        
        # Configure grid system for responsiveness (optional but good practice)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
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
            return

        # --- UI Components ---
        
        # 2. Chat History Display Area (Use ScrolledText for simplicity of displaying content)
        # Note: We use the standard tkinter ScrolledText inside a CTkFrame for better integration
        self.chat_frame = ctk.CTkFrame(self)
        self.chat_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="nsew")
        
        self.chat_history = scrolledtext.ScrolledText(
            self.chat_frame, 
            state='disabled', 
            wrap=tk.WORD, 
            font=('Arial', 10),
            bg=ctk.ThemeManager.theme['CTkFrame']['fg_color'][0],
            fg=ctk.ThemeManager.theme['CTkLabel']['text_color'][0],
            insertbackground=ctk.ThemeManager.theme['CTkEntry']['fg_color'][0],
            relief=tk.FLAT # Removes the standard border
        )
        self.chat_history.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Set simple tags for coloring messages (requires standard Tkinter tag configuration)
        self.chat_history.tag_config('user_tag', foreground=ctk.ThemeManager.theme['CTkButton']['fg_color'][0], font=('Arial', 10, 'bold'))
        self.chat_history.tag_config('ai_tag', foreground=ctk.ThemeManager.theme['CTkEntry']['placeholder_text_color'][0], font=('Arial', 10, 'bold'))
        self.chat_history.tag_config('system_tag', foreground='red', font=('Arial', 10, 'bold'))
        
        # Add a welcome message
        self.display_message("AI", "Hello! I'm your modern coding assistant. Ask me anything!")

        # 3. Input Frame
        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        # 4. User Input Field (CTkEntry)
        self.user_input = ctk.CTkEntry(
            input_frame, 
            placeholder_text="Type your message here...", 
            font=('Arial', 11),
            height=30 # Set a modern height
        )
        self.user_input.grid(row=0, column=0, sticky="ew", padx=(10, 5), pady=10)
        
        # Bind the Enter key to the send_message method
        self.user_input.bind("<Return>", lambda event: self.send_message())

        # 5. Send Button (CTkButton)
        self.send_button = ctk.CTkButton(
            input_frame, 
            text="Send", 
            command=self.send_message,
            width=80 # Set a fixed width for the button
        )
        self.send_button.grid(row=0, column=1, padx=(0, 10), pady=10)
        
        self.user_input.focus_set()

    def display_message(self, sender, message):
        """Helper function to format and display messages."""
        self.chat_history.config(state='normal')
        
        if sender == "AI":
            self.chat_history.insert(tk.END, f"{sender}: ", 'ai_tag')
        elif sender == "System":
            self.chat_history.insert(tk.END, f"--- {sender} ---\n", 'system_tag')
        else: # User
            self.chat_history.insert(tk.END, f"{sender}: ", 'user_tag')
            
        self.chat_history.insert(tk.END, f"{message}\n\n")
        self.chat_history.config(state='disabled')
        self.chat_history.yview(tk.END) # Auto-scroll to the bottom

    def send_message(self):
        """Retrieves user input, displays it, and starts a thread for the AI response."""
        # This function remains largely the same, but uses CTk widgets
        user_query = self.user_input.get().strip()
        if not user_query:
            return

        self.display_message("You", user_query)
        self.user_input.delete(0, tk.END)
        
        # Disable input/button while waiting
        self.send_button.configure(state=tk.DISABLED)
        self.user_input.configure(state=tk.DISABLED)
        
        # Start threading for the API call
        threading.Thread(target=self._get_ai_response, args=(user_query,)).start()

    def _get_ai_response(self, prompt):
        """Handles the actual API call in a separate thread."""
        try:
            response = self.chat_session.send_message(prompt)
            ai_response = response.text
        except APIError as e:
            ai_response = f"API Error: Failed to get response. Details: {e}"
        except Exception as e:
            ai_response = f"Unexpected Error: {e}"

        # Update the UI from the main thread
        self.after(0, lambda: self._update_ui_after_response(ai_response))

    def _update_ui_after_response(self, ai_response):
        """Displays the AI response and re-enables controls."""
        self.display_message("AI", ai_response)
        
        # Re-enable input/button
        self.send_button.configure(state=tk.NORMAL)
        self.user_input.configure(state=tk.NORMAL)
        self.user_input.focus_set()


# --- Main Execution ---
if __name__ == "__main__":
    app = ModernChatbotApp()
    app.mainloop()