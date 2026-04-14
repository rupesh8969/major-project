/**
 * PlateDetect AI - Modern Vehicle Plate Recognition System
 * JavaScript frontend with advanced features
 */

// Configuration
const API_BASE_URL = 'http://localhost:8000';
let currentFile = null;
let webcamStream = null;

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 PlateDetect AI initialized');
    
    // Setup file input handler
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
    
    // Setup drag and drop
    setupDragAndDrop();
    
    // Load statistics
    loadStatistics();
    
    // Setup dark mode
    setupDarkMode();
    
    // Refresh stats every 30 seconds
    setInterval(loadStatistics, 30000);
});

// ==================== Dark Mode ====================
function setupDarkMode() {
    const themeToggle = document.getElementById('themeToggle');
    const isDarkMode = localStorage.getItem('darkMode') === 'true';
    
    if (isDarkMode) {
        document.body.classList.add('dark-mode');
        themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
    }
    
    themeToggle.addEventListener('click', toggleDarkMode);
}

function toggleDarkMode() {
    const isDark = document.body.classList.toggle('dark-mode');
    localStorage.setItem('darkMode', isDark);
    
    const icon = isDark ? '<i class="fas fa-sun"></i>' : '<i class="fas fa-moon"></i>';
    document.getElementById('themeToggle').innerHTML = icon;
    
    showToast(isDark ? '🌙 Dark mode enabled' : '☀️ Light mode enabled');
}

