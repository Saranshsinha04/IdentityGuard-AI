"""
Base interface for Vision Language Models.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import torch
from PIL import Image
import numpy as np


class BaseVLM(ABC):
    """Abstract base class for Vision Language Models."""
    
    def __init__(self, model_name: str, device: str = "cuda"):
        self.model_name = model_name
        self.device = device if torch.cuda.is_available() else "cpu"
        self.model = None
        self.processor = None
        self._load_model()
    
    @abstractmethod
    def _load_model(self):
        """Load the model and processor."""
        pass
    
    @abstractmethod
    def extract(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Extract structured information from document image.
        
        Args:
            image: PIL Image of the document
            prompt: Extraction prompt
            
        Returns:
            Dictionary with extracted fields and confidence scores
        """
        pass
    
    @abstractmethod
    def reason(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Perform reasoning over document image.
        
        Args:
            image: PIL Image of the document
            prompt: Reasoning prompt
            
        Returns:
            Dictionary with reasoning results
        """
        pass
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for model input."""
        # Convert to RGB if needed
        if image.mode != "RGB":
            image = image.convert("RGB")
        return image
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information."""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "memory_usage": self._get_memory_usage()
        }
    
    def _get_memory_usage(self) -> Optional[int]:
        """Get GPU memory usage in MB."""
        if torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)
        return None
