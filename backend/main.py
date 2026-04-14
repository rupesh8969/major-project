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
import hashlib
from datetime import datetime
import os
import shutil
from pathlib import Path
import PIL.Image

# Fix for Pillow 10.0.0+ removing ANTIALIAS
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

# Import our custom modules
from models.plate_detector import PlateDetector
from models.ocr_reader import OCRReader
from utils.preprocessing import preprocess_plate, get_preprocessing_variations
from utils.database_handler import DatabaseHandler
from utils.image_quality import analyze_image_quality, generate_plate_format_info, estimate_character_confidence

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
        # Add a small padding to improve OCR accuracy near edges
        padding = 5
        h, w, _ = image.shape
        y1 = max(0, y1 - padding)
        y2 = min(h, y2 + padding)
        x1 = max(0, x1 - padding)
        x2 = min(w, x2 + padding)
        
        plate_crop = image[y1:y2, x1:x2]
        
        # Save cropped plate
        cropped_filename = f"plate_{timestamp}.jpg"
        cropped_path = UPLOAD_DIR / cropped_filename
        cv2.imwrite(str(cropped_path), plate_crop)
        
        # Step 4: Preprocess the plate image (Generate Multiple Variations)
        print("🔧 Preprocessing plate image with multiple variations...")
        # Get standard preprocessed image for display/debugging
        preprocessed_plate = preprocess_plate(plate_crop)
        
        # Get all variations for robust OCR
        preprocessing_variations = get_preprocessing_variations(plate_crop)
        # Add original crop to variations as a fallback
        if len(plate_crop.shape) == 3:
             preprocessing_variations.append(cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY))
        else:
             preprocessing_variations.append(plate_crop)

        # Save standard preprocessed image for debugging
        preprocessed_filename = f"preprocessed_{timestamp}.jpg"
        preprocessed_path = UPLOAD_DIR / preprocessed_filename
        cv2.imwrite(str(preprocessed_path), preprocessed_plate)
        
        # Step 5: Extract text using OCR (using all variations)
        print(f"📝 Extracting text from plate using {len(preprocessing_variations)} image variations...")
        plate_text = ocr_reader.read_text(preprocessing_variations)
        
        # Clean the extracted text
        # Remove spaces and hyphens for consistency
        plate_text = plate_text.upper().replace(" ", "").replace("-", "")
        
        # Step 5B: Analyze image quality
        print("🎯 Analyzing image quality...")
        quality_score, quality_feedback = analyze_image_quality(plate_crop)
        
        # Step 5C: Get plate format information
        print("📋 Validating plate format...")
        plate_format_info = generate_plate_format_info(plate_text)
        
        # Step 5D: Estimate character confidence
        char_conf = estimate_character_confidence(plate_text, confidence)

        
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
            "image_quality": {
                "score": quality_score,
                "feedback": quality_feedback
            },
            "plate_format": plate_format_info,
            "character_confidence": char_conf,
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

