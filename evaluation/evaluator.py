"""
Evaluation framework for document intelligence models.
"""
import time
import psutil
import torch
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from PIL import Image
import json

from app.models.schemas import ModelName, DocumentType
from app.services.document_extractor import DocumentExtractor
from app.services.model_factory import ModelFactory
from loguru import logger


class DocumentEvaluator:
    """Evaluate document extraction models."""
    
    def __init__(self):
        self.extractor = DocumentExtractor()
        self.results = []
    
    def evaluate_dataset(self, dataset_path: str, model: ModelName,
                        ground_truth: pd.DataFrame) -> Dict[str, Any]:
        """
        Evaluate model on a dataset.
        
        Args:
            dataset_path: Path to image dataset
            model: Model to evaluate
            ground_truth: DataFrame with ground truth labels
            
        Returns:
            Evaluation metrics
        """
        dataset_path = Path(dataset_path)
        results = []
        
        for idx, row in ground_truth.iterrows():
            image_path = dataset_path / row['image_name']
            
            if not image_path.exists():
                logger.warning(f"Image not found: {image_path}")
                continue
            
            # Load image
            image = Image.open(image_path)
            
            # Extract
            start_time = time.time()
            # Note: This would need the full preprocessing pipeline
            # For now, placeholder
            extraction_result = {"document_type": "unknown"}
            inference_time = (time.time() - start_time) * 1000
            
            # Compare with ground truth
            comparison = self._compare_extraction(
                extraction_result,
                row.to_dict()
            )
            
            results.append({
                "image_name": row['image_name'],
                "inference_time_ms": inference_time,
                **comparison
            })
        
        # Calculate aggregate metrics
        metrics = self._calculate_metrics(results)
        
        return {
            "model": model.value,
            "num_samples": len(results),
            "metrics": metrics,
            "detailed_results": results
        }
    
    def _compare_extraction(self, extracted: Dict, ground_truth: Dict) -> Dict[str, Any]:
        """Compare extracted data with ground truth."""
        field_accuracy = {}
        
        fields_to_compare = [
            "document_type", "full_name", "document_number",
            "date_of_birth", "address", "gender"
        ]
        
        for field in fields_to_compare:
            extracted_val = extracted.get(field, "")
            ground_truth_val = ground_truth.get(field, "")
            
            # Simple string comparison (can be enhanced)
            is_correct = str(extracted_val).lower() == str(ground_truth_val).lower()
            field_accuracy[field] = 1.0 if is_correct else 0.0
        
        # Overall accuracy
        avg_accuracy = np.mean(list(field_accuracy.values())) if field_accuracy else 0.0
        
        return {
            "field_accuracy": field_accuracy,
            "overall_accuracy": avg_accuracy
        }
    
    def _calculate_metrics(self, results: List[Dict]) -> Dict[str, Any]:
        """Calculate aggregate metrics from results."""
        if not results:
            return {}
        
        # Field-level accuracy
        field_accuracies = {}
        for field in ["document_type", "full_name", "document_number", 
                     "date_of_birth", "address", "gender"]:
            accuracies = [r["field_accuracy"].get(field, 0) for r in results]
            field_accuracies[field] = np.mean(accuracies) if accuracies else 0.0
        
        # Overall metrics
        overall_accuracies = [r["overall_accuracy"] for r in results]
        extraction_accuracy = np.mean(overall_accuracies)
        
        # Precision, Recall, F1 (for binary classification tasks)
        # Placeholder for now
        precision = extraction_accuracy
        recall = extraction_accuracy
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
        
        # Latency metrics
        latencies = [r["inference_time_ms"] for r in results]
        avg_latency = np.mean(latencies) if latencies else 0.0
        p95_latency = np.percentile(latencies, 95) if latencies else 0.0
        
        # Resource usage
        gpu_memory = self._get_gpu_memory()
        cpu_usage = psutil.cpu_percent()
        
        return {
            "extraction_accuracy": extraction_accuracy,
            "field_accuracy": field_accuracies,
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score,
            "avg_latency_ms": avg_latency,
            "p95_latency_ms": p95_latency,
            "avg_gpu_memory_mb": gpu_memory,
            "avg_cpu_usage_percent": cpu_usage
        }
    
    def _get_gpu_memory(self) -> Optional[float]:
        """Get GPU memory usage in MB."""
        if torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)
        return None
    
    def evaluate_prompt_robustness(self, image: Image.Image, 
                                   model: ModelName) -> Dict[str, Any]:
        """
        Evaluate robustness across different prompt versions.
        
        Args:
            image: Test image
            model: Model to evaluate
            
        Returns:
            Prompt robustness metrics
        """
        from prompts.extraction_prompts import ExtractionPrompts, PromptVersion
        
        results = {}
        
        for version in PromptVersion:
            prompt = ExtractionPrompts.get_extraction_prompt(version)
            
            # Extract with this prompt
            # Note: This would require modifying the extractor to accept custom prompts
            # For now, placeholder
            results[version.value] = {
                "prompt": prompt[:100] + "...",
                "result": "placeholder"
            }
        
        return results
    
    def evaluate_confidence_calibration(self, dataset_path: str,
                                       model: ModelName) -> Dict[str, Any]:
        """
        Evaluate confidence calibration.
        
        Measures how well the model's confidence scores match actual accuracy.
        """
        # Placeholder for confidence calibration evaluation
        # Would require running extraction and comparing confidence with accuracy
        return {
            "expected_calibration_error": 0.0,
            "calibration_plot": "placeholder"
        }
    
    def save_results(self, results: Dict, output_path: str):
        """Save evaluation results to CSV and JSON."""
        output_path = Path(output_path)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save detailed results as CSV
        if "detailed_results" in results:
            df = pd.DataFrame(results["detailed_results"])
            df.to_csv(output_path / "detailed_results.csv", index=False)
        
        # Save summary as JSON
        summary = {k: v for k, v in results.items() if k != "detailed_results"}
        with open(output_path / "summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Results saved to {output_path}")
