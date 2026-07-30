"""
Florence-2 model implementation for document intelligence.
"""
from typing import Dict, Any
import torch
from transformers import AutoProcessor, AutoModelForCausalLM
from PIL import Image
import json
import re
from app.models.vlm_base import BaseVLM
from loguru import logger


class Florence2Model(BaseVLM):
    """Florence-2 Vision Language Model implementation."""
    
    def _load_model(self):
        """Load Florence-2 model and processor."""
        try:
            logger.info(f"Loading Florence-2 model on {self.device}")
            
            self.processor = AutoProcessor.from_pretrained(
                "microsoft/Florence-2-large",
                trust_remote_code=True
            )
            
            self.model = AutoModelForCausalLM.from_pretrained(
                "microsoft/Florence-2-large",
                trust_remote_code=True,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            ).to(self.device)
            
            self.model.eval()
            logger.info("Florence-2 model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Florence-2 model: {e}")
            raise
    
    def _generate(self, image: Image.Image, task_prompt: str, text_input: str = "") -> str:
        """Generate response from model."""
        # Prepare inputs
        prompt = task_prompt + text_input
        inputs = self.processor(
            text=prompt,
            images=image,
            return_tensors="pt"
        ).to(self.device)
        
        # Generate
        generated_ids = self.model.generate(
            input_ids=inputs["input_ids"],
            pixel_values=inputs["pixel_values"],
            max_new_tokens=1024,
            num_beams=3,
            do_sample=False
        )
        
        # Decode
        result = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
        
        # Extract the generated part (after the prompt)
        if prompt in result:
            result = result.replace(prompt, "").strip()
        
        return result
    
    def extract(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Extract structured information from document.
        
        Florence-2 uses specific task prompts for different extraction tasks.
        """
        image = self.preprocess_image(image)
        
        # Use OCR task for text extraction
        task_prompt = "<OCR>"
        
        try:
            # Get full text
            ocr_result = self._generate(image, task_prompt)
            
            # Parse extracted text into structured fields
            extracted_data = self._parse_ocr_result(ocr_result)
            
            return {
                "raw_text": ocr_result,
                "extracted_fields": extracted_data,
                "confidence": self._estimate_confidence(extracted_data)
            }
            
        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            return {
                "raw_text": "",
                "extracted_fields": {},
                "confidence": 0.0
            }
    
    def _parse_ocr_result(self, ocr_text: str) -> Dict[str, Any]:
        """Parse OCR text into structured fields."""
        fields = {}
        
        # Common patterns for Indian documents
        patterns = {
            "name": [
                r"(?:Name|NAME)[:\s]+([A-Za-z\s]+)",
                r"([A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?)"
            ],
            "date_of_birth": [
                r"(?:DOB|Date of Birth|D\.O\.B\.)[:\s]+(\d{2}[/\-]\d{2}[/\-]\d{4})",
                r"(\d{2}[/\-]\d{2}[/\-]\d{4})"
            ],
            "document_number": [
                r"(?:No|Number|Num|ID)[:\s]+([A-Z0-9]+)",
                r"([A-Z]{5}[0-9]{4}[A-Z])",  # PAN pattern
                r"(\d{12})",  # Aadhaar pattern
                r"([A-Z][0-9]{8})",  # Passport pattern
            ],
            "address": [
                r"(?:Address|ADDR)[:\s]+(.+?)(?:\n|$)",
            ],
            "gender": [
                r"(?:Gender|Sex|SEX)[:\s]+(Male|Female|Others|M|F)",
            ],
            "father_name": [
                r"(?:Father's Name|Father Name|FATHER)[:\s]+([A-Za-z\s]+)",
            ]
        }
        
        for field_name, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, ocr_text, re.IGNORECASE)
                if match:
                    fields[field_name] = match.group(1).strip()
                    break
        
        return fields
    
    def _estimate_confidence(self, fields: Dict[str, Any]) -> float:
        """Estimate confidence based on field completeness."""
        if not fields:
            return 0.0
        
        # Simple heuristic: more fields = higher confidence
        expected_fields = ["name", "document_number", "date_of_birth"]
        found_fields = sum(1 for field in expected_fields if field in fields)
        
        confidence = found_fields / len(expected_fields)
        return min(1.0, confidence + 0.2)  # Base confidence boost
    
    def reason(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Perform reasoning over document.
        
        For Florence-2, we use captioning and detailed description tasks.
        """
        image = self.preprocess_image(image)
        
        try:
            # Get detailed description
            task_prompt = "<MORE_DETAILED_CAPTION>"
            description = self._generate(image, task_prompt)
            
            # Parse reasoning from description
            reasoning_result = self._parse_reasoning(description, prompt)
            
            return reasoning_result
            
        except Exception as e:
            logger.error(f"Reasoning failed: {e}")
            return {
                "is_valid": False,
                "reasoning": f"Reasoning failed: {str(e)}",
                "suspicious_fields": [],
                "missing_fields": [],
                "manipulation_detected": False,
                "inconsistencies": [],
                "confidence_score": 0.0
            }
    
    def _parse_reasoning(self, description: str, prompt: str) -> Dict[str, Any]:
        """Parse reasoning from model description."""
        # Analyze description for fraud indicators
        suspicious_indicators = [
            "blurry", "blurred", "unclear", "damaged", "torn",
            "edited", "modified", "altered", "fake", "forged",
            "duplicate", "copy", "poor quality"
        ]
        
        suspicious_fields = []
        for indicator in suspicious_indicators:
            if indicator.lower() in description.lower():
                suspicious_fields.append(indicator)
        
        # Check for completeness
        missing_fields = []
        if "name" not in description.lower():
            missing_fields.append("name")
        if "number" not in description.lower():
            missing_fields.append("document_number")
        
        # Estimate validity
        is_valid = len(suspicious_fields) == 0 and len(missing_fields) <= 1
        
        confidence = 0.8 if is_valid else 0.5
        if suspicious_fields:
            confidence -= 0.3
        
        return {
            "is_valid": is_valid,
            "reasoning": description,
            "suspicious_fields": suspicious_fields,
            "missing_fields": missing_fields,
            "manipulation_detected": len(suspicious_fields) > 0,
            "inconsistencies": [],
            "confidence_score": max(0.0, min(1.0, confidence))
        }
    
    def detect_objects(self, image: Image.Image) -> Dict[str, Any]:
        """Detect objects in document (for fraud detection)."""
        image = self.preprocess_image(image)
        
        try:
            task_prompt = "<OD>"
            result = self._generate(image, task_prompt)
            
            # Parse object detection results
            objects = self._parse_od_result(result)
            
            return {"objects": objects}
            
        except Exception as e:
            logger.error(f"Object detection failed: {e}")
            return {"objects": []}
    
    def _parse_od_result(self, result: str) -> list:
        """Parse object detection result."""
        # Florence-2 returns objects in a specific format
        objects = []
        try:
            # Try to parse as JSON
            if "{" in result and "}" in result:
                json_start = result.index("{")
                json_end = result.rindex("}") + 1
                json_str = result[json_start:json_end]
                data = json.loads(json_str)
                
                if isinstance(data, dict) and "objects" in data:
                    objects = data["objects"]
                elif isinstance(data, list):
                    objects = data
        except:
            # Fallback: split by common delimiters
            objects = [obj.strip() for obj in result.split(",") if obj.strip()]
        
        return objects