// ==================== Statistics ====================
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/stats`);
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('statTotal').textContent = data.total_detections || '0';
            document.getElementById('statConfidence').textContent = data.avg_confidence.toFixed(1) + '%';
            document.getElementById('statUnique').textContent = data.unique_plates || '0';
            document.getElementById('statLast').textContent = formatTime(data.last_detection);
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

function formatTime(timestamp) {
    if (!timestamp) return '-';
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return diffMins + 'm ago';
    
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return diffHours + 'h ago';
    
    return date.toLocaleDateString();
}

// ==================== Drag and Drop ====================
function setupDragAndDrop() {
    const uploadArea = document.querySelector('.upload-area');
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--secondary)';
        uploadArea.style.transform = 'scale(1.02)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--primary)';
        uploadArea.style.transform = 'scale(1)';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary)';
        uploadArea.style.transform = 'scale(1)';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            document.getElementById('fileInput').files = files;
            const event = new Event('change', { bubbles: true });
            document.getElementById('fileInput').dispatchEvent(event);
        }
    });
}

// ==================== Tabs ====================
function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + '-tab').classList.add('active');
    
    // Add active class to clicked button
    event.target.closest('.tab-btn').classList.add('active');
}

// ==================== File Upload ====================
function handleFileSelect(event) {
    const file = event.target.files[0];
    
    if (!file) return;
    
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
        showToast('❌ Please select a valid image file (JPG, PNG)', 'error');
        return;
    }
    
    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        showToast('❌ File size too large. Max 10MB', 'error');
        return;
    }
    
    currentFile = file;
    
    // Display preview
    const reader = new FileReader();
    reader.onload = function(e) {
        document.getElementById('previewImg').src = e.target.result;
        document.getElementById('imagePreview').style.display = 'block';
        document.getElementById('resultsSection').style.display = 'none';
        document.getElementById('historySection').style.display = 'none';
        
        // Scroll to preview
        document.getElementById('imagePreview').scrollIntoView({ behavior: 'smooth' });
    };
    reader.readAsDataURL(file);
    
    console.log('📁 File selected:', file.name);
}

// ==================== Webcam ====================
async function toggleWebcam() {
    const btn = document.getElementById('webcamToggleBtn');
    
    if (webcamStream) {
        stopWebcam();
        return;
    }
    
    try {
        webcamStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment' }
        });
        
        const video = document.getElementById('webcam');
        video.srcObject = webcamStream;
        video.style.display = 'block';
        
        document.getElementById('webcamPlaceholder').style.display = 'none';
        document.getElementById('captureBtn').style.display = 'inline-flex';
        btn.innerHTML = '<i class="fas fa-stop"></i> Stop Webcam';
        btn.classList.add('active');
        
        showToast('📷 Webcam started');
        console.log('📷 Webcam started');
        
    } catch (error) {
        console.error('❌ Error accessing webcam:', error);
        showToast('❌ Could not access webcam. Check permissions.', 'error');
    }
}

function stopWebcam() {
    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
        webcamStream = null;
        
        document.getElementById('webcam').style.display = 'none';
        document.getElementById('webcamPlaceholder').style.display = 'block';
        document.getElementById('captureBtn').style.display = 'none';
        document.getElementById('webcamToggleBtn').innerHTML = '<i class="fas fa-play"></i> Start Webcam';
        document.getElementById('webcamToggleBtn').classList.remove('active');
        
        console.log('📷 Webcam stopped');
    }
}

function captureFromWebcam() {
    const video = document.getElementById('webcam');
    const canvas = document.getElementById('canvas');
    const context = canvas.getContext('2d');
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0);
    
    canvas.toBlob(function(blob) {
        currentFile = new File([blob], 'webcam-capture.jpg', { type: 'image/jpeg' });
        
        const url = URL.createObjectURL(blob);
        document.getElementById('previewImg').src = url;
        document.getElementById('imagePreview').style.display = 'block';
        
        stopWebcam();
        showToast('📸 Photo captured');
        
        console.log('📸 Photo captured from webcam');
    }, 'image/jpeg', 0.95);
}

// ==================== Image Processing ====================
async function processImage() {
    if (!currentFile) {
        showToast('❌ Please select an image first', 'error');
        return;
    }
    
    document.getElementById('loadingSpinner').style.display = 'block';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('imagePreview').style.display = 'none';
    document.getElementById('loadingSpinner').scrollIntoView({ behavior: 'smooth' });
    
    try {
        const formData = new FormData();
        formData.append('file', currentFile);
        
        console.log('📤 Sending image to API...');
        
        const response = await fetch(`${API_BASE_URL}/api/detect-plate`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        console.log('📥 Response:', data);
        
        document.getElementById('loadingSpinner').style.display = 'none';
        
        if (data.success) {
            // Check for duplicate
            checkDuplicate(data.plate_number);
            displayResults(data);
            loadStatistics(); // Refresh statistics
        } else {
            showToast('❌ ' + (data.message || 'Failed to detect plate'), 'error');
            document.getElementById('imagePreview').style.display = 'block';
        }
        
    } catch (error) {
        console.error('❌ Error:', error);
        document.getElementById('loadingSpinner').style.display = 'none';
        document.getElementById('imagePreview').style.display = 'block';
        showToast('❌ Error processing image', 'error');
    }
}

// ==================== Duplicate Detection ====================
async function checkDuplicate(plateNumber) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/check-duplicate/${encodeURIComponent(plateNumber)}`);
        const data = await response.json();
        
        if (data.success && data.is_duplicate) {
            const alertDiv = document.getElementById('duplicateAlert');
            const message = document.getElementById('duplicateMessage');
            
            message.textContent = `⚠️ This plate was detected ${data.count} time(s) before. First seen: ${formatTime(data.first_seen)}`;
            alertDiv.style.display = 'flex';
            
            console.log('⚠️ Duplicate plate detected');
        }
    } catch (error) {
        console.error('Error checking duplicate:', error);
    }
}

