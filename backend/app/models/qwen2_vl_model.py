"""
Qwen2.5-VL model implementation for document intelligence.
"""
from typing import Dict, Any
import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
import json
import re
from app.models.vlm_base import BaseVLM
from loguru import logger


class Qwen2VLModel(BaseVLM):
    """Qwen2.5-VL Vision Language Model implementation."""
    
    def _load_model(self):
        """Load Qwen2.5-VL model and processor."""
        try:
            logger.info(f"Loading Qwen2.5-VL model on {self.device}")
            
            self.processor = AutoProcessor.from_pretrained(
                "Qwen/Qwen2.5-VL-7B-Instruct",
                trust_remote_code=True
            )
            
            self.model = Qwen2VLForConditionalGeneration.from_pretrained(
                "Qwen/Qwen2.5-VL-7B-Instruct",
                trust_remote_code=True,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto"
            )
            
            self.model.eval()
            logger.info("Qwen2.5-VL model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Qwen2.5-VL model: {e}")
            raise
    
    def _prepare_messages(self, image: Image.Image, prompt: str) -> list:
        """Prepare messages for Qwen2-VL."""
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": prompt}
                ]
            }
        ]
        return messages
    
    def _generate(self, image: Image.Image, prompt: str) -> str:
        """Generate response from model."""
        # Prepare messages
        messages = self._prepare_messages(image, prompt)
        
        # Prepare inputs
        text = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        image_inputs, video_inputs = process_vision_info(messages)
        inputs = self.processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt"
        ).to(self.device)
        
        # Generate
        generated_ids = self.model.generate(
            **inputs,
            max_new_tokens=1024,
            num_beams=3,
            do_sample=False
        )
        
        # Decode
        generated_ids_trimmed = [
            out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        result = self.processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True
        )[0]
        
        return result
    
    def extract(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Extract structured information from document.
        """
        image = self.preprocess_image(image)
        
        # Use detailed extraction prompt
        extraction_prompt = """Extract the following information from this identity document and return as JSON:
{
    "document_type": "aadhaar/pan/passport/driving_license/voter_id/bank_statement/salary_slip/invoice/utility_bill/unknown",
    "full_name": "",
    "date_of_birth": "DD/MM/YYYY",
    "father_name": "",
    "address": "",
    "gender": "Male/Female/Others",
    "document_number": "",
    "expiry_date": "DD/MM/YYYY",
    "issue_date": "DD/MM/YYYY",
    "issuing_authority": "",
    "nationality": "",
    "mrz": ""
}

If a field is not found, leave it empty. Return only valid JSON."""
        
        try:
            result = self._generate(image, extraction_prompt)
            
            # Parse JSON result
            extracted_data = self._parse_json_result(result)
            
            return {
                "raw_text": result,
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
    
    def _parse_json_result(self, result: str) -> Dict[str, Any]:
        """Parse JSON result from model output."""
        try:
            # Try to extract JSON from result
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                return data
        except:
            pass
        
        # Fallback: parse using regex patterns
        return self._parse_with_regex(result)
    
    def _parse_with_regex(self, text: str) -> Dict[str, Any]:
        """Parse using regex patterns as fallback."""
        fields = {}
        
        patterns = {
            "document_type": [
                r"(?:document[_\s]?type)[:\s]+([a-z_]+)",
                r"(aadhaar|pan|passport|driving[_\s]?license|voter[_\s]?id)"
            ],
            "full_name": [
                r'(?:full[_\s]?name|name)[:\s]+["\']?([A-Za-z\s]+)["\']?',
                r'([A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?)'
            ],
            "date_of_birth": [
                r'(?:date[_\s]?of[_\s]?birth|dob)[:\s]+["\']?(\d{2}[/\-]\d{2}[/\-]\d{4})["\']?',
            ],
            "document_number": [
                r'(?:document[_\s]?number|number|no)[:\s]+["\']?([A-Z0-9]+)["\']?',
            ],
            "address": [
                r'(?:address)[:\s]+["\']?(.+?)["\']?(?:\n|,)',
            ],
            "gender": [
                r'(?:gender)[:\s]+["\']?(Male|Female|Others|M|F)["\']?',
            ]
        }
        
        for field_name, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    fields[field_name] = match.group(1).strip()
                    break
        
        return fields
    
    def _estimate_confidence(self, fields: Dict[str, Any]) -> float:
        """Estimate confidence based on field completeness."""
        if not fields:
            return 0.0
        
        expected_fields = ["document_type", "full_name", "document_number"]
        found_fields = sum(1 for field in expected_fields if field in fields and fields[field])
        
        confidence = found_fields / len(expected_fields)
        return min(1.0, confidence + 0.1)
    
    def reason(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        """
        Perform reasoning over document.
        """
        image = self.preprocess_image(image)
        
        reasoning_prompt = """Analyze this identity document and provide:
1. Is this document valid? (yes/no)
2. What fields appear suspicious?
3. Is anything missing?
4. Does the image appear manipulated?
5. Are there any inconsistencies?

Return your analysis in the following JSON format:
{
    "is_valid": true/false,
    "suspicious_fields": ["field1", "field2"],
    "missing_fields": ["field1", "field2"],
    "manipulation_detected": true/false,
    "inconsistencies": ["inconsistency1", "inconsistency2"],
    "reasoning": "detailed explanation"
}"""
        
        try:
            result = self._generate(image, reasoning_prompt)
            
            # Parse JSON result
            reasoning_data = self._parse_json_result(result)
            
            # Ensure all required fields are present
            default_result = {
                "is_valid": False,
                "suspicious_fields": [],
                "missing_fields": [],
                "manipulation_detected": False,
                "inconsistencies": [],
                "reasoning": result
            }
            
            for key, value in reasoning_data.items():
                default_result[key] = value
            
            # Calculate confidence score
            confidence = 0.8 if default_result["is_valid"] else 0.4
            if default_result["manipulation_detected"]:
                confidence -= 0.3
            if default_result["suspicious_fields"]:
                confidence -= 0.1 * len(default_result["suspicious_fields"])
            
            default_result["confidence_score"] = max(0.0, min(1.0, confidence))
            
            return default_result
            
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


# Helper function for vision info processing
def process_vision_info(messages):
    """Process vision information from messages."""
    image_inputs = []
    video_inputs = []
    
    for message in messages:
        for content in message["content"]:
            if content["type"] == "image":
                image_inputs.append(content["image"])
            elif content["type"] == "video":
                video_inputs.append(content["video"])
    
    return image_inputs, video_inputs
