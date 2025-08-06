import os
from flask import Flask, request, jsonify, render_template
from openai import OpenAI

# --- 1. INITIALIZATION ---
app = Flask(__name__)

# --- This securely gets your API key from Render's settings ---
API_KEY = os.environ.get("OPENROUTER_API_KEY")

# Initialize the client to talk to OpenRouter
if not API_KEY:
    print("WARNING: API Key is not set.")
    client = None
else:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY
    )
    print("OpenRouter client initialized successfully.")

# --- 2. DEFINE THE CHATBOT LOGIC ---
def ask_general_ai(user_query):
    """Asks the general purpose AI model via OpenRouter."""
    if not client:
        return "Chatbot is not configured. The API key is missing."
    
    try:
        response = client.chat.completions.create(
            model="deepseek/deepseek-chat", 
            messages=[
                {"role": "system", "content": "You are a helpful and friendly university assistant. You are guiding a student from Chandigarh University."},
                {"role": "user", "content": user_query}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"An error occurred with the OpenRouter API: {e}")
        return "I'm having trouble connecting to my advanced knowledge circuits right now."

# --- 3. CREATE THE WEB API AND FRONTEND ---
@app.route('/')
def home():
    """Renders the chat interface."""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """Handles the main chat logic."""
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "Please enter a message."})

    # --- NEW: Check for questions about who made the chatbot ---
    user_message_lower = user_message.lower()
    creator_keywords = ["who made you", "creator", "developer", "who created you", "who are your creators"]
    
    if any(keyword in user_message_lower for keyword in creator_keywords):
        response = "I was created by Shubham, Aditya, Suhani, and Ruhani, with the great contribution of Shubham."
    else:
        # If it's not about the creator, ask the general AI
        response = ask_general_ai(user_message)

    return jsonify({"response": response})

if __name__ == '__main__':
    app.run(debug=True)