// ==================== Display Results ====================
function displayResults(data) {
    document.getElementById('resultsSection').style.display = 'block';
    document.getElementById('duplicateAlert').style.display = 'none';
    
    // Plate number
    document.getElementById('plateNumber').textContent = data.plate_number || 'UNKNOWN';
    document.getElementById('confidence').textContent = data.confidence;
    
    // Images
    if (data.images) {
        document.getElementById('originalImage').src = API_BASE_URL + data.images.original;
        document.getElementById('croppedImage').src = API_BASE_URL + data.images.cropped;
        document.getElementById('preprocessedImage').src = API_BASE_URL + data.images.preprocessed;
    }
    
    // Display Image Quality
    if (data.image_quality) {
        const qualityScore = data.image_quality.score || 0;
        const qualityColor = qualityScore > 70 ? '#2ecc71' : qualityScore > 50 ? '#f39c12' : '#e74c3c';
        
        const qualityHTML = `
            <div style="margin: 15px 0; padding: 10px; background: rgba(${qualityColor}, 0.1); border-left: 4px solid ${qualityColor}; border-radius: 4px;">
                <div style="display: flex; align-items: center; margin-bottom: 5px;">
                    <strong>📊 Image Quality: ${qualityScore}%</strong>
                    <div style="width: 100px; height: 8px; background: #ddd; margin-left: 10px; border-radius: 4px; overflow: hidden;">
                        <div style="width: ${qualityScore}%; height: 100%; background: ${qualityColor};"></div>
                    </div>
                </div>
                <p style="margin: 0; font-size: 0.9em; color: var(--text-secondary);">${data.image_quality.feedback}</p>
            </div>
        `;
        
        // Insert quality info in details card (need to add placeholder in HTML)
        const detailsCard = document.querySelector('.details-card');
        if (detailsCard && !detailsCard.querySelector('.quality-info')) {
            const qualityDiv = document.createElement('div');
            qualityDiv.className = 'quality-info';
            qualityDiv.innerHTML = qualityHTML;
            detailsCard.insertBefore(qualityDiv, detailsCard.firstChild);
        }
    }
    
    // Display Plate Format Information
    if (data.plate_format) {
        const formatInfo = data.plate_format;
        const formatHTML = `
            <div style="margin: 15px 0; padding: 10px; background: rgba(52, 152, 219, 0.1); border-left: 4px solid #3498db; border-radius: 4px;">
                <strong>📋 Plate Information:</strong>
                <ul style="margin: 5px 0; padding-left: 20px;">
                    <li><strong>Format:</strong> ${formatInfo.format}</li>
                    <li><strong>State Code:</strong> ${formatInfo.state_code}</li>
                    <li><strong>Vehicle Type:</strong> ${formatInfo.vehicle_type}</li>
                    <li><strong>Valid Format:</strong> ${formatInfo.valid ? '✅ Yes' : '⚠️ No'}</li>
                </ul>
            </div>
        `;
        
        const detailsCard = document.querySelector('.details-card');
        if (detailsCard && !detailsCard.querySelector('.format-info')) {
            const formatDiv = document.createElement('div');
            formatDiv.className = 'format-info';
            formatDiv.innerHTML = formatHTML;
            detailsCard.appendChild(formatDiv);
        }
    }
    
    // Display Character Confidence (if available)
    if (data.character_confidence && Object.keys(data.character_confidence).length > 0) {
        const charConfHTML = `
            <div style="margin: 15px 0; padding: 10px; background: rgba(155, 89, 182, 0.1); border-left: 4px solid #9b59b6; border-radius: 4px;">
                <strong>🔤 Character Confidence:</strong>
                <div style="display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px;">
                    ${Object.entries(data.character_confidence).map(([key, conf]) => {
                        const char = key.split('_')[2];
                        const color = conf > 80 ? '#2ecc71' : conf > 60 ? '#f39c12' : '#e74c3c';
                        return `<div style="text-align: center; font-size: 0.9em;">
                            <div style="width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; background: ${color}; color: white; border-radius: 4px; font-weight: bold;">
                                ${char}
                            </div>
                            <small style="display: block; margin-top: 2px;">${Math.round(conf)}%</small>
                        </div>`;
                    }).join('')}
                </div>
            </div>
        `;
        
        const detailsCard = document.querySelector('.details-card');
        if (detailsCard && !detailsCard.querySelector('.char-conf-info')) {
            const charDiv = document.createElement('div');
            charDiv.className = 'char-conf-info';
            charDiv.innerHTML = charConfHTML;
            detailsCard.appendChild(charDiv);
        }
    }
    
    // Vehicle details
    if (data.vehicle_details) {
        const details = data.vehicle_details;
        document.getElementById('detailPlateNumber').textContent = details.plate_number || '-';
        document.getElementById('detailOwnerName').textContent = details.owner_name || '-';
        document.getElementById('detailVehicleModel').textContent = details.vehicle_model || '-';
        document.getElementById('detailVehicleColor').textContent = details.vehicle_color || '-';
        document.getElementById('detailRegistrationDate').textContent = details.registration_date || '-';
        document.getElementById('detailRegistrationState').textContent = details.registration_state || '-';
        document.getElementById('detailVehicleType').textContent = details.vehicle_type || '-';
        document.getElementById('detailStatus').textContent = details.status || '-';
        
        // Check watchlist
        checkWatchlist(data.plate_number);
    }
    
    document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
    showToast('✅ Detection successful!');
    
    console.log('✅ Results displayed');
}

