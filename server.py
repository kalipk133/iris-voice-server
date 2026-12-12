from flask import Flask, request, send_file
from flask_cors import CORS
from TTS.api import TTS
import io, os

app = Flask(__name__)
CORS(app)

print("Loading XTTS model...")
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=False)
print("Model loaded")

@app.route("/")
def home():
    return "iris-voice-server is running - female + male ready"

@app.route("/speak", methods=["POST"])
def speak():
    data = request.get_json(force=True)
    text = data.get("text", "")
    voice = data.get("voice", "female")  # female ya male

    if not text:
        return {"error": "no text"}, 400

    if voice == "male":
        speaker_file = "male.wav"
    else:
        speaker_file = "female.wav"

    buf = io.BytesIO()
    # XTTS - nayi awaz banayega, purani wav play nahi karega
    # sirf isi awaz ko copy karke naya bolega
    tts.tts_to_file(
        text=text,
        speaker_wav=speaker_file,
        language="ur",
        file_path="temp.wav"
    )
    with open("temp.wav", "rb") as f:
        buf.write(f.read())
    buf.seek(0)
    return send_file(buf, mimetype="audio/wav", download_name="voice.wav")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
