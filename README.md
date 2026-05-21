# Orpheus TTS Demo

Minimal demo app that calls Groq's Orpheus TTS model and plays audio in the browser.

Setup (Windows PowerShell):

```powershell
# Set the API key for current session (replace with your key)
$env:GROQ_API_KEY="<your_api_key_here>"

# Install dependencies
python -m pip install -r requirements.txt

# Run the app
python app.py
```

Then open http://localhost:5000 in your browser.

Security
- Do not commit `GROQ_API_KEY` to source control. Use environment variables or a secrets manager.
