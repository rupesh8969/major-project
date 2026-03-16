# 🚀 QUICK START GUIDE
# Vehicle Number Plate Recognition System

## ⚡ Fast Setup (5 Minutes)

### Step 1: Open PowerShell in VS Code
Press `Ctrl + `` (backtick) or go to Terminal > New Terminal

### Step 2: Navigate to Project
```powershell
cd "d:\major project (final)\major_project\vehicle-plate-recognition"
```

### Step 3: Create Virtual Environment
```powershell
python -m venv venv
```

### Step 4: Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

**If you get an error about execution policy:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try activating again
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Requirements
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

**⏱️ This will take 5-10 minutes. Be patient!**

### Step 6: Run the Application
```powershell
cd backend
python main.py
```

### Step 7: Open in Browser
Go to: **http://localhost:8000**

---

## 🎯 Testing the System

### Test 1: Use Sample Image
1. Find any car image online with visible license plate
2. Save it to your computer
3. Click "📁 Choose Image File"
4. Select the image
5. Click "🔍 Detect & Recognize Plate"

### Test 2: Use Webcam
1. Click "📷 Use Webcam"
2. Allow camera permissions
3. Show any license plate image/picture to camera
4. Click "📸 Capture Photo"
5. Click "🔍 Detect & Recognize Plate"

---

## 📝 What You Should See

When you start the server:
```
🚀 Starting Vehicle Plate Recognition System...
📍 Access the application at: http://localhost:8000
📍 API docs available at: http://localhost:8000/docs
📦 Loading YOLO model...
✅ YOLO model loaded successfully!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## ❌ Quick Troubleshooting

### Problem: "python not recognized"
**Solution:** Install Python from https://www.python.org/downloads/
Make sure to check "Add Python to PATH" during installation

### Problem: "pip not found"
**Solution:**
```powershell
python -m ensurepip --upgrade
```

### Problem: "Port 8000 already in use"
**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill it (replace PID with actual number)
taskkill /PID <PID> /F
```

### Problem: "Module not found errors"
**Solution:**
```powershell
# Make sure virtual environment is activated (you should see (venv) in terminal)
# Then reinstall
pip install -r requirements.txt
```

### Problem: "YOLO model download fails"
**Solution:** Check internet connection. The model downloads automatically on first run.

---

## 🎓 For Your Project Demonstration

### Before Demo Day:
1. ✅ Test with at least 5 different vehicle images
2. ✅ Test webcam feature
3. ✅ Check if database logs are working
4. ✅ Prepare explanation of each component
5. ✅ Have backup images ready
6. ✅ Test on the computer you'll use for demo

### During Demo:
1. Start server before audience arrives
2. Open http://localhost:8000 in browser
3. Have 2-3 test images ready
4. Show both file upload and webcam features
5. Explain the detection pipeline while processing
6. Show the logs feature
7. Export results to demonstrate completeness

### Key Points to Mention:
- Uses YOLOv8 for detection (state-of-the-art)
- Multiple OCR options (Tesseract/EasyOCR)
- Real-time preprocessing techniques
- RESTful API architecture
- Stores logs in SQLite database
- Full-stack application

---

## 📊 Project Structure Overview

```
vehicle-plate-recognition/
│
├── backend/              # Python backend
│   ├── main.py          # FastAPI server ⭐
│   ├── models/          # AI models
│   │   ├── plate_detector.py   # YOLO detection
│   │   └── ocr_reader.py       # Text recognition
│   └── utils/           # Helper functions
│       ├── preprocessing.py    # Image processing
│       └── database_handler.py # Data storage
│
├── frontend/            # Web interface
│   ├── index.html      # Main page
│   └── static/         # CSS & JavaScript
│
├── uploads/            # Uploaded images
├── logs/              # System logs
├── requirements.txt   # Dependencies
└── README.md          # Full documentation
```

---

## 🔍 API Endpoints

- `GET /` - Web interface
- `POST /api/detect-plate` - Detect & recognize plate
- `GET /api/logs` - Get all detection logs
- `GET /api/search/{plate}` - Search by plate number
- `GET /docs` - API documentation (Swagger UI)

---

## 💡 Tips for Success

1. **Start early:** Run through the setup at least once before demo day
2. **Test everything:** Make sure all features work
3. **Understand the code:** Read the comments in each file
4. **Prepare explanations:** Know how YOLO works, what OCR does
5. **Have backups:** Keep sample images, screenshots of working system
6. **Practice demo:** Run through it 2-3 times
7. **Know limitations:** Explain what works well and what doesn't

---

## 📱 Contact for Help

If you face issues:
1. Check the full README.md
2. Review error messages carefully
3. Search error messages online
4. Check if all packages installed correctly
5. Verify Python version (3.8+)

---

## 🎉 You're All Set!

Your complete Vehicle Number Plate Recognition System is ready.

**Next Steps:**
1. Follow the Quick Start steps above
2. Test the system thoroughly
3. Read the full README.md for detailed explanations
4. Prepare your project report
5. Practice your presentation

**Good luck with your final year project! 🚀**
