# 📚 COMPLETE INSTALLATION GUIDE
# Vehicle Number Plate Recognition System - For Beginners

## 🎯 What You Need

Before starting, make sure you have:
- Windows 10 or 11 computer
- At least 4GB free disk space
- Internet connection (for downloading packages)
- Administrator access (for installing software)

---

## 📥 PART 1: Install Required Software

### 1.1 Install Python

1. Go to: https://www.python.org/downloads/
2. Click "Download Python 3.11.x" (latest version)
3. Run the installer
4. **⚠️ IMPORTANT:** Check "Add Python to PATH" at the bottom
5. Click "Install Now"
6. Wait for installation to complete
7. Click "Close"

**Verify Installation:**
- Open PowerShell or Command Prompt
- Type: `python --version`
- Should show: `Python 3.11.x`

### 1.2 Install VS Code (Recommended)

1. Go to: https://code.visualstudio.com/
2. Download and install VS Code
3. Open VS Code
4. Install Python extension:
   - Click Extensions icon (left sidebar)
   - Search "Python"
   - Install the one by Microsoft

### 1.3 Install Tesseract OCR (Optional but Recommended)

1. Go to: https://github.com/UB-Mannheim/tesseract/wiki
2. Download: `tesseract-ocr-w64-setup-5.3.x.exe`
3. Run installer
4. Install to default location: `C:\Program Files\Tesseract-OCR`
5. Click "Next" → "Install" → "Finish"

---

## 📂 PART 2: Setup Project

### 2.1 Open Project in VS Code

1. Open VS Code
2. Click: File → Open Folder
3. Navigate to: `d:\major project (final)\major_project\vehicle-plate-recognition`
4. Click "Select Folder"

### 2.2 Open Terminal in VS Code

- Press: `Ctrl + `` (Ctrl + backtick)
- Or: Terminal → New Terminal
- Should open PowerShell at the bottom

### 2.3 Create Virtual Environment

In the VS Code terminal, type these commands one by one:

```powershell
# Create virtual environment
python -m venv venv
```

**Wait for it to complete** (takes 30 seconds)

### 2.4 Activate Virtual Environment

```powershell
# For PowerShell
.\venv\Scripts\Activate.ps1
```

**If you get an error about execution policy:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again:
```powershell
.\venv\Scripts\Activate.ps1
```

**✅ Success Check:** Your terminal prompt should now show `(venv)` at the beginning

### 2.5 Install Python Packages

```powershell
# Upgrade pip first
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**⏱️ This will take 5-10 minutes!** You'll see lots of text scrolling. That's normal.

**What's being installed:**
- FastAPI (Web framework)
- OpenCV (Image processing)
- YOLO (Object detection)
- PyTorch (Deep learning)
- OCR libraries (Text recognition)
- And many more...

### 2.6 Verify Installation

```powershell
python -c "import cv2, fastapi, ultralytics; print('✅ All packages installed successfully!')"
```

If you see `✅ All packages installed successfully!` - you're good to go!

---

## 🚀 PART 3: Run the Application

### Method 1: Using the Run Script (Easiest)

```powershell
.\run.ps1
```

### Method 2: Manual Start

```powershell
cd backend
python main.py
```

### Method 3: Using Uvicorn

```powershell
cd backend
uvicorn main:app --reload
```

---

## 🌐 PART 4: Access the Application

### Open Your Browser

1. Open Chrome, Firefox, or Edge
2. Go to: **http://localhost:8000**
3. You should see the Vehicle Plate Recognition interface

### Alternative URLs:
- Main App: http://127.0.0.1:8000
- API Docs: http://localhost:8000/docs
- Admin Panel: http://localhost:8000/docs (Swagger UI)

---

## 🎮 PART 5: Test the System

### Test 1: Upload Image

1. Find a car image with visible license plate (Google "car with license plate")
2. Save it to your computer
3. On the website, click "📁 Choose Image File"
4. Select your saved image
5. Click "🔍 Detect & Recognize Plate"
6. Wait 5-10 seconds
7. See the results!

### Test 2: Webcam

1. Click "📷 Use Webcam"
2. Allow camera access (browser will ask)
3. Hold up a picture of a license plate to camera
4. Click "📸 Capture Photo"
5. Click "🔍 Detect & Recognize Plate"

---

## ❗ COMMON PROBLEMS & SOLUTIONS

### Problem 1: "python is not recognized"

**Solution:**
- Python not installed or not in PATH
- Reinstall Python and CHECK "Add Python to PATH"
- Restart VS Code after installing

### Problem 2: "pip is not recognized"

**Solution:**
```powershell
python -m ensurepip --upgrade
```

### Problem 3: Can't activate virtual environment

**Solution:**
```powershell
# Run this first
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate
.\venv\Scripts\Activate.ps1
```

### Problem 4: "Access denied" errors during pip install

**Solution:**
- Run VS Code as Administrator
- Right-click VS Code icon → Run as Administrator

