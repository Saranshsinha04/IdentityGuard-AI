"""
Prompt templates for document extraction.
"""
from typing import Dict
from enum import Enum


class PromptVersion(str, Enum):
    """Different prompt versions for A/B testing."""
    V1_BASIC = "v1_basic"
    V2_DETAILED = "v2_detailed"
    V3_JSON_ONLY = "v3_json_only"
    V4_REASONING = "v4_reasoning"
    V5_CHAIN_OF_THOUGHT = "v5_chain_of_thought"


class ExtractionPrompts:
    """Prompt templates for document extraction."""
    
    PROMPTS: Dict[PromptVersion, str] = {
        PromptVersion.V1_BASIC: """Extract information from this identity document.
Provide: name, document number, date of birth, and address.""",
        
        PromptVersion.V2_DETAILED: """Extract all visible information from this identity document.
Include:
- Document type
- Full name
- Date of birth
- Father's name (if present)
- Address
- Gender
- Document number
- Expiry date (if present)
- Issue date (if present)
- Issuing authority (if present)
- Nationality (if present)
- MRZ (if passport)""",
        
        PromptVersion.V3_JSON_ONLY: """Extract information from this identity document and return ONLY valid JSON in this exact format:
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
Return only the JSON, no other text.""",
        
        PromptVersion.V4_REASONING: """Analyze this identity document step by step:
1. First, identify the document type
2. Extract all visible fields
3. Verify the extracted information makes sense
4. Return the extracted data in JSON format

Return your response as JSON with the extracted fields.""",
        
        PromptVersion.V5_CHAIN_OF_THOUGHT: """Let's extract information from this document systematically.

Step 1: Identify what type of document this is (look for headers, logos, or specific formatting)
Step 2: Locate and extract the full name
Step 3: Locate and extract the document number/ID
Step 4: Extract dates (DOB, issue, expiry)
Step 5: Extract address if present
Step 6: Extract any other visible fields

Now return the extracted information as JSON:
{
    "document_type": "",
    "full_name": "",
    "date_of_birth": "",
    "document_number": "",
    "address": "",
    "other_fields": {}
}"""
    }
    
    REASONING_PROMPTS: Dict[PromptVersion, str] = {
        PromptVersion.V1_BASIC: """Is this a valid identity document? Answer yes or no and explain.""",
        
        PromptVersion.V2_DETAILED: """Analyze this identity document for:
1. Validity - is it a genuine document?
2. Suspicious fields - any fields that look wrong?
3. Missing information - what should be there but isn't?
4. Image manipulation - does the image appear edited?
5. Inconsistencies - any contradictory information?

Provide your analysis.""",
        
        PromptVersion.V3_JSON_ONLY: """Analyze this document and return ONLY valid JSON:
{
    "is_valid": true/false,
    "suspicious_fields": ["field1", "field2"],
    "missing_fields": ["field1", "field2"],
    "manipulation_detected": true/false,
    "inconsistencies": ["inconsistency1"],
    "reasoning": "explanation"
}
Return only the JSON, no other text.""",
        
        PromptVersion.V4_REASONING: """Think through this document analysis:

First, examine the overall appearance:
- Is the document complete?
- Are there any obvious signs of tampering?
- Is the image quality sufficient?

Then examine specific fields:
- Are all required fields present?
- Do the values make sense?
- Are there any formatting issues?

Finally, provide your assessment in JSON format with is_valid, suspicious_fields, missing_fields, manipulation_detected, inconsistencies, and reasoning.""",
        
        PromptVersion.V5_CHAIN_OF_THOUGHT: """Let's analyze this document systematically for fraud detection.

Step 1: Check document completeness
- Are all expected sections present?
- Is anything cut off or cropped?

Step 2: Examine image quality
- Is the image clear or blurry?
- Is the lighting even?
- Are there compression artifacts?

Step 3: Verify field consistency
- Do dates make sense (e.g., DOB before issue date)?
- Is the document number format correct?
- Are names consistent across mentions?

Step 4: Look for manipulation signs
- Are there any font inconsistencies?
- Do any regions look edited?
- Is there evidence of copy-paste?

Step 5: Make final assessment
- Is the document valid?
- What is the confidence level?

Return your analysis as JSON with is_valid, suspicious_fields, missing_fields, manipulation_detected, inconsistencies, reasoning, and confidence_score."""
    }
    
    @classmethod
    def get_extraction_prompt(cls, version: PromptVersion = PromptVersion.V3_JSON_ONLY) -> str:
        """Get extraction prompt by version."""
        return cls.PROMPTS.get(version, cls.PROMPTS[PromptVersion.V3_JSON_ONLY])
    
    @classmethod
    def get_reasoning_prompt(cls, version: PromptVersion = PromptVersion.V3_JSON_ONLY) -> str:
        """Get reasoning prompt by version."""
        return cls.REASONING_PROMPTS.get(version, cls.REASONING_PROMPTS[PromptVersion.V3_JSON_ONLY])
    
    @classmethod
    def list_versions(cls) -> list:
        """List available prompt versions."""
        return list(cls.PROMPTS.keys())
