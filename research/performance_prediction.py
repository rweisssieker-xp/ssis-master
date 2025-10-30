"""
Performance Prediction Based on Data Volume
This module estimates execution time and resource usage for SSIS packages 
based on data volume and requirement complexity.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import math


class PerformanceFactor(Enum):
    """Factors that affect SSIS package performance"""
    DATA_VOLUME = "data_volume"
    TRANSFORMATION_COMPLEXITY = "transformation_complexity"
    CONNECTION_OVERHEAD = "connection_overhead"
    HARDWARE_RESOURCES = "hardware_resources"
    NETWORK_LATENCY = "network_latency"
    PARALLEL_PROCESSING = "parallel_processing"


@dataclass
class PerformancePrediction:
    """Prediction of performance characteristics for an SSIS package"""
    estimated_execution_time: float  # in seconds
    cpu_utilization: float  # percentage 0-100
    memory_usage_mb: float  # in MB
    disk_io_operations: int
    network_bandwidth_mb: float  # in MB/s
    confidence: float  # 0.0 to 1.0
    bottlenecks: List[str]
    optimization_suggestions: List[str]


@dataclass
class DataVolumeEstimate:
    """Estimated data volume characteristics"""
    record_count: int
    average_record_size_bytes: int
    total_data_size_mb: float
    volume_confidence: float  # 0.0 to 1.0


class PerformancePredictor:
    """
    Predictor that estimates performance based on data volume and requirements
    """
    
    def __init__(self):
        # Define baseline performance metrics for different operations (per 1000 records)
        self.baseline_performance = {
            'extract': {
                'time_per_1000_records': 0.5,  # seconds
                'cpu_per_1000_records': 10,    # percentage
                'memory_per_1000_records': 5, # MB
                'disk_io_per_1000_records': 100, # IO operations
                'network_per_1000_records': 2  # MB transferred
            },
            'transform_simple': {
                'time_per_1000_records': 1.0,
                'cpu_per_1000_records': 20,
                'memory_per_1000_records': 10,
                'disk_io_per_1000_records': 50,
                'network_per_1000_records': 0
            },
            'transform_complex': {
                'time_per_1000_records': 3.0,
                'cpu_per_1000_records': 40,
                'memory_per_1000_records': 25,
                'disk_io_per_1000_records': 150,
                'network_per_1000_records': 0
            },
            'load': {
                'time_per_1000_records': 1.5,
                'cpu_per_1000_records': 25,
                'memory_per_1000_records': 15,
                'disk_io_per_1000_records': 200,
                'network_per_1000_records': 1
            }
        }
        
        # Define complexity multipliers
        self.complexity_multipliers = {
            'simple': 1.0,
            'moderate': 1.5,
            'complex': 2.5,
            'very_complex': 4.0
        }
        
        # Define hardware factors
        self.hardware_factors = {
            'low': 0.5,      # Low-end hardware (slow CPU, limited RAM)
            'medium': 1.0,   # Standard hardware
            'high': 2.0      # High-end hardware (fast CPU, lots of RAM)
        }
    
    def estimate_data_volume(self, requirement_text: str) -> DataVolumeEstimate:
        """
        Estimate data volume based on requirement text.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            DataVolumeEstimate with volume characteristics
        """
        text_lower = requirement_text.lower()
        
        # Extract volume indicators
        record_count = self._extract_record_count(text_lower)
        average_record_size = self._estimate_average_record_size(text_lower)
        
        # Calculate total data size
        total_data_size_mb = (record_count * average_record_size) / (1024 * 1024)
        
        # Estimate confidence based on specificity
        confidence = self._calculate_volume_confidence(text_lower)
        
        return DataVolumeEstimate(
            record_count=record_count,
            average_record_size_bytes=average_record_size,
            total_data_size_mb=total_data_size_mb,
            volume_confidence=confidence
        )
    
    def _extract_record_count(self, text: str) -> int:
        """
        Extract or estimate record count from text.
        """
        # Look for explicit numbers
        number_patterns = [
            r'(\d+)\s*million',
            r'(\d+)\s*mill',
            r'(\d+)\s*thousand',
            r'(\d+)\s*thou',
            r'(\d+)\s*hundred',
            r'(\d+)',
        ]
        
        for pattern in number_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                number = int(match.group(1))
                if 'million' in pattern or 'mill' in pattern:
                    return number * 1000000
                elif 'thousand' in pattern or 'thou' in pattern:
                    return number * 1000
                elif 'hundred' in pattern:
                    return number * 100
                else:
                    # If it's just a plain number, assume it's actual count
                    if number > 10000000:  # If it's a huge number, probably not record count
                        continue
                    return number
        
        # Default estimates based on keywords
        if any(word in text for word in ['large', 'huge', 'massive', 'extensive']):
            return 1000000  # 1 million
        elif any(word in text for word in ['substantial', 'significant']):
            return 100000  # 100 thousand
        elif any(word in text for word in ['small', 'few', 'limited']):
            return 1000  # 1 thousand
        else:
            return 10000  # 10 thousand (default)
    
    def _estimate_average_record_size(self, text: str) -> int:
        """
        Estimate average record size based on content description.
        """
        # Size categories
        size_categories = {
            'small': 100,      # Small records (IDs, flags, etc.)
            'medium': 500,     # Medium records (names, addresses, etc.)
            'large': 2000,     # Large records (descriptions, BLOBs, etc.)
            'very_large': 10000  # Very large records (documents, images, etc.)
        }
        
        # Look for content type indicators
        if any(word in text for word in ['image', 'blob', 'document', 'file', 'attachment']):
            return size_categories['very_large']
        elif any(word in text for word in ['text', 'description', 'comment', 'notes']):
            return size_categories['large']
        elif any(word in text for word in ['address', 'name', 'email', 'contact']):
            return size_categories['medium']
        elif any(word in text for word in ['id', 'flag', 'status', 'code']):
            return size_categories['small']
        else:
            return size_categories['medium']  # Default
    
    def _calculate_volume_confidence(self, text: str) -> float:
        """
        Calculate confidence in volume estimation.
        """
        # Higher confidence if specific numbers are mentioned
        if re.search(r'\d+\s*(million|thousand|hundred)', text, re.IGNORECASE):
            return 0.9
        elif re.search(r'\d+', text):
            return 0.7
        else:
            return 0.5  # Default confidence for estimates
    
    def predict_performance(self, requirement_text: str, 
                          hardware_profile: str = 'medium') -> PerformancePrediction:
        """
        Predict performance based on requirement text and hardware profile.
        
        Args:
            requirement_text: Natural language requirement
            hardware_profile: Hardware profile ('low', 'medium', 'high')
            
        Returns:
            PerformancePrediction with estimated metrics
        """
        # Estimate data volume
        volume_estimate = self.estimate_data_volume(requirement_text)
        record_count = volume_estimate.record_count
        
        # Determine operation types and complexity
        operation_types = self._identify_operations(requirement_text)
        complexity_level = self._assess_complexity(requirement_text)
        
        # Get baseline performance metrics
        baseline = self._get_baseline_metrics(operation_types, complexity_level)
        
        # Scale metrics based on record count
        scaling_factor = record_count / 1000.0  # Baseline is per 1000 records
        
        # Calculate raw metrics
        raw_execution_time = baseline['time_per_1000_records'] * scaling_factor
        raw_cpu = baseline['cpu_per_1000_records'] * scaling_factor
        raw_memory = baseline['memory_per_1000_records'] * scaling_factor
        raw_disk_io = baseline['disk_io_per_1000_records'] * scaling_factor
        raw_network = baseline['network_per_1000_records'] * scaling_factor
        
        # Apply hardware factors
        hardware_factor = self.hardware_factors.get(hardware_profile, 1.0)
        adjusted_execution_time = raw_execution_time / hardware_factor  # Better hardware = faster execution
        adjusted_cpu = min(100.0, raw_cpu / hardware_factor)  # CPU utilization can't exceed 100%
        adjusted_memory = raw_memory * hardware_factor  # Better hardware = more memory available
        adjusted_disk_io = raw_disk_io / hardware_factor  # Better hardware = faster I/O
        adjusted_network = raw_network * hardware_factor  # Better hardware = better networking
        
        # Identify bottlenecks
        bottlenecks = self._identify_bottlenecks(adjusted_execution_time, adjusted_cpu, 
                                               adjusted_memory, adjusted_disk_io, adjusted_network)
        
        # Generate optimization suggestions
        suggestions = self._generate_optimization_suggestions(requirement_text, 
                                                           complexity_level, bottlenecks)
        
        # Calculate overall confidence
        confidence = self._calculate_prediction_confidence(volume_estimate.volume_confidence, 
                                                         complexity_level)
        
        return PerformancePrediction(
            estimated_execution_time=adjusted_execution_time,
            cpu_utilization=min(100.0, adjusted_cpu),
            memory_usage_mb=adjusted_memory,
            disk_io_operations=int(adjusted_disk_io),
            network_bandwidth_mb=adjusted_network,
            confidence=confidence,
            bottlenecks=bottlenecks,
            optimization_suggestions=suggestions
        )
    
    def _identify_operations(self, text: str) -> List[str]:
        """
        Identify operations mentioned in the requirement.
        """
        operations = []
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['extract', 'get', 'pull', 'read']):
            operations.append('extract')
        
        if any(word in text_lower for word in ['transform', 'convert', 'change', 'modify', 'calculate', 'compute', 'aggregate']):
            operations.append('transform')
        
        if any(word in text_lower for word in ['load', 'insert', 'write', 'push', 'send']):
            operations.append('load')
        
        if not operations:
            # Default assumption for ETL process
            operations = ['extract', 'transform', 'load']
        
        return operations
    
    def _assess_complexity(self, text: str) -> str:
        """
        Assess the complexity level of the requirement.
        """
        text_lower = text.lower()
        
        # Count complexity indicators
        simple_indicators = ['simple', 'basic', 'straightforward']
        moderate_indicators = ['some', 'several', 'multiple', 'various']
        complex_indicators = ['complex', 'complicated', 'advanced', 'join', 'aggregate', 'calculate', 'compute']
        very_complex_indicators = ['highly complex', 'very complicated', 'extremely advanced', 
                                 'machine learning', 'ai', 'neural network']
        
        # Scoring system
        simple_score = sum(1 for word in simple_indicators if word in text_lower)
        moderate_score = sum(1 for word in moderate_indicators if word in text_lower)
        complex_score = sum(1 for word in complex_indicators if word in text_lower)
        very_complex_score = sum(1 for word in very_complex_indicators if word in text_lower)
        
        # Determine level based on scores
        if very_complex_score > 0 or complex_score > 3:
            return 'very_complex'
        elif complex_score > 1 or moderate_score > 3:
            return 'complex'
        elif moderate_score > 1 or simple_score > 2:
            return 'moderate'
        else:
            return 'simple'
    
    def _get_baseline_metrics(self, operations: List[str], complexity_level: str) -> Dict[str, float]:
        """
        Get baseline performance metrics based on operations and complexity.
        """
        # Combine metrics for all operations
        combined_metrics = {
            'time_per_1000_records': 0.0,
            'cpu_per_1000_records': 0.0,
            'memory_per_1000_records': 0.0,
            'disk_io_per_1000_records': 0.0,
            'network_per_1000_records': 0.0
        }
        
        complexity_multiplier = self.complexity_multipliers.get(complexity_level, 1.0)
        
        for operation in operations:
            if operation == 'extract':
                for metric in combined_metrics:
                    combined_metrics[metric] += self.baseline_performance['extract'][metric]
            elif operation == 'transform':
                # For transform, use complexity level to choose appropriate baseline
                transform_level = 'transform_complex' if complexity_level in ['complex', 'very_complex'] else 'transform_simple'
                for metric in combined_metrics:
                    combined_metrics[metric] += self.baseline_performance[transform_level][metric]
            elif operation == 'load':
                for metric in combined_metrics:
                    combined_metrics[metric] += self.baseline_performance['load'][metric]
        
        # Apply complexity multiplier
        for metric in combined_metrics:
            combined_metrics[metric] *= complexity_multiplier
        
        return combined_metrics
    
    def _identify_bottlenecks(self, execution_time: float, cpu: float, memory: float, 
                            disk_io: int, network: float) -> List[str]:
        """
        Identify performance bottlenecks.
        """
        bottlenecks = []
        
        if cpu > 80:
            bottlenecks.append("CPU utilization is high (>80%)")
        
        if memory > 4000:  # Assuming 4GB threshold
            bottlenecks.append("Memory usage is high (>4GB)")
        
        if disk_io > 100000:  # High I/O operations
            bottlenecks.append("Disk I/O operations are excessive")
        
        if network > 100:  # High network bandwidth
            bottlenecks.append("Network bandwidth usage is high")
        
        if execution_time > 3600:  # More than 1 hour
            bottlenecks.append("Execution time is extremely long (>1 hour)")
        elif execution_time > 600:  # More than 10 minutes
            bottlenecks.append("Execution time is long (>10 minutes)")
        
        return bottlenecks
    
    def _generate_optimization_suggestions(self, requirement_text: str, 
                                          complexity_level: str, 
                                          bottlenecks: List[str]) -> List[str]:
        """
        Generate optimization suggestions based on analysis.
        """
        suggestions = []
        text_lower = requirement_text.lower()
        
        # Suggestions based on bottlenecks
        if "CPU utilization is high" in bottlenecks:
            suggestions.append("Consider parallel processing to distribute CPU load")
            suggestions.append("Optimize transformations to reduce CPU-intensive operations")
        
        if "Memory usage is high" in bottlenecks:
            suggestions.append("Implement batch processing to reduce memory footprint")
            suggestions.append("Use streaming data processing instead of loading everything into memory")
        
        if "Disk I/O operations are excessive" in bottlenecks:
            suggestions.append("Use bulk insert operations instead of row-by-row inserts")
            suggestions.append("Implement staging tables to reduce direct I/O operations")
        
        if "Network bandwidth usage is high" in bottlenecks:
            suggestions.append("Consider compressing data during transfer")
            suggestions.append("Use more efficient data transfer protocols")
        
        if "Execution time is extremely long" in bottlenecks:
            suggestions.append("Implement incremental loading to process data in chunks")
            suggestions.append("Use partitioning to process data in parallel")
        
        # Suggestions based on complexity
        if complexity_level in ['complex', 'very_complex']:
            suggestions.append("Break complex transformations into multiple simpler steps")
            suggestions.append("Consider moving complex logic to database queries")
        
        # General suggestions
        if 'daily' in text_lower:
            suggestions.append("Schedule during off-peak hours to minimize resource contention")
        
        if 'real-time' in text_lower or 'immediate' in text_lower:
            suggestions.append("Consider stream processing instead of batch processing for real-time requirements")
        
        if not suggestions:
            suggestions.append("Consider implementing logging and monitoring to identify actual performance bottlenecks during execution")
            suggestions.append("Test with realistic data volumes to validate performance predictions")
        
        return suggestions
    
    def _calculate_prediction_confidence(self, volume_confidence: float, complexity_level: str) -> float:
        """
        Calculate overall confidence in the performance prediction.
        """
        # Base confidence from volume estimation
        confidence = volume_confidence
        
        # Adjust for complexity level
        if complexity_level == 'simple':
            confidence *= 0.9
        elif complexity_level == 'moderate':
            confidence *= 0.7
        elif complexity_level == 'complex':
            confidence *= 0.5
        elif complexity_level == 'very_complex':
            confidence *= 0.3
        
        # Clamp between 0.1 and 0.9
        return max(0.1, min(0.9, confidence))


class PerformancePredictionSystem:
    """
    Main system for performance prediction based on data volume
    """
    
    def __init__(self):
        self.predictor = PerformancePredictor()
    
    def predict_performance(self, requirement_text: str, 
                          hardware_profile: str = 'medium') -> PerformancePrediction:
        """
        Predict performance for an SSIS package based on requirements.
        
        Args:
            requirement_text: Natural language requirement
            hardware_profile: Hardware profile ('low', 'medium', 'high')
            
        Returns:
            PerformancePrediction with estimated metrics
        """
        return self.predictor.predict_performance(requirement_text, hardware_profile)
    
    def generate_performance_report(self, prediction: PerformancePrediction, 
                                   volume_estimate: DataVolumeEstimate) -> str:
        """
        Generate a human-readable performance report.
        """
        report = []
        report.append("SSIS Package Performance Prediction Report")
        report.append("=" * 45)
        report.append("")
        report.append(f"DATA VOLUME ESTIMATE:")
        report.append(f"  Record Count: {volume_estimate.record_count:,}")
        report.append(f"  Average Record Size: {volume_estimate.average_record_size_bytes:,} bytes")
        report.append(f"  Total Data Size: {volume_estimate.total_data_size_mb:,.2f} MB")
        report.append(f"  Volume Confidence: {volume_estimate.volume_confidence:.2f}")
        report.append("")
        
        report.append(f"PERFORMANCE PREDICTION:")
        report.append(f"  Estimated Execution Time: {prediction.estimated_execution_time:,.2f} seconds")
        if prediction.estimated_execution_time > 3600:
            report.append(f"    ({prediction.estimated_execution_time/3600:.2f} hours)")
        elif prediction.estimated_execution_time > 60:
            report.append(f"    ({prediction.estimated_execution_time/60:.2f} minutes)")
        
        report.append(f"  CPU Utilization: {prediction.cpu_utilization:.1f}%")
        report.append(f"  Memory Usage: {prediction.memory_usage_mb:,.2f} MB")
        report.append(f"  Disk I/O Operations: {prediction.disk_io_operations:,}")
        report.append(f"  Network Bandwidth: {prediction.network_bandwidth_mb:.2f} MB/s")
        report.append(f"  Prediction Confidence: {prediction.confidence:.2f}")
        report.append("")
        
        if prediction.bottlenecks:
            report.append("IDENTIFIED BOTTLENECKS:")
            for bottleneck in prediction.bottlenecks:
                report.append(f"  - {bottleneck}")
            report.append("")
        
        if prediction.optimization_suggestions:
            report.append("OPTIMIZATION SUGGESTIONS:")
            for suggestion in prediction.optimization_suggestions:
                report.append(f"  - {suggestion}")
            report.append("")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Performance Prediction Based on Data Volume")
    print("=" * 45)
    
    # Initialize the performance prediction system
    perf_system = PerformancePredictionSystem()
    
    # Test requirements with different data volumes and complexities
    test_requirements = [
        "Extract 500,000 customer records from Customer table to Customer_Staging table",
        "Load millions of transaction records with complex aggregations and transformations",
        "Process small dataset of 10,000 records with simple field mappings",
        "Extract large dataset with real-time processing requirements and complex joins",
        "Daily batch processing of substantial sales data with incremental updates",
        "Load massive dataset of documents and BLOBs with metadata extraction"
    ]
    
    hardware_profiles = ['low', 'medium', 'high']
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req}")
        
        # Estimate data volume
        volume_estimate = perf_system.predictor.estimate_data_volume(req)
        print(f"Estimated Volume: {volume_estimate.record_count:,} records")
        print(f"Data Size: {volume_estimate.total_data_size_mb:,.2f} MB")
        print(f"Confidence: {volume_estimate.volume_confidence:.2f}")
        
        # Predict performance for different hardware profiles
        for profile in hardware_profiles:
            prediction = perf_system.predict_performance(req, profile)
            
            print(f"\n{profile.upper()} Profile Prediction:")
            print(f"  Execution Time: {prediction.estimated_execution_time:,.2f} seconds")
            if prediction.estimated_execution_time > 60:
                print(f"    ({prediction.estimated_execution_time/60:.2f} minutes)")
            print(f"  CPU: {prediction.cpu_utilization:.1f}%")
            print(f"  Memory: {prediction.memory_usage_mb:,.2f} MB")
            print(f"  Bottlenecks: {len(prediction.bottlenecks)}")
            print(f"  Suggestions: {len(prediction.optimization_suggestions)}")
    
    # Generate detailed reports for a couple of examples
    print(f"\n{'='*60}")
    print("DETAILED PERFORMANCE REPORTS")
    print("="*60)
    
    # Detailed report for a complex requirement
    complex_req = "Load millions of transaction records with complex aggregations and transformations"
    complex_volume = perf_system.predictor.estimate_data_volume(complex_req)
    complex_perf = perf_system.predict_performance(complex_req, 'medium')
    complex_report = perf_system.generate_performance_report(complex_perf, complex_volume)
    print(complex_report)
    
    print(f"\n{'-'*60}")
    
    # Detailed report for a simple requirement
    simple_req = "Extract 10,000 customer records from Customer table to Customer_Staging table"
    simple_volume = perf_system.predictor.estimate_data_volume(simple_req)
    simple_perf = perf_system.predict_performance(simple_req, 'medium')
    simple_report = perf_system.generate_performance_report(simple_perf, simple_volume)
    print(simple_report)
    
    print(f"\nPerformance Prediction System successfully implemented!")
    print("The system estimates execution time and resource usage for SSIS packages based on data volume.")