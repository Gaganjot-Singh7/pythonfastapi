from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import whisper
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow CORS from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # production ਵਿੱਚ frontend URL use ਕਰੋ
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to your exported Next.js folder
NEXT_OUT = Path("out")

# Mount _next static files (JS/chunks & assets)
app.mount("/_next", StaticFiles(directory=NEXT_OUT / "_next"), name="_next")

# Catch-all route for Next.js pages
@app.get("/{full_path:path}")
async def serve_next(full_path: str):
    if full_path == "":
        full_path = "index.html"
    else:
        full_path += ".html"
    
    file_path = NEXT_OUT / full_path
    if file_path.exists():
        return FileResponse(file_path)
    else:
        # fallback to 404
        not_found = NEXT_OUT / "404.html"
        if not_found.exists():
            return FileResponse(not_found)
        return {"detail": "Not Found"}

model = whisper.load_model("medium")

@app.post("/stt")
async def stt(file: UploadFile = File(...)):
    print(f"Received file: {file.filename}")  # log request
    contents = await file.read()
    
    # Save temporarily
    with open("temp.wav", "wb") as f:
        f.write(contents)
    
    print("Audio saved, starting transcription...")  # log

    result = model.transcribe("temp.wav")
    text = result["text"]

    print(f"Transcription result: {text}")  # log response

    return {"text": text}