### Problem 5: "Port 8000 already in use"

**Solution:**
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill it (replace 1234 with actual PID number)
taskkill /PID 1234 /F
```

### Problem 6: Package installation fails

**Solution:**
```powershell
# Clear pip cache
pip cache purge

# Try installing again
pip install -r requirements.txt

# If still fails, install key packages one by one:
pip install fastapi
pip install uvicorn
pip install opencv-python
pip install ultralytics
```

### Problem 7: "No module named 'torch'"

**Solution:**
```powershell
# Install PyTorch separately
pip install torch torchvision
```

### Problem 8: Webcam doesn't work

**Solution:**
- Check browser permissions (usually shows in address bar)
- Try different browser (Chrome works best)
- Make sure no other app is using camera
- Use HTTPS or localhost (webcam requires secure context)

### Problem 9: YOLO model download fails

**Solution:**
- Check internet connection
- Model downloads automatically on first run
- If fails, manually download from: https://github.com/ultralytics/assets/releases
- Place in: `C:\Users\<YourName>\.cache\torch\hub\ultralytics`

### Problem 10: "Cannot find Tesseract"

**Solution:**
Edit `backend/models/ocr_reader.py`:
```python
# Find line 19 and uncomment/modify:
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

Or use EasyOCR instead (no installation needed):
- In `backend/models/ocr_reader.py`
- Change `use_easyocr=True` in OCRReader initialization

---

## 📋 INSTALLATION CHECKLIST

Before you start, make sure:

- [ ] Python 3.8+ installed
- [ ] Python added to PATH
- [ ] VS Code installed
- [ ] Project folder opened in VS Code
- [ ] Terminal opened in VS Code
- [ ] Virtual environment created (`venv` folder exists)
- [ ] Virtual environment activated (see `(venv)` in terminal)
- [ ] Requirements installed (no errors)
- [ ] Verification command passed
- [ ] Server starts without errors
- [ ] Can access http://localhost:8000
- [ ] Can upload and process an image

---

## 🔍 Checking Your Setup

### Check Python:
```powershell
python --version
# Should show: Python 3.11.x or 3.10.x or 3.9.x
```

### Check Pip:
```powershell
pip --version
# Should show: pip 23.x.x or higher
```

### Check Virtual Environment:
```powershell
# Should see (venv) at start of terminal line
# Like: (venv) PS D:\major project\...>
```

### Check Installed Packages:
```powershell
pip list
# Should show LOTS of packages including:
# fastapi, uvicorn, opencv-python, ultralytics, torch
```

### Check Server:
- Server running: Look for "Uvicorn running on http://0.0.0.0:8000"
- Browser access: Open http://localhost:8000
- Should see colorful webpage with upload options

---

## 💾 Saving Your Work

The system automatically saves:
- **Uploaded images:** `uploads/` folder
- **Detection logs:** `backend/data/detections.db` (database)
- **CSV logs:** `backend/data/detections.csv`

---

## 🎓 For Your Project

### What to Include in Report:

1. **Abstract:** Brief overview of the project
2. **Introduction:** Why we need automatic plate recognition
3. **Literature Review:** Existing systems and their limitations
4. **Methodology:** 
   - YOLO for detection
   - OCR for text extraction
   - Image preprocessing techniques
   - FastAPI for backend
   - Web interface for frontend
5. **Implementation:** Screenshots of code and system
6. **Results:** Show detection accuracy, speed, examples
7. **Conclusion:** What you achieved
8. **Future Work:** Improvements possible
9. **References:** Papers, websites, documentation

### What to Show in Demo:

1. Start the server
2. Show the web interface
3. Upload a car image
4. Show detection process (original → detected → preprocessed)
5. Show recognized plate number
6. Show vehicle details
7. Show database logs
8. Use webcam feature
9. Export results
10. Search in logs

---

## 📞 Need Help?

### Check These First:
1. Is Python installed? `python --version`
2. Is virtual environment active? See `(venv)` in terminal
3. Are packages installed? `pip list`
4. Is server running? Check terminal for "Uvicorn running"
5. Can you access website? Open http://localhost:8000

### Debug Mode:
To see detailed error messages, run:
```powershell
cd backend
python main.py
```
Watch the terminal for error messages.

---

## ✅ Success Criteria

You've successfully set up the project when:

✅ Terminal shows no errors
✅ Server starts and shows "Uvicorn running"
✅ Browser opens the webpage at localhost:8000
✅ You can upload an image
✅ System detects a plate (even if not 100% accurate)
✅ Results are displayed
✅ Logs are saved and viewable

---

## 🎉 You're Done!

If you've reached this point with a working system:

**CONGRATULATIONS! 🎊**

Your Vehicle Number Plate Recognition System is ready for your final year project.

**Next Steps:**
1. Test with various images
2. Document your testing
3. Prepare your presentation
4. Write your project report
5. Practice your demo

**Good luck with your project! 🚀🎓**

---

**Created with ❤️ for Final Year Students**
