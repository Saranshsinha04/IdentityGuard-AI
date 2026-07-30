"""
Explainability features for model interpretation.
"""
import cv2
import numpy as np
from typing import Dict, List, Any, Optional
import torch
from PIL import Image
from loguru import logger


class ExplainabilityEngine:
    """Generate explanations for model predictions."""
    
    def __init__(self):
        self.attention_maps = {}
    
    def generate_attention_heatmap(self, image: np.ndarray, 
                                  attention_weights: np.ndarray) -> np.ndarray:
        """
        Generate attention heatmap from attention weights.
        
        Args:
            image: Original image
            attention_weights: Attention weights from model
            
        Returns:
            Heatmap overlay on original image
        """
        try:
            # Resize attention weights to match image size
            h, w = image.shape[:2]
            attention_resized = cv2.resize(attention_weights, (w, h))
            
            # Normalize to 0-255
            attention_normalized = ((attention_resized - attention_resized.min()) / 
                                   (attention_resized.max() - attention_resized.min()) * 255).astype(np.uint8)
            
            # Apply colormap
            heatmap = cv2.applyColorMap(attention_normalized, cv2.COLORMAP_JET)
            
            # Blend with original image
            overlay = cv2.addWeighted(image, 0.6, heatmap, 0.4, 0)
            
            return overlay
            
        except Exception as e:
            logger.error(f"Failed to generate attention heatmap: {e}")
            return image
    
    def visualize_confidence(self, image: np.ndarray, 
                           field_confidences: Dict[str, float]) -> Dict[str, Any]:
        """
        Visualize confidence scores for extracted fields.
        
        Args:
            image: Original image
            field_confidences: Dictionary of field names and their confidence scores
            
        Returns:
            Visualization data with field locations and confidence levels
        """
        # This would require bounding box information from the model
        # For now, return structured confidence data
        visualization_data = {
            "field_confidences": field_confidences,
            "average_confidence": np.mean(list(field_confidences.values())) if field_confidences else 0.0,
            "high_confidence_fields": [f for f, c in field_confidences.items() if c > 0.8],
            "low_confidence_fields": [f for f, c in field_confidences.items() if c < 0.5]
        }
        
        return visualization_data
    
    def generate_field_source_map(self, image: np.ndarray,
                                  field_locations: Dict[str, tuple]) -> np.ndarray:
        """
        Generate a map showing where each field was extracted from.
        
        Args:
            image: Original image
            field_locations: Dictionary mapping field names to (x, y, w, h) coordinates
            
        Returns:
            Annotated image with field bounding boxes
        """
        annotated = image.copy()
        
        colors = {
            "name": (0, 255, 0),      # Green
            "document_number": (255, 0, 0),  # Blue
            "date_of_birth": (0, 0, 255),    # Red
            "address": (255, 255, 0),  # Cyan
            "default": (128, 128, 128)  # Gray
        }
        
        for field, (x, y, w, h) in field_locations.items():
            color = colors.get(field, colors["default"])
            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
            cv2.putText(annotated, field, (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return annotated
    
    def generate_reasoning_summary(self, reasoning_result: Dict[str, Any]) -> str:
        """
        Generate human-readable summary of model reasoning.
        
        Args:
            reasoning_result: Reasoning output from model
            
        Returns:
            Formatted summary string
        """
        summary_parts = []
        
        if reasoning_result.get("is_valid"):
            summary_parts.append("✓ Document appears valid")
        else:
            summary_parts.append("✗ Document appears invalid")
        
        if reasoning_result.get("suspicious_fields"):
            summary_parts.append(
                f"⚠ Suspicious fields: {', '.join(reasoning_result['suspicious_fields'])}"
            )
        
        if reasoning_result.get("missing_fields"):
            summary_parts.append(
                f"⚠ Missing fields: {', '.join(reasoning_result['missing_fields'])}"
            )
        
        if reasoning_result.get("manipulation_detected"):
            summary_parts.append("⚠ Potential manipulation detected")
        
        if reasoning_result.get("inconsistencies"):
            summary_parts.append(
                f"⚠ Inconsistencies: {', '.join(reasoning_result['inconsistencies'])}"
            )
        
        summary_parts.append(
            f"Confidence: {reasoning_result.get('confidence_score', 0) * 100:.1f}%"
        )
        
        return "\n".join(summary_parts)
    
    def visualize_validation_results(self, image: np.ndarray,
                                    validation_results: List[Dict]) -> np.ndarray:
        """
        Visualize validation results on the image.
        
        Args:
            image: Original image
            validation_results: List of validation results with field locations
            
        Returns:
            Annotated image with validation indicators
        """
        annotated = image.copy()
        
        for validation in validation_results:
            if "location" in validation:
                x, y, w, h = validation["location"]
                
                # Color based on validation status
                if validation.get("is_valid"):
                    color = (0, 255, 0)  # Green
                else:
                    color = (0, 0, 255)  # Red
                
                cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
        
        return annotated
    
    def generate_explanation_report(self, extraction_result: Dict) -> Dict[str, Any]:
        """
        Generate comprehensive explanation report.
        
        Args:
            extraction_result: Full extraction result
            
        Returns:
            Explanation report with visualizations and summaries
        """
        report = {
            "reasoning_summary": self.generate_reasoning_summary(
                extraction_result.get("reasoning", {})
            ),
            "confidence_visualization": self.visualize_confidence(
                np.zeros((100, 100)),  # Placeholder
                extraction_result.get("extracted_data", {}).get("confidence_scores", {})
            ),
            "validation_summary": {
                "is_valid": extraction_result.get("validation_report", {}).get("is_valid", False),
                "overall_confidence": extraction_result.get("validation_report", {}).get("overall_confidence", 0.0),
                "num_valid_fields": sum(
                    1 for v in extraction_result.get("validation_report", {}).get("field_validations", [])
                    if v.get("is_valid")
                ),
                "num_invalid_fields": sum(
                    1 for v in extraction_result.get("validation_report", {}).get("field_validations", [])
                    if not v.get("is_valid")
                )
            },
            "fraud_summary": {
                "is_suspicious": extraction_result.get("fraud_report", {}).get("is_suspicious", False),
                "risk_level": extraction_result.get("fraud_report", {}).get("risk_level", "unknown"),
                "num_indicators": len(extraction_result.get("fraud_report", {}).get("fraud_indicators", []))
            }
        }
        
        return report
