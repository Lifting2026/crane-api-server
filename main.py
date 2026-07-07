from fastapi import FastAPI, UploadFile, File
import pdfplumber
import hashlib
import os

app = FastAPI(title="Lifting Operations Cloud API")

@app.get("/")
def health_check():
    return {"status": "online", "message": "Crane Extraction Server is active and ready."}

@app.post("/upload-pdf/")
async def process_crane_manual(file: UploadFile = File(...)):
    try:
        # 1. Read the uploaded PDF from the Android app
        pdf_bytes = await file.read()
        
        # 2. Digital Fingerprinting (SHA-256) to prevent duplicates
        file_hash = hashlib.sha256(pdf_bytes).hexdigest()
        
        # 3. Save it temporarily on the cloud hardware to process
        temp_path = f"/tmp/{file_hash}.pdf"
        with open(temp_path, "wb") as f:
            f.write(pdf_bytes)
            
        # 4. Boot up pdfplumber to verify it can read the file
        pages_found = 0
        with pdfplumber.open(temp_path) as pdf:
            pages_found = len(pdf.pages)
            
        # 5. Clean up the server memory
        os.remove(temp_path)
        
        # Right now, we just return a success message to prove the connection works.
        # Next, we will put the 100% accurate Demag extraction logic right here.
        return {
            "status": "success", 
            "file_name": file.filename,
            "fingerprint_id": file_hash,
            "total_pages_scanned": pages_found,
            "message": "Cloud hardware successfully received and opened the manual!"
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