// ==================== Utilities ====================
function resetForm() {
    currentFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('imagePreview').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('historySection').style.display = 'none';
    document.getElementById('duplicateAlert').style.display = 'none';
    
    window.scrollTo({ top: 0, behavior: 'smooth' });
    console.log('🔄 Form reset');
}

function downloadResults() {
    const plateNumber = document.getElementById('plateNumber').textContent;
    const confidence = document.getElementById('confidence').textContent;
    const ownerName = document.getElementById('detailOwnerName').textContent;
    const vehicleModel = document.getElementById('detailVehicleModel').textContent;
    const vehicleColor = document.getElementById('detailVehicleColor').textContent;
    const registrationDate = document.getElementById('detailRegistrationDate').textContent;
    const registrationState = document.getElementById('detailRegistrationState').textContent;
    const vehicleType = document.getElementById('detailVehicleType').textContent;
    const status = document.getElementById('detailStatus').textContent;
    
    const timestamp = new Date().toLocaleString();
    
    const content = `PLATE DETECTION REPORT
=====================================
Generated: ${timestamp}

DETECTED PLATE: ${plateNumber}
Confidence: ${confidence}%

VEHICLE INFORMATION
-------------------
Owner: ${ownerName}
Model: ${vehicleModel}
Color: ${vehicleColor}
Registration: ${registrationDate}
State: ${registrationState}
Type: ${vehicleType}
Status: ${status}

=====================================
PlateDetect AI | Vehicle Recognition System`;
    
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `plate_${plateNumber}_${Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showToast('💾 Report downloaded');
    console.log('💾 Results downloaded');
}

// ==================== History / Logs ====================
function scrollHistory() {
    document.getElementById('historySection').style.display = 'block';
    document.getElementById('historySection').scrollIntoView({ behavior: 'smooth' });
    viewAllLogs();
}

async function viewAllLogs() {
    try {
        console.log('📥 Fetching logs...');
        
        const response = await fetch(`${API_BASE_URL}/api/logs`);
        const data = await response.json();
        
        if (data.success) {
            displayLogs(data.logs);
        } else {
            showToast('❌ Failed to fetch logs', 'error');
        }
    } catch (error) {
        console.error('❌ Error fetching logs:', error);
        showToast('❌ Error fetching logs', 'error');
    }
}

function displayLogs(logs) {
    const container = document.getElementById('logsContainer');
    
    if (!logs || logs.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 30px;">No detection history yet.</p>';
        return;
    }
    
    let html = '';
    logs.forEach(log => {
        html += `
            <div class="log-item">
                <h4><i class="fas fa-car"></i> ${log.plate_number || 'UNKNOWN'}</h4>
                <p><strong>Owner:</strong> ${log.owner_name || 'N/A'}</p>
                <p><strong>Model:</strong> ${log.vehicle_model || 'N/A'}</p>
                <p><strong>Confidence:</strong> ${(log.confidence * 100).toFixed(2)}%</p>
                <p><strong>Detected:</strong> ${formatTime(log.created_at) || 'N/A'}</p>
            </div>
        `;
    });
    
    container.innerHTML = html;
    console.log(`📋 Displayed ${logs.length} logs`);
}

function hideHistorySection() {
    document.getElementById('historySection').style.display = 'none';
    document.getElementById('searchInput').value = '';
}

// ==================== Search & Export ====================
async function searchLogs() {
    const searchTerm = document.getElementById('searchInput').value.trim();
    
    if (!searchTerm) {
        showToast('❌ Enter a plate number to search', 'error');
        return;
    }
    
    try {
        console.log('🔍 Searching for:', searchTerm);
        
        const response = await fetch(`${API_BASE_URL}/api/search/${encodeURIComponent(searchTerm)}`);
        const data = await response.json();
        
        if (data.success) {
            displayLogs(Array.isArray(data.data) ? data.data : [data.data]);
            showToast('✅ Found ' + (Array.isArray(data.data) ? data.data.length : 1) + ' result(s)');
        } else {
            showToast('❌ No results found', 'error');
            document.getElementById('logsContainer').innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 30px;">No matches found.</p>';
        }
    } catch (error) {
        console.error('❌ Error searching:', error);
        showToast('❌ Search error', 'error');
    }
}

async function exportToCSV() {
    try {
        console.log('📊 Exporting to CSV...');
        showToast('⏳ Preparing CSV export...');
        
        const response = await fetch(`${API_BASE_URL}/api/export-csv`);
        const data = await response.json();
        
        if (data.success) {
            const blob = new Blob([data.csv_data], { type: 'text/csv' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `plate_detections_${Date.now()}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            showToast('✅ CSV exported successfully');
            console.log('📊 CSV exported');
        }
    } catch (error) {
        console.error('❌ Error exporting:', error);
        showToast('❌ Export failed', 'error');
    }
}

