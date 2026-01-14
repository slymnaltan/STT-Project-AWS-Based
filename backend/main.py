from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os
import whisper
from transformers import pipeline
from fpdf import FPDF
import uuid

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Serve Frontend Static Files (After API routes)
# We will mount this later or conditionally if directory exists to avoid dev errors


# Load Models (Global to avoid reloading per request)
# Using 'base' model as requested for balance on non-GPU machine (8GB RAM)
print("Loading Whisper model...")
try:
    # force CPU since user has no GPU
    whisper_model = whisper.load_model("base", device="cpu") 
except Exception as e:
    print(f"Error loading Whisper: {e}")
    whisper_model = None

print("Loading Summarization model...")
try:
    summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6", device=-1) # device=-1 for CPU
except Exception as e:
    print(f"Error loading Summarizer: {e}")
    summarizer = None

@app.get("/")
def read_root():
    return {"message": "STT API is running"}

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    if not whisper_model:
        raise HTTPException(status_code=500, detail="Whisper model not loaded")
    
    # Save file temporarily
    file_id = str(uuid.uuid4())
    file_extension = file.filename.split(".")[-1]
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.{file_extension}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # Transcribe
        result = whisper_model.transcribe(file_path)
        return {"text": result["text"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup upload
        if os.path.exists(file_path):
            os.remove(file_path)

@app.post("/summarize")
async def summarize_text(payload: dict):
    if not summarizer:
        raise HTTPException(status_code=500, detail="Summarizer model not loaded")
    
    text = payload.get("text")
    if not text:
        raise HTTPException(status_code=400, detail="No text provided")
    
    try:
        # Improved Chunking Strategy
        # The model has a limit (usually 1024 tokens). We'll chunk safely by characters 
        # (approx 3000 chars ~ 750 tokens to be safe)
        chunk_size = 3000
        chunks = [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
        
        summaries = []
        for chunk in chunks:
            # Only summarize if chunk is substantial enough
            if len(chunk) > 100:
                output = summarizer(chunk, max_length=130, min_length=30, do_sample=False)
                summaries.append(output[0]['summary_text'])
        
        full_summary = " ".join(summaries)
        return {"summary": full_summary}
    except Exception as e:
        print(f"Summarization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-pdf")
async def generate_pdf(payload: dict):
    text = payload.get("text")
    summary = payload.get("summary", "")
    
    if not text:
        raise HTTPException(status_code=400, detail="No text provided")

    pdf_id = str(uuid.uuid4())
    pdf_path = os.path.join(OUTPUT_DIR, f"{pdf_id}.pdf")
    
    try:
        pdf = FPDF()
        pdf.add_page()
        
        # Add a Unicode font (DejaVu) to support more characters found in typical transcriptions
        # However, FPDF standard fonts are limited. 
        # For simplicity in this environment without external font files, we stick to standard
        # Note: Standard FPDF fonts don't support UTF-8 (like Turkish chars) well. 
        # I should try to use a font that works or encoding latin-1 with replacement.
        # User is likely Turkish ("yapıp", "edicez"). 
        # Turkish chars will fail with standard FPDF fonts.
        # I need to handle this.
        
        pdf.set_font("Arial", size=12)
        
        # Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(200, 10, txt="Transcription Report", ln=True, align='C')
        
        # Text
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt="Transcribed Text:", ln=True, align='L')
        pdf.set_font("Arial", size=12)
        
        # Handle encoding for standard FPDF
        # A robust solution needs a TTF font file, but I don't have one handy in the env.
        # I will try to encode/decode to latin-1 to avoid crash, replacing unmapped chars.
        
        safe_text = text.encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 10, txt=safe_text)
        
        pdf.ln(10)
        
        # Summary
        if summary:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(200, 10, txt="Summary:", ln=True, align='L')
            pdf.set_font("Arial", size=12)
            safe_summary = summary.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 10, txt=safe_summary)
            
        pdf.output(pdf_path)
        
        return FileResponse(pdf_path, filename="transcription.pdf", media_type='application/pdf')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files at the end to allow API routes to take precedence
# This expects the 'dist' folder to be inside or adjacent to backend in production
if os.path.exists("static/dist"):
    app.mount("/", StaticFiles(directory="static/dist", html=True), name="static")
elif os.path.exists("static"): 
    app.mount("/", StaticFiles(directory="static", html=True), name="static")
