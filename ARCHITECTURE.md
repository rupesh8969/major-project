# 📊 SYSTEM ARCHITECTURE DIAGRAM
# Vehicle Number Plate Recognition System

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                    (Web Browser - Frontend)                     │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │ File Upload  │  │   Webcam     │  │ View Results │        │
│  │   Button     │  │   Capture    │  │   & Logs     │        │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
└─────────┼──────────────────┼──────────────────┼────────────────┘
          │                  │                  │
          └──────────────────┴──────────────────┘
                             │
                             ▼
          ╔═════════════════════════════════════════════════╗
          ║         FASTAPI BACKEND SERVER                  ║
          ║            (main.py)                            ║
          ║                                                 ║
          ║  ┌─────────────────────────────────────────┐  ║
          ║  │    POST /api/detect-plate               │  ║
          ║  │    - Receives image                     │  ║
          ║  │    - Orchestrates pipeline              │  ║
          ║  │    - Returns results                    │  ║
          ║  └────────────┬────────────────────────────┘  ║
          ╚═══════════════┼═══════════════════════════════╝
                          │
            ┌─────────────┼─────────────┐
            │             │             │
            ▼             ▼             ▼
    ┌───────────┐  ┌───────────┐  ┌───────────┐
    │   YOLO    │  │   IMAGE   │  │ DATABASE  │
    │ DETECTOR  │  │PREPROCESS │  │  HANDLER  │
    │           │  │           │  │           │
    └─────┬─────┘  └─────┬─────┘  └─────┬─────┘
          │              │              │
          ▼              ▼              ▼
    ┌───────────┐  ┌───────────┐  ┌───────────┐
    │  Detect   │  │  Clean &  │  │   Save    │
    │  Plate    │  │  Enhance  │  │   Logs    │
    │  Region   │  │   Image   │  │  to DB    │
    └─────┬─────┘  └─────┬─────┘  └───────────┘
          │              │
          └──────┬───────┘
                 │
                 ▼
         ┌───────────────┐
         │  OCR READER   │
         │  (Tesseract   │
         │  or EasyOCR)  │
         └───────┬───────┘
                 │
                 ▼
         ┌───────────────┐
         │ Extract Text  │
         │ & Format      │
         └───────┬───────┘
                 │
                 ▼
         ┌───────────────┐
         │ Get Vehicle   │
         │   Details     │
         └───────┬───────┘
                 │
                 ▼
         ╔═══════════════╗
         ║    RETURN     ║
         ║   RESULTS     ║
         ║   TO USER     ║
         ╚═══════════════╝
```

---

## 🔄 Detailed Data Flow

```
USER ACTION
    │
    ├─── Upload Image ────────────┐
    │                             │
    └─── Capture Webcam ──────────┤
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║   Frontend (JavaScript)   ║
                    ║   - Validate file         ║
                    ║   - Create FormData       ║
                    ║   - POST to API           ║
                    ╚═════════════┬═════════════╝
                                  │
                                  │ HTTP POST
                                  ▼
                    ╔═══════════════════════════╗
                    ║   Backend API (FastAPI)   ║
                    ║   - Receive file          ║
                    ║   - Save to uploads/      ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║  Step 1: Load Image       ║
                    ║  - cv2.imread()           ║
                    ║  - Validate image         ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║  Step 2: YOLO Detection   ║
                    ║  - Load YOLOv8 model      ║
                    ║  - model.predict()        ║
                    ║  - Get bounding box       ║
                    ║  - Confidence > 0.25      ║
                    ╚═════════════┬═════════════╝
                                  │
                       ┌──────────┴──────────┐
                       │                     │
                    SUCCESS               FAILURE
                       │                     │
                       ▼                     ▼
          ╔════════════════════╗    ╔════════════════╗
          ║ Step 3: Crop       ║    ║ Try Fallback   ║
          ║ - Extract [x:y]    ║    ║ - Haar Cascade ║
          ║ - Save crop        ║    ║ - Contours     ║
          ╚═════════╦══════════╝    ╚════════╦═══════╝
                    │                        │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ╔═══════════════════════════╗
                    ║ Step 4: Preprocessing     ║
                    ║ - Grayscale               ║
                    ║ - Denoise (bilateral)     ║
                    ║ - CLAHE (contrast)        ║
                    ║ - Threshold (adaptive)    ║
                    ║ - Morphology (clean)      ║
                    ║ - Save preprocessed       ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║ Step 5: OCR Recognition   ║
                    ║ - Try EasyOCR first       ║
                    ║ - Fallback to Tesseract   ║
                    ║ - Extract text            ║
                    ║ - Get confidence          ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║ Step 6: Text Cleaning     ║
                    ║ - Uppercase               ║
                    ║ - Remove spaces           ║
                    ║ - Fix O→0, I→1 etc.       ║
                    ║ - Validate format         ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║ Step 7: Get Details       ║
                    ║ - Generate dummy data     ║
                    ║ - Owner, model, etc.      ║
                    ║ - (Can query real DB)     ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║ Step 8: Save to Database  ║
                    ║ - Insert to SQLite        ║
                    ║ - Append to CSV           ║
                    ║ - Log timestamp           ║
                    ╚═════════════┬═════════════╝
                                  │
                                  ▼
                    ╔═══════════════════════════╗
                    ║ Step 9: Format Response   ║
                    ║ - Plate number            ║
                    ║ - Confidence %            ║
                    ║ - Vehicle details         ║
                    ║ - Image URLs              ║
                    ╚═════════════┬═════════════╝
                                  │
                                  │ HTTP Response (JSON)
                                  ▼
                    ╔═══════════════════════════╗
                    ║  Frontend Receives Data   ║
                    ║  - Parse JSON             ║
                    ║  - Update UI              ║
                    ║  - Display results        ║
                    ╚═══════════════════════════╝
                                  │
                                  ▼
                            USER SEES RESULTS
                    - Plate number (big display)
                    - Three images (orig/crop/pre)
                    - Vehicle details table
                    - Download & view logs
