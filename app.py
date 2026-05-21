from flask import Flask, request, Response, send_file
import os
import tempfile
from groq import Groq
import groq as groq_module

app = Flask(__name__, static_folder='static')

# Initialize client using environment variable GROQ_API_KEY.
client = Groq(api_key=os.environ.get('GROQ_API_KEY'))


@app.route('/')
def index():
    return send_file(os.path.join(app.static_folder, 'index.html'))


@app.route('/tts', methods=['POST'])
def tts():
    data = request.get_json() or {}
    text = data.get('text', '')
    model = data.get('model', 'canopylabs/orpheus-v1-english')
    voice = data.get('voice', 'troy')
    response_format = data.get('response_format', 'wav')

    if not text:
        return {'error': 'text is required'}, 400

    try:
        response = client.audio.speech.create(
            model=model,
            voice=voice,
            input=text,
            response_format=response_format
        )
    except Exception as e:
        # Surface Groq API errors to the frontend in a friendly way
        msg = str(e)
        # If this is a model-terms error from the Groq SDK, include the console link
        if hasattr(e, '__class__') and getattr(e, '__class__').__name__ == 'BadRequestError':
            try:
                # Attempt to extract JSON message if available
                body = e.args[0]
                if isinstance(body, dict) and 'error' in body and 'message' in body['error']:
                    msg = body['error']['message']
            except Exception:
                pass
        return {'error': 'Groq API error', 'detail': msg}, 400

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.' + response_format)
    tmp_name = tmp.name
    tmp.close()
    response.write_to_file(tmp_name)

    try:
        with open(tmp_name, 'rb') as f:
            audio_bytes = f.read()
    finally:
        try:
            os.unlink(tmp_name)
        except Exception:
            pass

    # choose mimetype based on response_format
    mimetype = 'application/octet-stream'
    if response_format.lower() in ('wav', 'wave'):
        mimetype = 'audio/wav'
    elif response_format.lower() in ('mp3', 'mpeg'):
        mimetype = 'audio/mpeg'

    return Response(audio_bytes, mimetype=mimetype)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
