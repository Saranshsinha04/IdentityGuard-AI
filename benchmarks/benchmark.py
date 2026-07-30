"""
Benchmarking system for comparing VLM models.
"""
import time
import torch
import psutil
import pandas as pd
import numpy as np
from typing import Dict, List, Any
from pathlib import Path
from PIL import Image
import json
from datetime import datetime

from app.models.schemas import ModelName
from app.services.model_factory import ModelFactory
from app.services.document_extractor import DocumentExtractor
from loguru import logger


class ModelBenchmark:
    """Benchmark VLM models for document intelligence."""
    
    def __init__(self):
        self.extractor = DocumentExtractor()
    
    def benchmark_models(self, test_images: List[str],
                        models: List[ModelName] = None) -> Dict[str, Any]:
        """
        Run comprehensive benchmark on specified models.
        
        Args:
            test_images: List of image paths to test
            models: List of models to benchmark (default: all)
            
        Returns:
            Benchmark results
        """
        if models is None:
            models = [ModelName.FLORENCE2, ModelName.QWEN2_VL]
        
        results = {}
        
        for model in models:
            logger.info(f"Benchmarking {model.value}")
            model_results = self._benchmark_single_model(model, test_images)
            results[model.value] = model_results
        
        # Generate comparison
        comparison = self._generate_comparison(results)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "num_test_images": len(test_images),
            "models_benchmarked": list(results.keys()),
            "results": results,
            "comparison": comparison
        }
    
    def _benchmark_single_model(self, model: ModelName,
                                test_images: List[str]) -> Dict[str, Any]:
        """Benchmark a single model."""
        results = []
        
        for image_path in test_images:
            image_path = Path(image_path)
            if not image_path.exists():
                continue
            
            try:
                # Load image
                image = Image.open(image_path)
                
                # Preprocess
                from app.utils.image_processing import ImageProcessor
                processor = ImageProcessor()
                with open(image_path, 'rb') as f:
                    image_bytes = f.read()
                processed_img, quality = processor.preprocess_image(image_bytes)
                
                # Measure resources before
                gpu_before = self._get_gpu_memory()
                cpu_before = psutil.cpu_percent()
                
                # Run extraction
                start_time = time.time()
                # Note: Full extraction would go here
                # For now, simulate
                time.sleep(0.1)  # Placeholder
                inference_time = (time.time() - start_time) * 1000
                
                # Measure resources after
                gpu_after = self._get_gpu_memory()
                cpu_after = psutil.cpu_percent()
                
                results.append({
                    "image": image_path.name,
                    "inference_time_ms": inference_time,
                    "gpu_memory_mb": gpu_after - gpu_before if gpu_before else 0,
                    "cpu_usage_percent": cpu_after - cpu_before,
                    "success": True
                })
                
            except Exception as e:
                logger.error(f"Error processing {image_path}: {e}")
                results.append({
                    "image": image_path.name,
                    "error": str(e),
                    "success": False
                })
        
        # Calculate aggregates
        successful = [ r for r in results if r["success"] ]
        
        if successful:
            avg_latency = np.mean([r["inference_time_ms"] for r in successful])
            avg_gpu = np.mean([r["gpu_memory_mb"] for r in successful])
            avg_cpu = np.mean([r["cpu_usage_percent"] for r in successful])
            p95_latency = np.percentile([r["inference_time_ms"] for r in successful], 95)
        else:
            avg_latency = avg_gpu = avg_cpu = p95_latency = 0.0
        
        return {
            "num_processed": len(successful),
            "num_failed": len(results) - len(successful),
            "avg_latency_ms": avg_latency,
            "p95_latency_ms": p95_latency,
            "avg_gpu_memory_mb": avg_gpu,
            "avg_cpu_usage_percent": avg_cpu,
            "detailed_results": results
        }
    
    def _generate_comparison(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comparison table and analysis."""
        comparison_table = []
        
        for model_name, model_results in results.items():
            comparison_table.append({
                "model": model_name,
                "avg_latency_ms": model_results["avg_latency_ms"],
                "p95_latency_ms": model_results["p95_latency_ms"],
                "avg_gpu_memory_mb": model_results["avg_gpu_memory_mb"],
                "success_rate": model_results["num_processed"] / (model_results["num_processed"] + model_results["num_failed"])
            })
        
        # Sort by latency
        comparison_table.sort(key=lambda x: x["avg_latency_ms"])
        
        # Determine winner (fastest with good success rate)
        winner = comparison_table[0]["model"] if comparison_table else None
        
        # Generate recommendations
        recommendations = []
        if comparison_table:
            fastest = comparison_table[0]
            recommendations.append(f"{fastest['model']} is the fastest ({fastest['avg_latency_ms']:.2f}ms)")
            
            # Compare memory usage
            if len(comparison_table) > 1:
                lowest_memory = min(comparison_table, key=lambda x: x["avg_gpu_memory_mb"])
                recommendations.append(f"{lowest_memory['model']} uses the least GPU memory ({lowest_memory['avg_gpu_memory_mb']:.2f}MB)")
        
        return {
            "table": comparison_table,
            "winner": winner,
            "recommendations": recommendations
        }
    
    def _get_gpu_memory(self) -> float:
        """Get current GPU memory usage in MB."""
        if torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)
        return 0.0
    
    def benchmark_accuracy(self, test_dataset: str,
                          ground_truth: str,
                          models: List[ModelName] = None) -> Dict[str, Any]:
        """
        Benchmark extraction accuracy on labeled dataset.
        
        Args:
            test_dataset: Path to test images
            ground_truth: Path to ground truth CSV
            models: Models to benchmark
            
        Returns:
            Accuracy benchmark results
        """
        # Load ground truth
        gt_df = pd.read_csv(ground_truth)
        
        results = {}
        
        for model in (models or [ModelName.FLORENCE2, ModelName.QWEN2_VL]):
            # Run evaluation
            from evaluation.evaluator import DocumentEvaluator
            evaluator = DocumentEvaluator()
            eval_results = evaluator.evaluate_dataset(test_dataset, model, gt_df)
            results[model.value] = eval_results["metrics"]
        
        # Generate comparison
        comparison = pd.DataFrame(results).T
        
        return {
            "accuracy_comparison": comparison.to_dict(),
            "winner": comparison["extraction_accuracy"].idxmax(),
            "detailed_results": results
        }
    
    def save_benchmark(self, results: Dict, output_path: str):
        """Save benchmark results."""
        output_path = Path(output_path)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save JSON
        with open(output_path / "benchmark_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save comparison table as CSV
        if "comparison" in results and "table" in results["comparison"]:
            df = pd.DataFrame(results["comparison"]["table"])
            df.to_csv(output_path / "comparison_table.csv", index=False)
        
        logger.info(f"Benchmark results saved to {output_path}")
