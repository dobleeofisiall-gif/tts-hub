from flask import Flask, request, jsonify, render_template
import requests
from io import BytesIO
import uuid
import os

app = Flask(__name__, template_folder='../templates')

# Configuración API Keys
LMNT_API_KEY = "1fdc497ee58b4172aa9a0b82a3e14054"
LMNT_ENDPOINT = "https://api.lmnt.com/v1/ai/speech/bytes"
TTSMP3_ENDPOINT = "https://ttsmp3.com/makemp3_ai.php"

LMNT_VOICES = ["ansel", "autumn", "bella", "brandon", "cassian", "elowen", "evander", "huxley", "jacob", "juniper", "kennedy", "leah", "lucas", "morgan", "natalie", "nyssa", "ryan", "sadie", "stella", "tyler", "vesper", "violet", "warrick", "zain"]
GPT_VOICES = ["alloy", "ash", "coral", "echo", "fable", "onyx", "nova", "sage", "shimmer"]

def get_audio(text, voice):
    if voice in LMNT_VOICES:
        response = requests.post(LMNT_ENDPOINT, json={'text': text, 'voice': voice, 'language': 'auto'},
                                 headers={'X-API-Key': LMNT_API_KEY, 'Content-Type': 'application/json'})
        return response.content
    elif voice in GPT_VOICES:
        session = requests.Session()
        session.get("https://ttsmp3.com/ai")
        response = session.post(TTSMP3_ENDPOINT, data={"msg": text, "lang": voice, "source": "ttsmp3"})
        result = response.json()
        mp3 = session.get(result["URL"])
        return mp3.content
    return None

@app.route('/')
def index():
    return render_template('index.html', lmnt_voices=LMNT_VOICES, gpt_voices=GPT_VOICES)

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    mode = data.get('mode')
    combined_audio = BytesIO()
    
    if mode == 'single':
        text = data.get('text')
        voice = data.get('voice')
        audio = get_audio(text, voice)
        combined_audio.write(audio)
    else:
        parts = data.get('parts')
        for part in parts:
            audio = get_audio(part['text'], part['voice'])
            combined_audio.write(audio)
    return jsonify({'success': True, 'msg': 'Generación exitosa'})

if __name__ == '__main__':
    app.run(debug=True)
