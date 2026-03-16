# 🚗 Vehicle Number Plate Detection & Recognition System

A complete AI-powered system for detecting and recognizing vehicle license plates using YOLO object detection and OCR technology.

## 🎯 Project Overview

This is a full-stack application that:
- 🚀 Detects vehicle license plates in images using YOLOv8
- 📄 Extracts text from plates using OCR (Tesseract/EasyOCR)
- 🔧 Provides a RESTful API backend with FastAPI
- 🎨 Includes a modern web interface for image upload and webcam capture
- 💾 Stores detection logs in SQLite database and CSV files
- 📋 Returns vehicle details (dummy data for demonstration)

## 📁 Project Structure

```
vehicle-plate-recognition/
├── backend/
│   ├── main.py                 # 🔌 FastAPI application entry point
│   ├── models/
│   │   ├── plate_detector.py   # 🎯 YOLO-based plate detection
│   │   └── ocr_reader.py       # 📖 OCR text extraction
│   ├── utils/
│   │   ├── preprocessing.py    # 🖼️ Image preprocessing utilities
│   │   └── database_handler.py # 💿 Database and CSV logging
│   └── data/
│       ├── detections.db       # 🗄️ SQLite database (auto-created)
│       └── detections.csv      # 📊 CSV log file (auto-created)
├── frontend/
│   ├── index.html              # 🌐 Main web interface
│   └── static/
│       ├── css/style.css       # 🎨 Styling
│       └── js/app.js           # ⚙️ Frontend JavaScript
├── uploads/                    # 📤 Uploaded images storage
├── logs/                       # 📝 Application logs
├── yolo_weights/              # ⚖️ Custom YOLO weights (optional)
├── requirements.txt           # 📦 Python dependencies
├── config.ini                 # ⚙️ Configuration file
└── README.md                  # 📖 This file
```

## ✨ Features

### 🎮 Core Features
- ✅ 📁 Upload image from device
- ✅ 📷 Capture image from webcam
- ✅ ⚡ Real-time license plate detection
- ✅ 🔤 Character recognition using OCR
- ✅ 🖼️ Multiple preprocessing techniques
- ✅ 🔍 Display cropped and preprocessed images
- ✅ 🚗 Vehicle details retrieval (dummy data)
- ✅ 📋 Detection history with search
- ✅ 📥 Export results to text file
- ✅ 🔗 RESTful API endpoints

### 🔧 Technical Features
- 🤖 YOLO (You Only Look Once) for fast object detection
- 📚 Multiple OCR options (Tesseract/EasyOCR)
- 🎨 Adaptive image preprocessing
- 🔄 Haar Cascade and Contour fallback methods
- 🗃️ SQLite database with CSV backup
- 📱 Responsive web interface
- 🛡️ CORS-enabled API

## 🚀 Installation & Setup

### 📋 Prerequisites

1. **🐍 Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/
   - Make sure to check "Add Python to PATH" during installation

2. **📦 Git** (optional, for cloning)
   - Download from: https://git-scm.com/downloads

3. **📝 Tesseract OCR** (optional, if using pytesseract)
   - Windows: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
   - Install to default location: `C:\Program Files\Tesseract-OCR`
   - Add to PATH or update path in `backend/models/ocr_reader.py`

### 📚 Step-by-Step Installation

#### Step 1️⃣: Navigate to Project Directory

Open PowerShell or Command Prompt:

```powershell
cd "d:\major project (final)\major_project\vehicle-plate-recognition"
```

#### Step 2️⃣: Create Virtual Environment (Recommended)

```powershell
python -m venv venv
```

#### Step 3️⃣: Activate Virtual Environment

```powershell
# PowerShell
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Command Prompt
.\venv\Scripts\activate.bat
```

#### Step 4️⃣: Install Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**⏱️ Note:** This will take 5-10 minutes as it downloads YOLO models and OCR libraries.

#### Step 5️⃣: Verify Installation

```powershell
python -c "import cv2, fastapi, ultralytics; print('✅ All packages installed successfully!')"
```

## 🎮 Running the Application

### 🔄 Method 1: Using Python Directly

1. **📂 Navigate to backend directory:**
   ```powershell
   cd backend
   ```

