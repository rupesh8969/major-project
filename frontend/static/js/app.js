/**
 * Vehicle Plate Recognition System - JavaScript
 * Handles all frontend interactions and API calls
 */

// Global variables
let currentFile = null;
let webcamStream = null;
const API_BASE_URL = 'http://localhost:8000';

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Application initialized');
    
    // Setup file input handler
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
});

/**
 * Handle file selection from file input
 */
function handleFileSelect(event) {
    const file = event.target.files[0];
    
    if (!file) {
        return;
    }
    
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
    if (!validTypes.includes(file.type)) {
        alert('❌ Please select a valid image file (JPG, JPEG, or PNG)');
        return;
    }
    
    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        alert('❌ File size too large. Please select an image smaller than 10MB');
        return;
    }
    
    currentFile = file;
    
    // Display preview
    const reader = new FileReader();
    reader.onload = function(e) {
        document.getElementById('previewImg').src = e.target.result;
        document.getElementById('imagePreview').style.display = 'block';
        
        // Hide results if showing
        document.getElementById('resultsSection').style.display = 'none';
        document.getElementById('logsSection').style.display = 'none';
    };
    reader.readAsDataURL(file);
    
    console.log('📁 File selected:', file.name);
}

/**
 * Toggle webcam on/off
 */
async function toggleWebcam() {
    const webcamContainer = document.getElementById('webcamContainer');
    const webcamBtn = document.getElementById('webcamBtn');
    
    if (webcamStream) {
        stopWebcam();
        return;
    }
    
    try {
        // Request webcam access
        webcamStream = await navigator.mediaDevices.getUserMedia({ 
            video: { facingMode: 'environment' } // Use back camera on mobile
        });
        
        const video = document.getElementById('webcam');
        video.srcObject = webcamStream;
        
        webcamContainer.style.display = 'block';
        webcamBtn.textContent = '📷 Webcam Active';
        
        console.log('📷 Webcam started');
        
    } catch (error) {
        console.error('❌ Error accessing webcam:', error);
        alert('❌ Could not access webcam. Please check permissions.');
    }
}

/**
 * Stop webcam stream
 */
function stopWebcam() {
    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
        webcamStream = null;
        
        document.getElementById('webcamContainer').style.display = 'none';
        document.getElementById('webcamBtn').textContent = '📷 Use Webcam';
        
        console.log('📷 Webcam stopped');
    }
}

/**
 * Capture photo from webcam
 */
function captureFromWebcam() {
    const video = document.getElementById('webcam');
    const canvas = document.getElementById('canvas');
    const context = canvas.getContext('2d');
    
    // Set canvas size to video size
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    // Draw video frame to canvas
    context.drawImage(video, 0, 0);
    
    // Convert canvas to blob
    canvas.toBlob(function(blob) {
        // Create file from blob
        currentFile = new File([blob], 'webcam-capture.jpg', { type: 'image/jpeg' });
        
        // Display preview
        const url = URL.createObjectURL(blob);
        document.getElementById('previewImg').src = url;
        document.getElementById('imagePreview').style.display = 'block';
        
        // Stop webcam
        stopWebcam();
        
        console.log('📸 Photo captured from webcam');
    }, 'image/jpeg', 0.95);
}

/**
 * Process image - send to backend API
 */
async function processImage() {
    if (!currentFile) {
        alert('❌ Please select an image first');
        return;
    }
    
    // Show loading spinner
    document.getElementById('loadingSpinner').style.display = 'block';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('imagePreview').style.display = 'none';
    
    try {
        // Create form data
        const formData = new FormData();
        formData.append('file', currentFile);
        
        console.log('📤 Sending image to API...');
        
        // Send to API
        const response = await fetch(`${API_BASE_URL}/api/detect-plate`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        console.log('📥 Response received:', data);
        
        // Hide loading spinner
        document.getElementById('loadingSpinner').style.display = 'none';
        
        if (data.success) {
            // Display results
            displayResults(data);
        } else {
            alert('❌ ' + (data.message || 'Failed to detect plate. Please try another image.'));
            document.getElementById('imagePreview').style.display = 'block';
        }
        
    } catch (error) {
        console.error('❌ Error:', error);
        document.getElementById('loadingSpinner').style.display = 'none';
        document.getElementById('imagePreview').style.display = 'block';
        alert('❌ Error processing image. Please make sure the server is running.');
    }
}

/**
 * Display detection results
 */
function displayResults(data) {
    // Show results section
    document.getElementById('resultsSection').style.display = 'block';
    
    // Display plate number
    document.getElementById('plateNumber').textContent = data.plate_number || 'UNKNOWN';
    document.getElementById('confidence').textContent = data.confidence + '%';
    
    // Display images
    if (data.images) {
        document.getElementById('originalImage').src = API_BASE_URL + data.images.original;
        document.getElementById('croppedImage').src = API_BASE_URL + data.images.cropped;
        document.getElementById('preprocessedImage').src = API_BASE_URL + data.images.preprocessed;
    }
    
    // Display vehicle details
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
    }
    
    // Scroll to results
    document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
    
    console.log('✅ Results displayed');
}