@app.get("/api/stats")
async def get_statistics():
    """Get system statistics"""
    try:
        logs = db_handler.get_all_logs()
        total_detections = len(logs)
        unique_plates = len(set(log.get('plate_number', '') for log in logs))
        avg_confidence = sum(float(log.get('confidence', 0)) for log in logs) / max(total_detections, 1) * 100
        
        return JSONResponse({
            "success": True,
            "total_detections": total_detections,
            "unique_plates": unique_plates,
            "avg_confidence": round(avg_confidence, 2),
            "last_detection": logs[0].get('created_at') if logs else None
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/export-csv")
async def export_csv():
    """Export all detections to CSV"""
    try:
        logs = db_handler.get_all_logs()
        
        import csv
        from io import StringIO
        
        csv_buffer = StringIO()
        if logs:
            fieldnames = logs[0].keys()
            writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(logs)
        
        return JSONResponse({
            "success": True,
            "csv_data": csv_buffer.getvalue()
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/check-duplicate/{plate_number}")
async def check_duplicate(plate_number: str):
    """Check if plate number was detected before"""
    try:
        result = db_handler.search_by_plate(plate_number)
        if result:
            count = len(result) if isinstance(result, list) else 1
            return JSONResponse({
                "success": True,
                "is_duplicate": True,
                "count": count,
                "first_seen": result[0].get('created_at') if isinstance(result, list) else result.get('created_at')
            })
        else:
            return JSONResponse({
                "success": True,
                "is_duplicate": False,
                "count": 0
            })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def get_vehicle_details(plate_number: str):
    """
    Generate diverse and consistent dummy vehicle details based on plate number.
    In a real system, this would query a government database.
    """
    
    # 1. Clean plate number
    plate_clean = plate_number.upper().replace(" ", "").replace("-", "")

    # 2. Demo Database (Add specific plates here for presentations)
    demo_db = {
        "MH12DE1433": {
            "owner_name": "Rupesh Kumar",
            "vehicle_model": "Tata Harrier Dark Edition",
            "vehicle_color": "Black",
            "registration_date": "2023-01-15",
            "registration_state": "Maharashtra",
            "vehicle_type": "Private SUV",
            "status": "Active"
        },
        "KA05HA1985": {
            "owner_name": "Tech Solutions Pvt Ltd",
            "vehicle_model": "Toyota Innova Crysta",
            "vehicle_color": "White", 
            "registration_date": "2022-05-20",
            "registration_state": "Karnataka",
            "vehicle_type": "Commercial",
            "status": "Active"
        }
    }
    
    # Check if plate exists in demo database
    if plate_clean in demo_db:
        result = demo_db[plate_clean]
        result["plate_number"] = plate_number
        return result

    # 3. Enhanced Dummy Data Generator
    # Using MD5 hash ensures that the same plate ALWAYS generates the same details
    # but different plates generate different details.
    
    # Large datasets for variety
    first_names = ["Rajesh", "Priya", "Amit", "Sneha", "Vikram", "Rahul", "Anjali", "Suresh", "Kavita", "Arjun", "Zara", "Mohammed", "David", "Lakshmi", "Rohan", "Ishaan", "Vihaan", "Aditya", "Sai", "Reyansh"]
    last_names = ["Kumar", "Sharma", "Patel", "Reddy", "Singh", "Verma", "Gupta", "Nair", "Iyer", "Khan", "Fernandes", "Mehta", "Chopra", "Das", "Rao", "Joshi", "Mishra", "Gowda", "Kulkarni", "Deshmukh"]
    
    models = [
        "Maruti Swift", "Hyundai Creta", "Honda City", "Tata Nexon", "Mahindra XUV700", 
        "Kia Seltos", "Toyota Fortuner", "Maruti Baleno", "Tata Punch", "Mahindra Thar",
        "Hyundai Venue", "Honda Amaze", "Volkswagen Virtus", "Skoda Slavia", "MG Hector",
        "Renault Kiger", "Nissan Magnite", "Jeep Compass", "Tata Safari", "Mahindra Scorpio-N"
    ]
    
    colors = ["White", "Silver", "Black", "Red", "Blue", "Grey", "Bronze", "Orange", "Green", "Beige"]
    states = ["Maharashtra", "Delhi", "Karnataka", "Tamil Nadu", "Gujarat", "Telangana", "Uttar Pradesh", "West Bengal", "Rajasthan", "Madhya Pradesh"]
    types = ["Private Car", "Commercial Vehicle", "Taxi", "Government Vehicle"]
    
    # Generate deterministic hash from plate number
    hash_obj = hashlib.md5(plate_clean.encode())
    hash_int = int(hash_obj.hexdigest(), 16)
    
    # Select attributes using modulo arithmetic on the hash
    # This guarantees consistent results for the same input
    owner_first = first_names[hash_int % len(first_names)]
    # Use different 'slices' of the hash for different attributes to avoid correlation
    owner_last = last_names[(hash_int // 13) % len(last_names)]
    model = models[(hash_int // 97) % len(models)]
    color = colors[(hash_int // 43) % len(colors)]
    state_idx = (hash_int // 157) % len(states)
    state = states[state_idx]
    v_type = types[(hash_int // 263) % len(types)]
    
    # Generate a consistent date
    year = 2015 + (hash_int % 10)  # Random year between 2015-2024
    month = 1 + ((hash_int // 17) % 12)
    day = 1 + ((hash_int // 29) % 28)
    
    # If state matches plate code (e.g., MH -> Maharashtra), prioritize that
    # Simple heuristic for common Indian states
    plate_prefix = plate_clean[:2]
    state_map = {
        "MH": "Maharashtra", "DL": "Delhi", "KA": "Karnataka", "TN": "Tamil Nadu",
        "GJ": "Gujarat", "TS": "Telangana", "UP": "Uttar Pradesh", "WB": "West Bengal",
        "RJ": "Rajasthan", "MP": "Madhya Pradesh", "KL": "Kerala", "AP": "Andhra Pradesh",
        "HR": "Haryana", "PB": "Punjab"
    }
    
    if plate_prefix in state_map:
        state = state_map[plate_prefix]

    return {
        "plate_number": plate_number,
        "owner_name": f"{owner_first} {owner_last}",
        "vehicle_model": model,
        "vehicle_color": color,
        "registration_date": f"{year}-{month:02d}-{day:02d}",
        "registration_state": state,
        "vehicle_type": v_type,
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