2. **▶️ Start the server:**
   ```powershell
   python main.py
   ```

3. **🌐 Open your browser:**
   - Main Application: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### 🔄 Method 2: Using Uvicorn

```powershell
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 📊 Expected Output

When the server starts, you should see:
```
🚀 Starting Vehicle Plate Recognition System...
📍 Access the application at: http://localhost:8000
📍 API docs available at: http://localhost:8000/docs
📦 Loading YOLO model...
✅ YOLO model loaded successfully!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## 📖 How to Use

### 🖥️ Using the Web Interface

1. **📁 Upload an Image:**
   - Click "📁 Choose Image File"
   - Select a vehicle image with visible license plate
   - Click "🔍 Detect & Recognize Plate"

2. **📷 Use Webcam:**
   - Click "📷 Use Webcam"
   - Allow camera permissions
   - Position vehicle plate in view
   - Click "📸 Capture Photo"
   - Click "🔍 Detect & Recognize Plate"

3. **👀 View Results:**
   - Detected plate number is displayed
   - See original, cropped, and preprocessed images
   - View vehicle details
   - Download results as text file

4. **📋 View History:**
   - Click "📋 View All Logs"
   - Search by plate number
   - See all past detections

### 🔗 Using the API

#### 🎯 Detect Plate Endpoint

```bash
POST http://localhost:8000/api/detect-plate
Content-Type: multipart/form-data

file: <image_file>
```

**🐍 Python Example:**
```python
import requests

url = "http://localhost:8000/api/detect-plate"
files = {"file": open("car_image.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

**📤 Response:**
```json
{
  "success": true,
  "plate_number": "MH12AB1234",
  "confidence": 95.5,
  "vehicle_details": {
    "owner_name": "John Doe",
    "vehicle_model": "Honda City",
    "vehicle_color": "White",
    "registration_date": "2020-01-15",
    "registration_state": "Maharashtra",
    "vehicle_type": "Private Car",
    "status": "Active"
  },
  "images": {
    "original": "/uploads/upload_20250126_123456.jpg",
    "cropped": "/uploads/plate_20250126_123456.jpg",
    "preprocessed": "/uploads/preprocessed_20250126_123456.jpg"
  },
  "timestamp": "20250126_123456"
}
```

#### 📋 Get All Logs

```bash
GET http://localhost:8000/api/logs
```

#### 🔎 Search Plate

```bash
GET http://localhost:8000/api/search/MH12
```

## ⚙️ Configuration

Edit `config.ini` to customize:

- 🖥️ Server host and port
- 🎯 YOLO confidence threshold
- 📖 OCR engine selection (Tesseract vs EasyOCR)
- 🚀 GPU usage
- 🗄️ Database settings
- 📤 Upload restrictions

## 🧪 Testing Individual Components

### 🔬 Test Plate Detector

```powershell
cd backend/models
python plate_detector.py
```

### 🔬 Test OCR Reader

```powershell
cd backend/models
python ocr_reader.py
```

### 🔬 Test Preprocessing

```powershell
cd backend/utils
python preprocessing.py
```

### 🔬 Test Database Handler

```powershell
cd backend/utils
python database_handler.py
```

## 📊 Understanding the Detection Process

1. **📤 Image Upload:** User uploads image or captures from webcam
2. **🎯 Plate Detection:** YOLO scans image and locates license plate
3. **✂️ Cropping:** Detected plate region is extracted
4. **🖼️ Preprocessing:** Image is converted to grayscale, denoised, and binarized
5. **📖 OCR Extraction:** Text characters are recognized
6. **🧹 Text Cleaning:** OCR output is cleaned and formatted
7. **📋 Details Retrieval:** Vehicle details are fetched (dummy data)
8. **💾 Logging:** Result is saved to database and CSV
9. **👀 Display:** Results are shown to user

## 🛠️ Troubleshooting

### ⚠️ Common Issues

**🐛 Issue 1: "No module named 'cv2'"**
```powershell
pip install opencv-python
```

**🐛 Issue 2: "YOLO model not found"**
- First run downloads the model automatically
- Check internet connection
- Model will be cached in: `C:\Users\<YourName>\.cache\torch\hub`

**🐛 Issue 3: "Tesseract not found"**
```python
# Edit backend/models/ocr_reader.py and uncomment:
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