```

---

## 📁 Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND LAYER                           │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  index.html  │  │  style.css   │  │   app.js     │    │
│  │              │  │              │  │              │    │
│  │ - Structure  │  │ - Styling    │  │ - Logic      │    │
│  │ - Upload UI  │  │ - Gradients  │  │ - Fetch API  │    │
│  │ - Webcam     │  │ - Animations │  │ - Display    │    │
│  │ - Results    │  │ - Responsive │  │ - Events     │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/JSON
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     API LAYER                               │
│                                                             │
│  ┌──────────────────────────────────────────────────┐     │
│  │              main.py (FastAPI)                   │     │
│  │                                                  │     │
│  │  @app.post("/api/detect-plate")                 │     │
│  │  @app.get("/api/logs")                          │     │
│  │  @app.get("/api/search/{plate}")                │     │
│  │                                                  │     │
│  │  - Route handling                                │     │
│  │  - Request validation                            │     │
│  │  - Response formatting                           │     │
│  │  - Error handling                                │     │
│  └──────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Function Calls
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                  BUSINESS LOGIC LAYER                       │
│                                                             │
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────┐ │
│  │ PlateDetector  │  │   OCRReader    │  │  Database   │ │
│  │    (YOLO)      │  │  (OCR Engine)  │  │   Handler   │ │
│  │                │  │                │  │             │ │
│  │ - detect()     │  │ - read_text()  │  │ - save()    │ │
│  │ - _yolo()      │  │ - _easyocr()   │  │ - get()     │ │
│  │ - _haar()      │  │ - _tesseract() │  │ - search()  │ │
│  │ - _contours()  │  │ - clean()      │  │ - stats()   │ │
│  └────────────────┘  └────────────────┘  └─────────────┘ │
│                                                             │
│  ┌────────────────────────────────────────────────────┐   │
│  │           Preprocessing Utilities                  │   │
│  │                                                    │   │
│  │  - preprocess_plate()                             │   │
│  │  - enhance_contrast()                             │   │
│  │  - denoise()                                      │   │
│  │  - threshold()                                    │   │
│  │  - morphological_ops()                            │   │
│  └────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Data Access
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    DATA LAYER                               │
│                                                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐          │
│  │  SQLite    │  │    CSV     │  │   Files    │          │
│  │  Database  │  │    Logs    │  │  (Images)  │          │
│  │            │  │            │  │            │          │
│  │ detections │  │ backup     │  │ uploads/   │          │
│  │   .db      │  │   .csv     │  │ processed/ │          │
│  └────────────┘  └────────────┘  └────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧩 Module Dependencies

```
main.py
    │
    ├─── Import: PlateDetector
    │       │
    │       └─── Depends on:
    │               ├─── ultralytics (YOLO)
    │               ├─── cv2 (OpenCV)
    │               └─── numpy
    │
    ├─── Import: OCRReader
    │       │
    │       └─── Depends on:
    │               ├─── pytesseract OR easyocr
    │               ├─── cv2 (OpenCV)
    │               └─── numpy
    │
    ├─── Import: preprocess_plate
    │       │
    │       └─── Depends on:
    │               ├─── cv2 (OpenCV)
    │               └─── numpy
    │
    ├─── Import: DatabaseHandler
    │       │
    │       └─── Depends on:
    │               ├─── sqlite3
    │               ├─── csv
    │               └─── json
    │
    └─── Import: FastAPI Framework
            │
            └─── Depends on:
                    ├─── uvicorn (server)
                    ├─── pydantic (validation)
                    └─── starlette (base)