// ==================== Navigation ====================
function switchSection(sectionId) {
    // Hide all sections
    const sections = ['home', 'detect', 'webcam', 'batch', 'analytics', 'watchlist', 'history'];
    sections.forEach(id => {
        const elem = document.getElementById(id + 'Section');
        if (elem) elem.style.display = 'none';
    });
    
    // Show selected section
    const selectedSection = document.getElementById(sectionId + 'Section');
    if (selectedSection) {
        selectedSection.style.display = 'block';
    }
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    event.target.classList.add('active');
}

function scrollToSection(sectionId) {
    switchSection(sectionId);
}

// ==================== Toast Notifications ====================
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = 'toast';
    toast.style.display = 'block';
    
    if (type === 'error') {
        toast.style.background = 'linear-gradient(135deg, #fa709a, #fee140)';
    }
    
    setTimeout(() => {
        toast.style.display = 'none';
    }, 3000);
}

// ==================== Page Unload ====================
window.addEventListener('beforeunload', function() {
    stopWebcam();
});

// ==================== NEW FEATURES: REAL-TIME WEBCAM ====================
let liveWebcamActive = false;
let liveWebcamInterval = null;

async function startLiveWebcam() {
    try {
        const video = document.getElementById('liveWebcam');
        const canvas = document.getElementById('webcamDetectionCanvas');
        
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: { ideal: 1280 }, height: { ideal: 720 } } 
        });
        
        video.srcObject = stream;
        video.style.display = 'block';
        document.getElementById('webcamPlaceholder2').style.display = 'none';
        document.getElementById('startLiveBtn').style.display = 'none';
        document.getElementById('stopLiveBtn').style.display = 'block';
        document.getElementById('webcamDetectionsList').style.display = 'block';
        
        liveWebcamActive = true;
        
        // Capture frame every 2 seconds
        liveWebcamInterval = setInterval(captureLiveFrame, 2000);
        showToast('🎥 Webcam streaming started');
        
    } catch (error) {
        showToast('❌ Webcam access denied', 'error');
        console.error('Webcam error:', error);
    }
}

function stopLiveWebcam() {
    const video = document.getElementById('liveWebcam');
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    video.style.display = 'none';
    document.getElementById('webcamPlaceholder2').style.display = 'block';
    document.getElementById('startLiveBtn').style.display = 'block';
    document.getElementById('stopLiveBtn').style.display = 'none';
    
    liveWebcamActive = false;
    if (liveWebcamInterval) clearInterval(liveWebcamInterval);
    
    showToast('⏹️ Webcam streaming stopped');
}

