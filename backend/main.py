"""
Vehicle Number Plate Recognition System - Main API File
This is the FastAPI backend that handles image uploads, detection, and recognition
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, HTMLResponse
import uvicorn
import cv2
import numpy as np
from datetime import datetime
import os
import shutil
from pathlib import Path

# Import our custom modules
from models.plate_detector import PlateDetector
from models.ocr_reader import OCRReader
from utils.preprocessing import preprocess_plate
from utils.database_handler import DatabaseHandler

# Initialize FastAPI app
app = FastAPI(title="Vehicle Plate Recognition API", version="1.0.0")

# Enable CORS (Cross-Origin Resource Sharing) for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
frontend_path = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_path / "static")), name="static")

# Create necessary directories
UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Initialize components
plate_detector = PlateDetector()
ocr_reader = OCRReader()
db_handler = DatabaseHandler()

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    html_file = frontend_path / "index.html"
    return HTMLResponse(content=html_file.read_text(encoding='utf-8'), status_code=200)

@app.post("/api/detect-plate")
async def detect_plate(file: UploadFile = File(...)):
    """
    Main endpoint to detect and recognize number plates
    
    Process:
    1. Save uploaded image
    2. Detect plate using YOLO
    3. Crop detected plate
    4. Preprocess plate image
    5. Extract text using OCR
    6. Get vehicle details (dummy data)
    7. Save to database/CSV
    8. Return results
    """
    
    try:
        # Step 1: Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(file.filename)[1]
        save_filename = f"upload_{timestamp}{file_extension}"
        save_path = UPLOAD_DIR / save_filename
        
        # Save the uploaded file
        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read the image
        image = cv2.imread(str(save_path))
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Step 2: Detect number plate using YOLO
        print("🔍 Detecting number plate...")
        detected_plates = plate_detector.detect(image)
        
        if not detected_plates:
            return JSONResponse({
                "success": False,
                "message": "No number plate detected in the image",
                "timestamp": timestamp
            })
        
        # Get the first detected plate (highest confidence)
        plate_info = detected_plates[0]
        x1, y1, x2, y2 = plate_info['bbox']
        confidence = plate_info['confidence']
        
        # Step 3: Crop the detected plate region
        plate_crop = image[y1:y2, x1:x2]
        
        # Save cropped plate
        cropped_filename = f"plate_{timestamp}.jpg"
        cropped_path = UPLOAD_DIR / cropped_filename
        cv2.imwrite(str(cropped_path), plate_crop)
        
        # Step 4: Preprocess the plate image
        print("🔧 Preprocessing plate image...")
        preprocessed_plate = preprocess_plate(plate_crop)
        
        # Save preprocessed image for debugging
        preprocessed_filename = f"preprocessed_{timestamp}.jpg"
        preprocessed_path = UPLOAD_DIR / preprocessed_filename
        cv2.imwrite(str(preprocessed_path), preprocessed_plate)
        
        # Step 5: Extract text using OCR
        print("📝 Extracting text from plate...")
        plate_text = ocr_reader.read_text(preprocessed_plate)
        
        if not plate_text or len(plate_text) < 4:
            plate_text = ocr_reader.read_text(plate_crop)  # Try with original crop
        
        # Clean the extracted text
        plate_text = plate_text.upper().replace(" ", "").replace("-", "")
        
        # Step 6: Get vehicle details (dummy data for demonstration)
        vehicle_details = get_vehicle_details(plate_text)
        
        # Step 7: Save to database/CSV
        log_entry = {
            "timestamp": timestamp,
            "plate_number": plate_text,
            "confidence": confidence,
            "owner_name": vehicle_details["owner_name"],
            "vehicle_model": vehicle_details["vehicle_model"],
            "image_path": str(save_path)
        }
        db_handler.save_log(log_entry)
        
        # Step 8: Return results
        response_data = {
            "success": True,
            "plate_number": plate_text,
            "confidence": round(confidence * 100, 2),
            "vehicle_details": vehicle_details,
            "images": {
                "original": f"/uploads/{save_filename}",
                "cropped": f"/uploads/{cropped_filename}",
                "preprocessed": f"/uploads/{preprocessed_filename}"
            },
            "timestamp": timestamp
        }
        
        print(f"✅ Success! Plate Number: {plate_text}")
        return JSONResponse(response_data)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/detect-webcam")
async def detect_from_webcam(file: UploadFile = File(...)):
    """
    Endpoint to handle webcam captures
    Uses the same detection logic as file upload
    """
    return await detect_plate(file)

@app.get("/api/logs")
async def get_logs():
    """Get all detection logs from database"""
    try:
        logs = db_handler.get_all_logs()
        return JSONResponse({"success": True, "logs": logs})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/search/{plate_number}")
async def search_plate(plate_number: str):
    """Search for a specific plate number in logs"""
    try:
        result = db_handler.search_by_plate(plate_number)
        if result:
            return JSONResponse({"success": True, "data": result})
        else:
            return JSONResponse({"success": False, "message": "Plate not found"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def get_vehicle_details(plate_number: str):
    """
    Generate dummy vehicle details based on plate number
    In a real system, this would query a government database
    """
    
    # Dummy data generator
    owners = ["Rajesh Kumar", "Priya Sharma", "Amit Patel", "Sneha Reddy", "Vikram Singh"]
    models = ["Maruti Swift", "Hyundai Creta", "Honda City", "Tata Nexon", "Mahindra XUV500"]
    colors = ["White", "Silver", "Black", "Red", "Blue"]
    
    # Use plate number to generate consistent "random" data
    index = sum(ord(c) for c in plate_number) % len(owners)
    
    return {
        "plate_number": plate_number,
        "owner_name": owners[index],
        "vehicle_model": models[index],
        "vehicle_color": colors[index],
        "registration_date": f"2020-0{(index % 9) + 1}-15",
        "registration_state": "Maharashtra",
        "vehicle_type": "Private Car",
        "status": "Active"
    }

# Mount uploads directory to serve images
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

if __name__ == "__main__":
    print("🚀 Starting Vehicle Plate Recognition System...")
    print("📍 Access the application at: http://localhost:8000")
    print("📍 API docs available at: http://localhost:8000/docs")
    
    # Run the FastAPI server
    uvicorn.run(app, host="0.0.0.0", port=8000)
