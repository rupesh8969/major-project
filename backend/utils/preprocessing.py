"""
Image Preprocessing Utilities
This module contains functions to preprocess number plate images
for better OCR accuracy
"""

import cv2
import numpy as np

def preprocess_plate(image):
    """
    Preprocess license plate image for OCR
    
    Steps:
    1. Convert to grayscale
    2. Apply denoising
    3. Increase contrast
    4. Apply thresholding (binarization)
    5. Morphological operations to clean up
    
    Args:
        image: Input plate image (BGR format from OpenCV)
        
    Returns:
        Preprocessed image ready for OCR
    """
    
    # Step 1: Convert to grayscale
    # OCR works better on grayscale images
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Step 2: Resize if image is too small (improves OCR accuracy)
    height, width = gray.shape
    if width < 200:
        scale_factor = 200 / width
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
    
    # Step 3: Apply denoising to remove noise
    # Bilateral filter removes noise while preserving edges
    denoised = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # Step 4: Increase contrast using CLAHE
    # CLAHE (Contrast Limited Adaptive Histogram Equalization)
    # This helps in low-light or over-exposed images
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    # Step 5: Apply adaptive thresholding for binarization
    # This converts image to black and white
    # Adaptive threshold works better than simple threshold for varying lighting
    binary = cv2.adaptiveThreshold(
        enhanced,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,  # Block size
        2    # Constant subtracted from mean
    )
    
    # Step 6: Morphological operations to clean up the image
    # Remove small noise particles
    kernel = np.ones((2, 2), np.uint8)
    
    # Opening: Removes small white noise
    opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    
    # Closing: Fills small black holes
    closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=1)
    
    return closed

def preprocess_aggressive(image):
    """
    More aggressive preprocessing for difficult images
    Use this if standard preprocessing doesn't work well
    """
    
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Resize for better processing
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    
    # Apply Gaussian blur
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Try Otsu's thresholding
    # Otsu automatically finds the best threshold value
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Invert if background is white (plates usually have dark text on light background)
    # Count white vs black pixels
    white_pixels = np.sum(binary == 255)
    black_pixels = np.sum(binary == 0)
    
    if white_pixels > black_pixels:
        binary = cv2.bitwise_not(binary)
    
    # Dilate to make characters thicker
    kernel = np.ones((2, 2), np.uint8)
    dilated = cv2.dilate(binary, kernel, iterations=1)
    
    return dilated

def preprocess_for_dark_images(image):
    """
    Special preprocessing for dark/night images
    """
    
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Increase brightness and contrast
    # Formula: new_image = alpha * image + beta
    alpha = 1.5  # Contrast control
    beta = 50    # Brightness control
    
    adjusted = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
    
    # Apply histogram equalization
    equalized = cv2.equalizeHist(adjusted)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(equalized, None, 10, 7, 21)
    
    # Threshold
    _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return binary

def remove_borders(image):
    """
    Remove plate borders to keep only the text region
    Useful when plate has thick colored borders
    """
    
    # Find contours
    contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return image
    
    # Get the largest contour (assumed to be the plate content)
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Get bounding rectangle
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    # Crop to content
    cropped = image[y:y+h, x:x+w]
    
    return cropped

def deskew(image):
    """
    Correct skewed/tilted plate images
    This improves OCR accuracy for angled plates
    """
    
    # Find all white pixels
    coords = np.column_stack(np.where(image > 0))
    
    if len(coords) < 10:
        return image
    
    # Find minimum area rectangle
    angle = cv2.minAreaRect(coords)[-1]
    
    # Normalize angle
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    
    # Rotate image to deskew
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, 
                            borderMode=cv2.BORDER_REPLICATE)
    
    return rotated

def auto_preprocess(image):
    """
    Automatically choose best preprocessing method
    Tries multiple methods and picks the best one
    """
    
    # Try all preprocessing methods
    methods = [
        preprocess_plate(image),
        preprocess_aggressive(image),
        preprocess_for_dark_images(image)
    ]
    
    # Score each method based on image quality metrics
    scores = []
    
    for processed in methods:
        # Calculate variance (sharpness measure)
        variance = cv2.Laplacian(processed, cv2.CV_64F).var()
        
        # Calculate edge density
        edges = cv2.Canny(processed, 50, 150)
        edge_density = np.sum(edges) / edges.size
        
        # Combined score
        score = variance * 0.7 + edge_density * 100000 * 0.3
        scores.append(score)
    
    # Return the best preprocessed image
    best_idx = np.argmax(scores)
    return methods[best_idx]

def enhance_contrast(image):
    """
    Enhance image contrast for better visibility
    """
    
    # Apply CLAHE
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    
    if len(image.shape) == 3:
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        l = clahe.apply(l)
        
        # Merge and convert back
        enhanced_lab = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    else:
        # Grayscale image
        enhanced = clahe.apply(image)
    
    return enhanced

def sharpen_image(image):
    """
    Sharpen the image to make text clearer
    """
    
    # Create sharpening kernel
    kernel = np.array([[-1, -1, -1],
                      [-1,  9, -1],
                      [-1, -1, -1]])
    
    # Apply kernel
    sharpened = cv2.filter2D(image, -1, kernel)
    
    return sharpened

# Example usage and testing
if __name__ == "__main__":
    import os
    
    test_image = "test_plate.jpg"
    
    if os.path.exists(test_image):
        # Load image
        image = cv2.imread(test_image)
        
        print("🔧 Testing preprocessing methods...")
        
        # Test standard preprocessing
        processed = preprocess_plate(image)
        cv2.imwrite("preprocessed_standard.jpg", processed)
        print("✅ Standard preprocessing saved")
        
        # Test aggressive preprocessing
        processed_aggressive = preprocess_aggressive(image)
        cv2.imwrite("preprocessed_aggressive.jpg", processed_aggressive)
        print("✅ Aggressive preprocessing saved")
        
        # Test dark image preprocessing
        processed_dark = preprocess_for_dark_images(image)
        cv2.imwrite("preprocessed_dark.jpg", processed_dark)
        print("✅ Dark image preprocessing saved")
        
        # Test auto preprocessing
        processed_auto = auto_preprocess(image)
        cv2.imwrite("preprocessed_auto.jpg", processed_auto)
        print("✅ Auto preprocessing saved")
        
        print("\n📁 All preprocessing results saved!")
    else:
        print("⚠️ No test image found. Place test_plate.jpg in the same directory.")
