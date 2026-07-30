"""
Validation engine for rule-based document validation.
"""
import re
from datetime import datetime, date
from typing import Dict, List, Tuple, Optional
from app.models.schemas import DocumentType, ValidationResult, ValidationReport
from loguru import logger


class ValidationEngine:
    """Rule-based validation for identity documents."""
    
    def __init__(self):
        self.validation_rules = {
            DocumentType.PAN: self._validate_pan,
            DocumentType.AADHAAR: self._validate_aadhaar,
            DocumentType.PASSPORT: self._validate_passport,
            DocumentType.DRIVING_LICENSE: self._validate_driving_license,
            DocumentType.VOTER_ID: self._validate_voter_id,
        }
    
    def validate_document(self, document_type: DocumentType, 
                         extracted_data: Dict) -> ValidationReport:
        """
        Validate extracted document data against rules.
        
        Args:
            document_type: Type of document
            extracted_data: Extracted field data
            
        Returns:
            ValidationReport with validation results
        """
        field_validations = []
        
        # Get validation rules for document type
        validator = self.validation_rules.get(document_type)
        if validator:
            field_validations = validator(extracted_data)
        else:
            # Generic validation for unsupported types
            field_validations = self._validate_generic(extracted_data)
        
        # Calculate overall validity
        is_valid = all(v.is_valid for v in field_validations)
        
        # Calculate overall confidence
        valid_count = sum(1 for v in field_validations if v.is_valid)
        overall_confidence = valid_count / len(field_validations) if field_validations else 0.0
        
        return ValidationReport(
            is_valid=is_valid,
            field_validations=field_validations,
            overall_confidence=overall_confidence,
            validation_timestamp=datetime.now().isoformat()
        )
    
    def _validate_pan(self, data: Dict) -> List[ValidationResult]:
        """Validate PAN card format."""
        validations = []
        
        # PAN format: 5 letters + 4 digits + 1 letter (e.g., ABCDE1234F)
        pan_number = data.get("document_number", "")
        if pan_number:
            pan_pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]$'
            if re.match(pan_pattern, pan_number.upper()):
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=True,
                    expected_format="ABCDE1234F",
                    actual_value=pan_number
                ))
            else:
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=False,
                    error_message="Invalid PAN format",
                    expected_format="ABCDE1234F",
                    actual_value=pan_number
                ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="PAN number not found"
            ))
        
        # Name validation (should be present)
        if data.get("full_name"):
            validations.append(ValidationResult(
                field="full_name",
                is_valid=True,
                actual_value=data["full_name"]
            ))
        else:
            validations.append(ValidationResult(
                field="full_name",
                is_valid=False,
                error_message="Name not found"
            ))
        
        # Date of birth validation
        if data.get("date_of_birth"):
            validations.append(self._validate_date("date_of_birth", data["date_of_birth"]))
        
        return validations
    
    def _validate_aadhaar(self, data: Dict) -> List[ValidationResult]:
        """Validate Aadhaar card format."""
        validations = []
        
        # Aadhaar format: 12 digits
        aadhaar_number = data.get("document_number", "")
        if aadhaar_number:
            # Remove spaces and dashes
            aadhaar_clean = re.sub(r'[\s-]', '', aadhaar_number)
            aadhaar_pattern = r'^[0-9]{12}$'
            
            if re.match(aadhaar_pattern, aadhaar_clean):
                # Verify checksum (Verhoeff algorithm)
                if self._verify_aadhaar_checksum(aadhaar_clean):
                    validations.append(ValidationResult(
                        field="document_number",
                        is_valid=True,
                        expected_format="12 digits",
                        actual_value=aadhaar_number
                    ))
                else:
                    validations.append(ValidationResult(
                        field="document_number",
                        is_valid=False,
                        error_message="Invalid Aadhaar checksum",
                        expected_format="12 digits with valid checksum",
                        actual_value=aadhaar_number
                    ))
            else:
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=False,
                    error_message="Invalid Aadhaar format",
                    expected_format="12 digits",
                    actual_value=aadhaar_number
                ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="Aadhaar number not found"
            ))
        
        # Name validation
        if data.get("full_name"):
            validations.append(ValidationResult(
                field="full_name",
                is_valid=True,
                actual_value=data["full_name"]
            ))
        else:
            validations.append(ValidationResult(
                field="full_name",
                is_valid=False,
                error_message="Name not found"
            ))
        
        # Date of birth validation
        if data.get("date_of_birth"):
            validations.append(self._validate_date("date_of_birth", data["date_of_birth"]))
        
        return validations
    
    def _verify_aadhaar_checksum(self, aadhaar: str) -> bool:
        """
        Verify Aadhaar number using Verhoeff algorithm.
        Simplified version - in production, use full implementation.
        """
        # Placeholder for Verhoeff algorithm
        # For now, just check if all digits are present
        return len(aadhaar) == 12 and aadhaar.isdigit()
    
    def _validate_passport(self, data: Dict) -> List[ValidationResult]:
        """Validate passport format."""
        validations = []
        
        # Passport format varies by country
        # Indian passport: 1 letter + 7 digits (e.g., J1234567)
        passport_number = data.get("document_number", "")
        if passport_number:
            passport_clean = re.sub(r'[\s]', '', passport_number)
            # Common passport patterns
            passport_patterns = [
                r'^[A-Z][0-9]{7}$',  # Indian
                r'^[A-Z]{2}[0-9]{6}$',  # US
                r'^[0-9]{9}$',  # Some countries
            ]
            
            is_valid = any(re.match(p, passport_clean) for p in passport_patterns)
            
            validations.append(ValidationResult(
                field="document_number",
                is_valid=is_valid,
                error_message="Invalid passport format" if not is_valid else None,
                expected_format="Varies by country (e.g., J1234567)",
                actual_value=passport_number
            ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="Passport number not found"
            ))
        
        # Validate dates
        if data.get("date_of_birth"):
            validations.append(self._validate_date("date_of_birth", data["date_of_birth"]))
        
        if data.get("issue_date"):
            validations.append(self._validate_date("issue_date", data["issue_date"]))
        
        if data.get("expiry_date"):
            validations.append(self._validate_date("expiry_date", data["expiry_date"]))
            # Check if passport is expired
            expiry = self._parse_date(data["expiry_date"])
            if expiry and expiry < date.today():
                validations.append(ValidationResult(
                    field="expiry_date",
                    is_valid=False,
                    error_message="Passport has expired",
                    actual_value=data["expiry_date"]
                ))
        
        return validations
    
    def _validate_driving_license(self, data: Dict) -> List[ValidationResult]:
        """Validate driving license format."""
        validations = []
        
        # DL format varies by state in India
        dl_number = data.get("document_number", "")
        if dl_number:
            # Common pattern: State code (2 letters) + R/TO code + year + number
            dl_clean = re.sub(r'[\s-]', '', dl_number.upper())
            
            # At least should be alphanumeric and reasonable length
            if len(dl_clean) >= 10 and dl_clean.isalnum():
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=True,
                    actual_value=dl_number
                ))
            else:
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=False,
                    error_message="Invalid driving license format",
                    expected_format="State code + R/TO code + year + number",
                    actual_value=dl_number
                ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="Driving license number not found"
            ))
        
        # Validate dates
        if data.get("date_of_birth"):
            validations.append(self._validate_date("date_of_birth", data["date_of_birth"]))
            # Age validation (should be at least 18)
            dob = self._parse_date(data["date_of_birth"])
            if dob:
                age = (date.today() - dob).days // 365
                if age < 18:
                    validations.append(ValidationResult(
                        field="date_of_birth",
                        is_valid=False,
                        error_message=f"Age {age} is below minimum driving age (18)",
                        actual_value=data["date_of_birth"]
                    ))
        
        if data.get("expiry_date"):
            validations.append(self._validate_date("expiry_date", data["expiry_date"]))
            expiry = self._parse_date(data["expiry_date"])
            if expiry and expiry < date.today():
                validations.append(ValidationResult(
                    field="expiry_date",
                    is_valid=False,
                    error_message="Driving license has expired",
                    actual_value=data["expiry_date"]
                ))
        
        return validations
    
    def _validate_voter_id(self, data: Dict) -> List[ValidationResult]:
        """Validate voter ID (EPIC) format."""
        validations = []
        
        # EPIC format: 3 letters + 7 digits (e.g., ABC1234567)
        epic_number = data.get("document_number", "")
        if epic_number:
            epic_clean = re.sub(r'[\s]', '', epic_number.upper())
            epic_pattern = r'^[A-Z]{3}[0-9]{7}$'
            
            if re.match(epic_pattern, epic_clean):
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=True,
                    expected_format="ABC1234567",
                    actual_value=epic_number
                ))
            else:
                validations.append(ValidationResult(
                    field="document_number",
                    is_valid=False,
                    error_message="Invalid voter ID format",
                    expected_format="3 letters + 7 digits",
                    actual_value=epic_number
                ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="Voter ID number not found"
            ))
        
        return validations
    
    def _validate_generic(self, data: Dict) -> List[ValidationResult]:
        """Generic validation for unsupported document types."""
        validations = []
        
        # Basic checks
        if data.get("document_number"):
            validations.append(ValidationResult(
                field="document_number",
                is_valid=True,
                actual_value=data["document_number"]
            ))
        else:
            validations.append(ValidationResult(
                field="document_number",
                is_valid=False,
                error_message="Document number not found"
            ))
        
        if data.get("full_name"):
            validations.append(ValidationResult(
                field="full_name",
                is_valid=True,
                actual_value=data["full_name"]
            ))
        
        return validations
    
    def _validate_date(self, field_name: str, date_value: str) -> ValidationResult:
        """Validate date format and logical consistency."""
        try:
            parsed_date = self._parse_date(date_value)
            if parsed_date:
                # Check for reasonable dates
                if parsed_date.year < 1900 or parsed_date.year > date.today().year + 10:
                    return ValidationResult(
                        field=field_name,
                        is_valid=False,
                        error_message="Date is out of reasonable range",
                        actual_value=date_value
                    )
                
                return ValidationResult(
                    field=field_name,
                    is_valid=True,
                    actual_value=date_value
                )
        except:
            pass
        
        return ValidationResult(
            field=field_name,
            is_valid=False,
            error_message="Invalid date format",
            expected_format="DD/MM/YYYY or DD-MM-YYYY",
            actual_value=date_value
        )
    
    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parse date string in various formats."""
        formats = [
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y-%m-%d",
            "%d/%m/%y",
            "%d-%m-%y",
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        return None