async function captureLiveFrame() {
    if (!liveWebcamActive) return;
    
    try {
        const video = document.getElementById('liveWebcam');
        const canvas = document.getElementById('webcamDetectionCanvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        ctx.drawImage(video, 0, 0);
        
        // Convert to blob and send to API
        canvas.toBlob(async (blob) => {
            const formData = new FormData();
            formData.append('file', blob, 'webcam_frame.jpg');
            
            try {
                const response = await fetch(`${API_BASE_URL}/api/detect-plate`, {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                if (result.success && result.plate_number) {
                    addLiveDetection(result);
                }
            } catch (error) {
                console.error('Detection error:', error);
            }
        }, 'image/jpeg', 0.8);
        
    } catch (error) {
        console.error('Frame capture error:', error);
    }
}

function addLiveDetection(result) {
    const listDiv = document.getElementById('liveDetectionsList');
    const newItem = document.createElement('div');
    newItem.className = 'detection-item glass-card';
    newItem.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <strong>${result.plate_number}</strong>
                <p style="margin: 5px 0; color: var(--text-secondary);">${result.vehicle_details.owner_name}</p>
            </div>
            <div style="text-align: right;">
                <span class="confidence-badge">${result.confidence}%</span>
                <p style="margin: 5px 0; color: var(--text-secondary); font-size: 0.85em;">${new Date().toLocaleTimeString()}</p>
            </div>
        </div>
    `;
    listDiv.insertBefore(newItem, listDiv.firstChild);
    
    // Keep only last 10 detections
    while (listDiv.children.length > 10) {
        listDiv.removeChild(listDiv.lastChild);
    }
}

// ==================== BATCH PROCESSING ====================
let batchFiles = [];

function selectBatchFiles() {
    document.getElementById('batchFilesInput').click();
}

document.addEventListener('DOMContentLoaded', function() {
    const batchInput = document.getElementById('batchFilesInput');
    if (batchInput) {
        batchInput.addEventListener('change', function(e) {
            batchFiles = Array.from(e.target.files);
            const info = document.getElementById('batchInfo');
            info.textContent = `${batchFiles.length} image(s) selected`;
            
            const processBtn = document.getElementById('processBatchBtn');
            if (processBtn) processBtn.style.display = batchFiles.length > 0 ? 'block' : 'none';
        });
    }
});

async function processBatch() {
    if (batchFiles.length === 0) return;
    
    document.getElementById('batchProgressDiv').style.display = 'block';
    const results = [];
    
    for (let i = 0; i < batchFiles.length; i++) {
        const file = batchFiles[i];
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const response = await fetch(`${API_BASE_URL}/api/detect-plate`, {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            if (result.success) {
                results.push({
                    filename: file.name,
                    plate: result.plate_number,
                    confidence: result.confidence,
                    owner: result.vehicle_details.owner_name
                });
            }
            
            // Update progress
            const progress = ((i + 1) / batchFiles.length) * 100;
            document.getElementById('batchProgressBar').style.width = progress + '%';
            document.getElementById('progressText').textContent = `${i + 1} / ${batchFiles.length} processed`;
            
        } catch (error) {
            console.error('Batch processing error:', error);
        }
    }
    
    // Display results
    displayBatchResults(results);
}

function displayBatchResults(results) {
    const resultsDiv = document.getElementById('batchResultsDiv');
    const tbody = document.getElementById('batchResultsBody');
    
    tbody.innerHTML = '';
    results.forEach((result, idx) => {
        const row = tbody.insertRow();
        row.innerHTML = `
            <td>${idx + 1}</td>
            <td>${result.filename}</td>
            <td><strong>${result.plate}</strong></td>
            <td>${result.confidence}%</td>
            <td>${result.owner}</td>
        `;
    });
    
    resultsDiv.style.display = 'block';
}

function exportBatchCSV() {
    const tbody = document.getElementById('batchResultsBody');
    let csv = 'S.No,File Name,Plate Number,Confidence,Owner\n';
    
    Array.from(tbody.rows).forEach(row => {
        const cells = row.querySelectorAll('td');
        csv += Array.from(cells).map(cell => `"${cell.textContent}"`).join(',') + '\n';
    });
    
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'batch_results.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showToast('✅ Batch results exported');
}

// ==================== ANALYTICS DASHBOARD ====================
async function refreshAnalytics() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/stats`);
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('analyticsTotal').textContent = data.total_detections || 0;
            document.getElementById('analyticsSuccess').textContent = '95%'; // Calculate based on data
            document.getElementById('analyticsUnique').textContent = data.unique_plates || 0;
            document.getElementById('analyticsAvgConf').textContent = data.avg_confidence.toFixed(1) + '%';
            
            // Get logs for top plates
            const logsResponse = await fetch(`${API_BASE_URL}/api/logs`);
            const logsData = await logsResponse.json();
            
            if (logsData.success) {
                displayTopPlates(logsData.logs);
            }
        }
        showToast('✅ Analytics refreshed');
    } catch (error) {
        showToast('❌ Error refreshing analytics', 'error');
        console.error('Analytics error:', error);
    }
}

