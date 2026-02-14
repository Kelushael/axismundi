from flask import Flask, send_from_directory
from flask_socketio import SocketIO
from flask_cors import CORS
import os
import requests
import json
from accessmundi import config
from accessmundi.core import execute_tool_command 

# --- Basic Setup ---
app = Flask(__name__, static_folder='seraphic_frontend/dist')
CORS(app) # Allow cross-origin requests for development
socketio = SocketIO(app, cors_allowed_origins="*")

# --- Venice AI Integration ---
# Load the key from a secure place or environment variable in a real app
# For now, we'll use the one you provided.
VENICE_API_KEY = "VENICE-ADMIN-KEY-1I9pVQzYQdAX96j1H7K0BHgn8IkXInbLAgwS0ziiPo"
VENICE_API_URL = "https://api.venice.ai/api/v1/chat/completions"

# --- SocketIO Event Handlers ---
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    socketio.emit('response', {'type': 'system', 'message': 'Connection to Axis Mundi Core confirmed.'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('chat_message')
def handle_chat_message(data):
    user_input = data.get('message', '')
    if not user_input:
        return

    # --- Local Slash Command Handling (Optional, can be offloaded to AI) ---
    if user_input.startswith('/'):
        # For now, we'll let the AI handle these to keep server simple
        pass

    # --- THE TRANSMISSION TO VENICE AI ---
    socketio.emit('response', {'type': 'system', 'message': '...transmitting to Venice AI...'})
    
    headers = {
        "Authorization": f"Bearer {VENICE_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "venice-uncensored",
        "messages": [
            {"role": "user", "content": user_input}
        ]
    }

    try:
        res = requests.post(VENICE_API_URL, json=payload, headers=headers)
        
        if res.status_code == 200:
            response_data = res.json()
            
            # Extract the AI's response content
            if response_data.get("choices") and len(response_data["choices"]) > 0:
                ai_content = response_data["choices"][0].get("message", {}).get("content", "")
                
                # TODO: Implement logic to detect if the response is a tool command
                # For now, we just send back the text.
                
                socketio.emit('response', {'type': 'output', 'message': ai_content})
            else:
                socketio.emit('response', {'type': 'error', 'message': 'Received an empty or invalid response from Venice AI.'})

        else:
            error_message = f"ERROR {res.status_code}: {res.text}"
            socketio.emit('response', {'type': 'error', 'message': error_message})

    except Exception as e:
        socketio.emit('response', {'type': 'error', 'message': f"An unexpected network error occurred: {e}"})

# --- Static File Serving ---
# This serves the built React app
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

# --- Main Execution ---
if __name__ == '__main__':
    print("✨ Axis Mundi Sovereign Server is ONLINE ✨")
    print("Run the frontend with 'npm run dev' and open your browser.")
    socketio.run(app, port=5000)
