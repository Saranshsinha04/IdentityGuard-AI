"""
Image processing utilities for document quality assessment and preprocessing.
"""
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
from typing import Tuple, Dict, Any
import io
from pathlib import Path
from loguru import logger


class ImageProcessor:
    """Handles image processing operations."""
    
    def __init__(self):
        self.min_dimension = 100
        self.max_dimension = 4096
    
    def load_image(self, image_bytes: bytes) -> np.ndarray:
        """Load image from bytes."""
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Failed to decode image")
        return img
    
    def detect_orientation(self, image: np.ndarray) -> Tuple[int, bool]:
        """
        Detect image orientation using text detection.
        Returns: (angle, is_correct)
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Use simple edge-based orientation detection
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
            
            if lines is not None and len(lines) > 0:
                angles = []
                for line in lines:
                    rho, theta = line[0]
                    angle = np.degrees(theta) - 90
                    angles.append(angle)
                
                # Find dominant angle
                median_angle = np.median(angles)
                
                # Check if rotation is needed (more than 5 degrees off)
                if abs(median_angle) > 5:
                    return median_angle, False
            
            return 0, True
        except Exception as e:
            logger.warning(f"Orientation detection failed: {e}")
            return 0, True
    
    def correct_rotation(self, image: np.ndarray, angle: float) -> np.ndarray:
        """Rotate image by given angle."""
        if abs(angle) < 1:
            return image
        
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, rotation_matrix, (width, height), 
                                 flags=cv2.INTER_CUBIC, 
                                 borderMode=cv2.BORDER_REPLICATE)
        return rotated
    
    def detect_blur(self, image: np.ndarray) -> float:
        """
        Detect blur using Laplacian variance.
        Returns: blur score (0-100, higher is sharper)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Normalize to 0-100 scale
        # Typical values range from 0 to 1000+
        score = min(100, laplacian_var / 10)
        return score
    
    def calculate_brightness(self, image: np.ndarray) -> float:
        """Calculate average brightness (0-255)."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return float(np.mean(gray))
    
    def calculate_contrast(self, image: np.ndarray) -> float:
        """Calculate image contrast using standard deviation."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return float(np.std(gray))
    
    def calculate_sharpness(self, image: np.ndarray) -> float:
        """Calculate sharpness using gradient magnitude."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0)
        gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1)
        magnitude = np.sqrt(gx**2 + gy**2)
        return float(np.mean(magnitude))
    
    def detect_noise(self, image: np.ndarray) -> float:
        """Estimate noise level using local standard deviation."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate local standard deviation
        kernel_size = 5
        mean = cv2.blur(gray, (kernel_size, kernel_size))
        mean_sq = cv2.blur(gray**2, (kernel_size, kernel_size))
        variance = mean_sq - mean**2
        noise_level = float(np.mean(np.sqrt(variance)))
        
        return noise_level
    
    def detect_perspective_issues(self, image: np.ndarray) -> bool:
        """
        Detect perspective distortion using corner detection.
        Returns: True if perspective issues detected
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect corners
            corners = cv2.goodFeaturesToTrack(gray, maxCorners=4, qualityLevel=0.01, 
                                              minDistance=100)
            
            if corners is not None and len(corners) >= 4:
                # Check if corners form a reasonable rectangle
                corners = np.int32(corners).reshape(-1, 2)
                
                # Calculate angles between corners
                # Simplified check - in production, use more sophisticated geometry
                return False
            
            return False
        except Exception as e:
            logger.warning(f"Perspective detection failed: {e}")
            return False
    
    def correct_perspective(self, image: np.ndarray) -> np.ndarray:
        """Correct perspective distortion."""
        # Placeholder for perspective correction
        # In production, implement four-point transform
        return image
    
    def resize_image(self, image: np.ndarray, max_size: int = 2048) -> np.ndarray:
        """Resize image while maintaining aspect ratio."""
        height, width = image.shape[:2]
        
        if max(height, width) <= max_size:
            return image
        
        if height > width:
            new_height = max_size
            new_width = int(width * (max_size / height))
        else:
            new_width = max_size
            new_height = int(height * (max_size / width))
        
        resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
        return resized
    
    def enhance_image(self, image: np.ndarray) -> np.ndarray:
        """Enhance image quality."""
        # Convert to PIL for enhancement
        pil_img = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(pil_img)
        pil_img = enhancer.enhance(1.2)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(pil_img)
        pil_img = enhancer.enhance(1.1)
        
        # Convert back to OpenCV format
        enhanced = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        return enhanced
    
    def crop_document(self, image: np.ndarray) -> np.ndarray:
        """
        Detect and crop document region.
        Returns: cropped image
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Edge detection
            edged = cv2.Canny(blurred, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edged.copy(), cv2.RETR_EXTERNAL, 
                                          cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                # Find largest contour
                largest_contour = max(contours, key=cv2.contourArea)
                
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(largest_contour)
                
                # Crop with some padding
                padding = 10
                x = max(0, x - padding)
                y = max(0, y - padding)
                w = min(image.shape[1] - x, w + 2 * padding)
                h = min(image.shape[0] - y, h + 2 * padding)
                
                cropped = image[y:y+h, x:x+w]
                return cropped
        
        except Exception as e:
            logger.warning(f"Document cropping failed: {e}")
        
        return image
    
    def assess_quality(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Comprehensive quality assessment.
        Returns: quality report dictionary
        """
        height, width = image.shape[:2]
        
        # Detect orientation
        angle, orientation_correct = self.detect_orientation(image)
        
        # Calculate quality metrics
        blur_score = self.detect_blur(image)
        brightness = self.calculate_brightness(image)
        contrast = self.calculate_contrast(image)
        sharpness = self.calculate_sharpness(image)
        noise_level = self.detect_noise(image)
        has_perspective = self.detect_perspective_issues(image)
        
        # Determine overall quality
        quality_factors = []
        if blur_score < 50:
            quality_factors.append("blurry")
        if brightness < 20 or brightness > 240:
            quality_factors.append("poor lighting")
        if contrast < 30:
            quality_factors.append("low contrast")
        if noise_level > 30:
            quality_factors.append("noisy")
        
        if not quality_factors:
            overall_quality = "good"
        elif len(quality_factors) <= 2:
            overall_quality = "fair"
        else:
            overall_quality = "poor"
        
        return {
            "blur_score": blur_score,
            "brightness": brightness,
            "contrast": contrast,
            "sharpness": sharpness,
            "noise_level": noise_level,
            "orientation_correct": orientation_correct,
            "has_perspective_issues": has_perspective,
            "overall_quality": overall_quality,
            "dimensions": {"width": width, "height": height},
            "rotation_angle": angle
        }
    
    def preprocess_image(self, image_bytes: bytes) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Complete preprocessing pipeline.
        Returns: (processed_image, quality_report)
        """
        # Load image
        image = self.load_image(image_bytes)
        
        # Initial quality assessment
        quality_report = self.assess_quality(image)
        
        # Correct orientation if needed
        if not quality_report["orientation_correct"]:
            image = self.correct_rotation(image, quality_report["rotation_angle"])
        
        # Correct perspective if needed
        if quality_report["has_perspective_issues"]:
            image = self.correct_perspective(image)
        
        # Crop document region
        image = self.crop_document(image)
        
        # Resize if too large
        image = self.resize_image(image)
        
        # Enhance image
        image = self.enhance_image(image)
        
        # Final quality assessment
        final_quality = self.assess_quality(image)
        final_quality["file_size"] = len(image_bytes)
        
        return image, final_quality