function displayTopPlates(logs) {
    const plateCounts = {};
    logs.forEach(log => {
        plateCounts[log.plate_number] = (plateCounts[log.plate_number] || 0) + 1;
    });
    
    const sorted = Object.entries(plateCounts)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 10);
    
    const container = document.getElementById('topPlatesAnalytics');
    container.innerHTML = '';
    
    sorted.forEach((entry, idx) => {
        const [plate, count] = entry;
        const div = document.createElement('div');
        div.className = 'plate-stat-item glass-card';
        div.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px;">
                <span><strong>${idx + 1}. ${plate}</strong></span>
                <span class="stat-badge">${count} times</span>
            </div>
        `;
        container.appendChild(div);
    });
}

// ==================== WATCHLIST & ALERTS ====================
let watchlist = JSON.parse(localStorage.getItem('watchlist')) || [];
let alerts = [];

function addToWatchlist() {
    const plateinput = document.getElementById('watchPlateInput');
    const reasonInput = document.getElementById('watchReasonInput');
    
    if (!plateinput.value) {
        showToast('Please enter a plate number', 'error');
        return;
    }
    
    const item = {
        plate: plateinput.value.toUpperCase(),
        reason: reasonInput.value || 'No reason specified',
        addedDate: new Date().toLocaleString()
    };
    
    watchlist.push(item);
    localStorage.setItem('watchlist', JSON.stringify(watchlist));
    
    plateinput.value = '';
    reasonInput.value = '';
    
    displayWatchlist();
    showToast(`✅ ${item.plate} added to watchlist`);
}

function displayWatchlist() {
    const container = document.getElementById('watchlistItems');
    container.innerHTML = '';
    
    if (watchlist.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No plates in watchlist</p>';
        return;
    }
    
    watchlist.forEach((item, idx) => {
        const div = document.createElement('div');
        div.className = 'watchlist-item glass-card';
        div.innerHTML = `
            <div style="display: flex; justify-content: space-between; align-items: start; padding: 10px;">
                <div>
                    <p style="font-size: 1.3em; font-weight: bold; margin: 0;">${item.plate}</p>
                    <p style="margin: 5px 0; color: var(--text-secondary);">📝 ${item.reason}</p>
                    <p style="margin: 5px 0; font-size: 0.85em; color: var(--text-secondary);">📅 ${item.addedDate}</p>
                </div>
                <button class="btn btn-danger" style="padding: 5px 10px;" onclick="removeFromWatchlist(${idx})">Remove</button>
            </div>
        `;
        container.appendChild(div);
    });
}

function removeFromWatchlist(idx) {
    watchlist.splice(idx, 1);
    localStorage.setItem('watchlist', JSON.stringify(watchlist));
    displayWatchlist();
    showToast('❌ Removed from watchlist');
}

// Check if detected plate is in watchlist
function checkWatchlist(plateNumber) {
    const match = watchlist.find(item => item.plate === plateNumber.toUpperCase());
    if (match) {
        addAlert(`🚨 ALERT: ${plateNumber} is in watchlist! Reason: ${match.reason}`);
        return true;
    }
    return false;
}

function addAlert(message) {
    alerts.unshift({
        message: message,
        timestamp: new Date().toLocaleString()
    });
    
    // Keep only last 50 alerts
    if (alerts.length > 50) alerts.pop();
    
    displayAlerts();
}

function displayAlerts() {
    const container = document.getElementById('alertsList');
    container.innerHTML = '';
    
    if (alerts.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No alerts</p>';
        return;
    }
    
    alerts.forEach(alert => {
        const div = document.createElement('div');
        div.className = 'alert-item glass-card alert-danger';
        div.innerHTML = `
            <div style="padding: 10px;">
                <p style="margin: 0; font-weight: bold;">${alert.message}</p>
                <p style="margin: 5px 0; font-size: 0.85em; color: var(--text-secondary);">${alert.timestamp}</p>
            </div>
        `;
        container.appendChild(div);
    });
}

// Initialize watchlist display on page load
window.addEventListener('load', displayWatchlist);