```

---

## 🎯 Technology Stack Map

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION TIER                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
│  │  HTML5   │  │   CSS3   │  │JavaScript│                 │
│  └──────────┘  └──────────┘  └──────────┘                 │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION TIER                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
│  │ FastAPI  │  │ Uvicorn  │  │  Python  │                 │
│  └──────────┘  └──────────┘  └──────────┘                 │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                       AI/ML TIER                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
│  │  YOLOv8  │  │ PyTorch  │  │ EasyOCR  │                 │
│  └──────────┘  └──────────┘  └──────────┘                 │
│  ┌──────────┐  ┌──────────┐                                │
│  │Tesseract │  │  OpenCV  │                                │
│  └──────────┘  └──────────┘                                │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│                       DATA TIER                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
│  │  SQLite  │  │   CSV    │  │   JSON   │                 │
│  └──────────┘  └──────────┘  └──────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER BROWSER                             │
│                   (Untrusted Input)                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │    INPUT VALIDATION   │
              │  - File type check    │
              │  - File size limit    │
              │  - Extension check    │
              └──────────┬────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   CORS MIDDLEWARE     │
              │  - Origin check       │
              │  - Method validation  │
              └──────────┬────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   FASTAPI SERVER      │
              │  - Request validation │
              │  - Error handling     │
              └──────────┬────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   FILE HANDLING       │
              │  - Secure save        │
              │  - Unique naming      │
              │  - Path validation    │
              └──────────┬────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   DATA STORAGE        │
              │  - Local SQLite       │
              │  - No external access │
              │  - Parameterized SQL  │
              └──────────────────────┘
```

---

## 📊 Database Schema

```
┌─────────────────────────────────────────────────────────────┐
│                    detections TABLE                         │
├──────────────┬──────────┬──────────────────────────────────┤
│   COLUMN     │   TYPE   │         DESCRIPTION              │
├──────────────┼──────────┼──────────────────────────────────┤
│ id           │ INTEGER  │ Primary Key (Auto-increment)     │
│ timestamp    │ TEXT     │ Detection timestamp              │
│ plate_number │ TEXT     │ Detected plate number           │
│ confidence   │ REAL     │ Detection confidence (0-1)       │
│ owner_name   │ TEXT     │ Vehicle owner                    │
│ vehicle_model│ TEXT     │ Vehicle model/make              │
│ vehicle_color│ TEXT     │ Vehicle color                    │
│ reg_date     │ TEXT     │ Registration date                │
│ reg_state    │ TEXT     │ Registration state               │
│ image_path   │ TEXT     │ Path to image file              │
│ created_at   │TIMESTAMP │ Record creation time             │
└──────────────┴──────────┴──────────────────────────────────┘

INDEXES:
├── idx_plate_number ON (plate_number)
└── idx_timestamp ON (timestamp)
```

---

## 🌐 API Request/Response Flow

```
CLIENT REQUEST:
┌─────────────────────────────────────────┐
│ POST /api/detect-plate                  │
│ Content-Type: multipart/form-data       │
│                                         │
│ Body:                                   │
│   file: [binary image data]            │
└─────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────┐
│ SERVER PROCESSING                       │
│ 1. Validate file                        │
│ 2. Save to uploads/                     │
│ 3. Detect plate (YOLO)                  │
│ 4. Preprocess image                     │
│ 5. Extract text (OCR)                   │
│ 6. Get vehicle details                  │
│ 7. Save to database                     │
│ 8. Format response                      │
└─────────────────────────────────────────┘
            │
            ▼
SERVER RESPONSE:
┌─────────────────────────────────────────┐
│ HTTP 200 OK                             │
│ Content-Type: application/json          │
│                                         │
│ {                                       │
│   "success": true,                      │
│   "plate_number": "MH12AB1234",         │
│   "confidence": 95.5,                   │
│   "vehicle_details": {                  │
│     "owner_name": "John Doe",           │
│     "vehicle_model": "Honda City",      │
│     ...                                 │
│   },                                    │
│   "images": {                           │
│     "original": "/uploads/...",         │
│     "cropped": "/uploads/...",          │
│     "preprocessed": "/uploads/..."      │
│   },                                    │
│   "timestamp": "20250126_123456"        │
│ }                                       │
└─────────────────────────────────────────┘
```

---

## 🎨 Frontend State Flow

```
INITIAL STATE
    │
    ├─── User clicks "Choose File"
    │        │
    │        ▼
    │    FILE SELECTED STATE
    │        │
    │        ├─── Preview shown
    │        └─── "Detect" button enabled
    │
    └─── User clicks "Webcam"
             │
             ▼
         WEBCAM ACTIVE STATE
             │
             ├─── Video stream displayed
             └─── "Capture" button enabled
                      │
                      ▼
                  CAPTURED STATE
                      │
                      └─── Preview shown

    User clicks "Detect"
        │
        ▼
    LOADING STATE
        │
        ├─── Spinner shown
        ├─── Buttons disabled
        └─── Waiting for API
             │
             ▼
         ┌─────────┐
     SUCCESS   or  FAILURE
         │              │
         ▼              ▼
    RESULTS       ERROR STATE
    DISPLAYED     (Alert shown)
         │              │
         └──────┬───────┘
                │
                ▼
           IDLE STATE
    (User can detect again)
```

---

This architecture supports:
✅ Scalability (can handle multiple requests)
✅ Modularity (components are independent)
✅ Maintainability (clear separation of concerns)
✅ Extensibility (easy to add features)
✅ Testability (each component can be tested separately)