/**
 * Reset form to detect another plate
 */
function resetForm() {
    currentFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('imagePreview').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('logsSection').style.display = 'none';
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
    
    console.log('🔄 Form reset');
}

/**
 * Download results as text file
 */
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
    
    const content = `
Vehicle Number Plate Recognition Results
========================================

Detection Time: ${timestamp}

DETECTED PLATE NUMBER: ${plateNumber}
Detection Confidence: ${confidence}

VEHICLE DETAILS
---------------
Plate Number: ${plateNumber}
Owner Name: ${ownerName}
Vehicle Model: ${vehicleModel}
Vehicle Color: ${vehicleColor}
Registration Date: ${registrationDate}
Registration State: ${registrationState}
Vehicle Type: ${vehicleType}
Status: ${status}

========================================
Generated by Vehicle Plate Recognition System
    `.trim();
    
    // Create and download file
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `plate_detection_${plateNumber}_${Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    console.log('💾 Results downloaded');
}

/**
 * View detection logs
 */
async function viewLogs() {
    document.getElementById('logsSection').style.display = 'block';
    document.getElementById('logsSection').scrollIntoView({ behavior: 'smooth' });
    
    try {
        console.log('📥 Fetching logs...');
        
        const response = await fetch(`${API_BASE_URL}/api/logs`);
        const data = await response.json();
        
        if (data.success) {
            displayLogs(data.logs);
        } else {
            alert('❌ Failed to fetch logs');
        }
        
    } catch (error) {
        console.error('❌ Error fetching logs:', error);
        alert('❌ Error fetching logs. Please make sure the server is running.');
    }
}

/**
 * Display logs in the logs section
 */
function displayLogs(logs) {
    const logsContainer = document.getElementById('logsContainer');
    
    if (!logs || logs.length === 0) {
        logsContainer.innerHTML = '<p style="text-align: center; color: #666;">No logs found.</p>';
        return;
    }
    
    let html = '';
    
    logs.forEach(log => {
        html += `
            <div class="log-item">
                <h4>🚗 ${log.plate_number || 'UNKNOWN'}</h4>
                <p><strong>Owner:</strong> ${log.owner_name || 'N/A'}</p>
                <p><strong>Vehicle:</strong> ${log.vehicle_model || 'N/A'}</p>
                <p><strong>Confidence:</strong> ${(log.confidence * 100).toFixed(2)}%</p>
                <p><strong>Detected:</strong> ${log.created_at || 'N/A'}</p>
            </div>
        `;
    });
    
    logsContainer.innerHTML = html;
    
    console.log(`📋 Displayed ${logs.length} logs`);
}

/**
 * Search logs by plate number
 */
async function searchLogs() {
    const searchTerm = document.getElementById('searchInput').value.trim();
    
    if (!searchTerm) {
        alert('❌ Please enter a plate number to search');
        return;
    }
    
    try {
        console.log('🔍 Searching for:', searchTerm);
        
        const response = await fetch(`${API_BASE_URL}/api/search/${encodeURIComponent(searchTerm)}`);
        const data = await response.json();
        
        if (data.success) {
            displayLogs(Array.isArray(data.data) ? data.data : [data.data]);
        } else {
            alert('❌ No results found for: ' + searchTerm);
        }
        
    } catch (error) {
        console.error('❌ Error searching:', error);
        alert('❌ Error searching logs. Please make sure the server is running.');
    }
}

/**
 * Hide logs section
 */
function hideLogsSection() {
    document.getElementById('logsSection').style.display = 'none';
    document.getElementById('searchInput').value = '';
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    stopWebcam();
});
