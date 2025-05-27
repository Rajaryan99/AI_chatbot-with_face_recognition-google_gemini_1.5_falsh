from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import google.generativeai as genai
from dotenv import load_dotenv
import os
from face_auth import FaceAuth
import time


# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

# Initialize face authentication
face_auth = FaceAuth()

@app.route('/')
def index():
    if not session.get('authenticated'):
        return render_template('welcome.html')
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/authenticate', methods=['POST'])
def authenticate():
    detected_name = face_auth.verify_face()
    if detected_name:
        session['authenticated'] = True
        session['user_name'] = detected_name
        return jsonify({
            'status': 'success',
            'message': f'Welcome {detected_name}! Please wait while we redirect you...',
            'name': detected_name
        })
    return jsonify({'status': 'error', 'message': 'Face not recognized'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '') 
        
        if not user_message:
            return jsonify({
                'status': 'error',
                'message': 'No message provided'
            }), 400

        # Generate response using Gemini
        response = model.generate_content(user_message)
        
        return jsonify({
            'status': 'success',
            'response': response.text
        })
        
    except Exception as e:
        app.logger.error(f"Chat API Error: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': f"An error occurred: {str(e)}"
        }), 500

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/register_face', methods=['POST'])
def register_face():
    try:
        username = request.form.get('username')
        if not username:
            return jsonify({'status': 'error', 'message': 'Username is required'})
        
        if 'image' not in request.files:
            return jsonify({'status': 'error', 'message': 'No image uploaded'})
            
        image_file = request.files['image']
        if image_file:
            # Save the uploaded image
            filename = f"{username}.jpg"
            filepath = os.path.join('authorized_faces', filename)
            image_file.save(filepath)
            
            # Update face auth
            face_auth.load_known_faces()  # Reload faces to include new one
            
            return jsonify({
                'status': 'success',
                'message': f'User {username} registered successfully!'
            })
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    # Add debug logging
    import logging
    logging.basicConfig(level=logging.DEBUG)
    app.logger.setLevel(logging.DEBUG)
    
    app.run(debug=True)