**🐛 Issue 4: "Cannot access webcam"**
- Check browser permissions
- Use HTTPS or localhost
- Try different browser

**🐛 Issue 5: "Port 8000 already in use"**
```powershell
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or change port in config.ini
```

**🐛 Issue 6: "Low detection accuracy"**
- Use images with clear, well-lit plates
- Ensure plate is not too small in image
- Try different preprocessing methods
- Use higher resolution images

## 💡 Development Tips

### 🎯 Adding Custom YOLO Weights

1. Train custom YOLO model on license plate dataset
2. Save weights as `plate_detector.pt`
3. Place in `yolo_weights/` directory
4. Model will be automatically loaded

### 📝 Modifying OCR Settings

Edit `backend/models/ocr_reader.py`:
- Adjust character whitelist
- Change confidence thresholds
- Add custom text cleaning rules

### 🎨 Customizing Preprocessing

Edit `backend/utils/preprocessing.py`:
- Add new preprocessing methods
- Adjust threshold values
- Modify morphological operations

### 🚗 Extending Vehicle Details

Edit `backend/main.py` in `get_vehicle_details()`:
- Integrate real database
- Add API calls to government RTO database
- Include more vehicle information

## 📚 Resources & References

- 📖 **YOLOv8 Documentation:** https://docs.ultralytics.com/
- 🚀 **FastAPI Documentation:** https://fastapi.tiangolo.com/
- 🖼️ **OpenCV Tutorials:** https://docs.opencv.org/
- 📝 **Tesseract OCR:** https://github.com/tesseract-ocr/tesseract
- 📖 **EasyOCR:** https://github.com/JaidedAI/EasyOCR

## 🎓 Final Year Project Tips

### 🎤 Presentation Points

1. **📌 Problem Statement:** Manual vehicle identification is slow and error-prone
2. **💡 Solution:** Automated AI-based plate detection and recognition
3. **🔧 Technologies:** Deep Learning (YOLO), Computer Vision (OpenCV), OCR
4. **🏗️ Architecture:** Explain the detection pipeline
5. **📊 Results:** Show accuracy metrics and demo
6. **🚀 Future Scope:** Real-time video processing, mobile app, cloud deployment

### 📄 Report Sections

- 📝 Abstract
- 🎯 Introduction & Motivation
- 📚 Literature Review (existing systems)
- 🏛️ System Architecture & Design
- 🔨 Implementation Details
- 📊 Results & Analysis
- 🎓 Conclusion & Future Work
- 🔗 References

### ✅ Demonstration Checklist

- [ ] 🧪 Test with multiple vehicle images
- [ ] 📷 Show webcam capture feature
- [ ] 📊 Demonstrate detection accuracy
- [ ] 📋 Show database logs
- [ ] 🔬 Explain preprocessing steps
- [ ] 📈 Display confidence scores
- [ ] 📥 Export results feature

## 🚀 Future Enhancements

- [ ] 🎥 Real-time video stream processing
- [ ] 📱 Mobile application (React Native/Flutter)
- [ ] ☁️ Cloud deployment (AWS/Azure/GCP)
- [ ] 🌐 Integration with real RTO database
- [ ] 🌍 Multi-language plate support
- [ ] ✔️ Plate format validation
- [ ] 🏎️ Speed detection integration
- [ ] 📋 Automated challan generation
- [ ] 📊 Analytics dashboard
- [ ] 📧 Email/SMS notifications

## 📄 License

This project is created for educational purposes as a final year project.

## 👨‍💻 Author

🎓 Final Year Project - Vehicle Number Plate Recognition System

## 🙏 Acknowledgments

- 🤖 YOLOv8 by Ultralytics
- 🖼️ OpenCV Community
- 🚀 FastAPI Framework
- 📝 Tesseract OCR Project
- 📖 EasyOCR Team

---

**❓ For support or questions, check the troubleshooting section or review the code comments.**

**✨ Good luck with your final year project! 🎓🚀**
