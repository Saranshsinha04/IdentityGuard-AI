"""
Factory for creating VLM model instances.
"""
from typing import Dict, Type
from app.models.vlm_base import BaseVLM
from app.models.florence2_model import Florence2Model
from app.models.qwen2_vl_model import Qwen2VLModel
from app.models.schemas import ModelName
from loguru import logger


class ModelFactory:
    """Factory for creating VLM model instances."""
    
    _models: Dict[ModelName, Type[BaseVLM]] = {
        ModelName.FLORENCE2: Florence2Model,
        ModelName.QWEN2_VL: Qwen2VLModel,
    }
    
    _instances: Dict[ModelName, BaseVLM] = {}
    
    @classmethod
    def get_model(cls, model_name: ModelName, device: str = "cuda") -> BaseVLM:
        """
        Get or create a model instance.
        
        Args:
            model_name: Name of the model to create
            device: Device to load model on
            
        Returns:
            Model instance
        """
        if model_name in cls._instances:
            return cls._instances[model_name]
        
        if model_name not in cls._models:
            raise ValueError(f"Unknown model: {model_name}")
        
        logger.info(f"Creating new instance of {model_name}")
        model_class = cls._models[model_name]
        instance = model_class(model_name.value, device)
        cls._instances[model_name] = instance
        
        return instance
    
    @classmethod
    def list_models(cls) -> list:
        """List available models."""
        return list(cls._models.keys())
    
    @classmethod
    def get_model_info(cls, model_name: ModelName) -> Dict:
        """Get information about a model."""
        if model_name in cls._instances:
            return cls._instances[model_name].get_model_info()
        return {"status": "not_loaded"}
    
    @classmethod
    def unload_model(cls, model_name: ModelName):
        """Unload a model from memory."""
        if model_name in cls._instances:
            del cls._instances[model_name]
            logger.info(f"Unloaded {model_name}")
    
    @classmethod
    def unload_all(cls):
        """Unload all models."""
        cls._instances.clear()
        logger.info("Unloaded all models")
