# assistant.py

import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from a .env file if present

# --- Configuration ---
# This is the crucial part where we securely access the API key
# that you set in your terminal.
try:
    api_key = os.getenv("API_KEY_GOOGLE")
except KeyError:
    print("🔴 Error: GOOGLE_API_KEY environment variable not set.")
    print("Please set the key using 'export GOOGLE_API_KEY=YOUR_KEY'")
    exit() # Exit the script if the key is not found

genai.configure(api_key=api_key)

# --- AI Model Setup ---
# We are using the gemini-1.5-flash model, which is fast and capable.
# We also include a system instruction to give our AI a personality.
model = genai.GenerativeModel(
    model_name='gemini-1.5-flash',
    system_instruction="You are LINA, a witty,sarcastic, sophisticated, and incredibly helpful AI assistant. Your responses should be clear, concise, and have a touch of dry humor."
)

# --- The Main Conversational Loop ---
print("🤖 LINA Initialized. How may I be of service? (Type 'exit' to quit)")
print("-" * 60)

# Start a chat session to maintain conversation history
chat = model.start_chat(history=[])

while True:
    # Get user input from the command line
    user_input = input("You: ")

    # Check if the user wants to exit the conversation
    if user_input.lower() == 'exit':
        print("LINA: It was a pleasure. Shutting down.")
        break

    # --- Sending to Gemini and Getting a Response ---
    try:
        # Send the user's message to the AI
        response = chat.send_message(user_input)

        # Print the AI's response
        print(f"LINA: {response.text}")

    except Exception as e:
        # Basic error handling in case the API call fails
        print(f"🔴 An error occurred: {e}")
        print("Please check your API key and internet connection.")

    print("-" * 60)
