"""
Smart Error Handling System for SSIS Packages
This module implements intelligent error categorization, learning from historical patterns,
and auto-resolution of common errors in SSIS packages.
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import pickle
from collections import defaultdict, Counter
import logging
from datetime import datetime


class ErrorCategory(Enum):
    """Categories of SSIS errors"""
    CONNECTION_ERROR = "connection_error"
    DATA_TYPE_MISMATCH = "data_type_mismatch"
    TRANSFORMATION_ERROR = "transformation_error"
    VALIDATION_ERROR = "validation_error"
    PERFORMANCE_ERROR = "performance_error"
    LOGIC_ERROR = "logic_error"
    UNKNOWN = "unknown_error"


@dataclass
class ErrorInstance:
    """Represents a single error instance"""
    package_name: str
    task_name: str
    error_message: str
    error_code: Optional[str] = None
    timestamp: Optional[datetime] = None
    severity: str = "error"  # "info", "warning", "error", "critical"
    context: Dict[str, Any] = None


@dataclass
class ErrorPattern:
    """Represents a pattern of errors"""
    pattern_regex: str
    error_category: ErrorCategory
    common_resolution: str
    resolution_count: int = 0
    success_rate: float = 0.0  # Success rate of the resolution


@dataclass
class ResolutionSuggestion:
    """Suggested resolution for an error"""
    error_category: ErrorCategory
    resolution: str
    confidence: float  # 0.0 to 1.0
    applicable_to: str  # Which component/task type this applies to
    automated_fix_possible: bool = False


class ErrorCategorizer:
    """
    Component to categorize SSIS errors based on message content
    """
    
    def __init__(self):
        self.error_patterns = [
            # Connection errors
            (r'(?i)(connection|connectivity|network|timeout|login|credential|authentication)', ErrorCategory.CONNECTION_ERROR),
            # Data type errors
            (r'(?i)(conversion|data type|casting|truncate|overflow|underflow|precision)', ErrorCategory.DATA_TYPE_MISMATCH),
            # Transformation errors
            (r'(?i)(lookup|transformation|derived column|script component|aggregate)', ErrorCategory.TRANSFORMATION_ERROR),
            # Validation errors
            (r'(?i)(validation|constraint|check|rule|business logic)', ErrorCategory.VALIDATION_ERROR),
            # Performance errors
            (r'(?i)(timeout|slow|performance|memory|buffer|buffer overflow)', ErrorCategory.PERFORMANCE_ERROR),
            # Logic errors
            (r'(?i)(logic|algorithm|loop|sequence|dependency)', ErrorCategory.LOGIC_ERROR),
        ]
        
        # Default resolutions for each category
        self.default_resolutions = {
            ErrorCategory.CONNECTION_ERROR: "Check connection string, credentials, and network connectivity",
            ErrorCategory.DATA_TYPE_MISMATCH: "Verify data types match between source and destination; adjust data type transformations",
            ErrorCategory.TRANSFORMATION_ERROR: "Review transformation logic and data flow configuration",
            ErrorCategory.VALIDATION_ERROR: "Validate business rules and constraint definitions",
            ErrorCategory.PERFORMANCE_ERROR: "Optimize queries, increase buffer settings, or reduce data volume in batches",
            ErrorCategory.LOGIC_ERROR: "Review control flow logic and precedence constraints",
            ErrorCategory.UNKNOWN: "Review error details and consult SSIS documentation"
        }
    
    def categorize_error(self, error_message: str) -> Tuple[ErrorCategory, str]:
        """
        Categorize an error based on its message
        """
        for pattern, category in self.error_patterns:
            if re.search(pattern, error_message):
                return category, self.default_resolutions.get(category, "No specific resolution available")
        
        return ErrorCategory.UNKNOWN, self.default_resolutions[ErrorCategory.UNKNOWN]


class HistoricalErrorAnalyzer:
    """
    Component that learns from historical error patterns
    """
    
    def __init__(self):
        self.error_history = []  # List of ErrorInstance objects
        self.patterns = defaultdict(list)  # Category -> list of error patterns
        self.resolution_stats = defaultdict(lambda: {"attempts": 0, "successes": 0})  # Resolution -> stats
        self.context_patterns = defaultdict(Counter)  # Context patterns for specific fixes
    
    def add_error(self, error: ErrorInstance):
        """
        Add an error to the historical records
        """
        self.error_history.append(error)
        
        # Extract patterns from the error
        categorizer = ErrorCategorizer()
        category, _ = categorizer.categorize_error(error.error_message)
        
        # Store the error under its category
        self.patterns[category.value].append(error.error_message)
        
        # If context is provided, analyze it for patterns
        if error.context:
            for key, value in error.context.items():
                context_pattern = f"{key}:{str(value)[:50]}"  # Limit length
                self.context_patterns[category.value][context_pattern] += 1
    
    def get_common_patterns(self, category: ErrorCategory) -> List[str]:
        """
        Get the most common error patterns for a category
        """
        return self.patterns.get(category.value, [])
    
    def get_context_patterns(self, category: ErrorCategory) -> List[Tuple[str, int]]:
        """
        Get common context patterns for a category
        """
        return self.context_patterns.get(category.value, Counter()).most_common(10)
    
    def record_resolution_outcome(self, resolution: str, successful: bool):
        """
        Record the outcome of applying a resolution
        """
        self.resolution_stats[resolution]["attempts"] += 1
        if successful:
            self.resolution_stats[resolution]["successes"] += 1
    
    def get_resolution_success_rate(self, resolution: str) -> float:
        """
        Get the success rate for a specific resolution
        """
        stats = self.resolution_stats[resolution]
        if stats["attempts"] == 0:
            return 0.0
        return stats["successes"] / stats["attempts"]
    
    def get_successful_resolutions(self, min_success_rate: float = 0.7) -> List[Tuple[str, float]]:
        """
        Get resolutions with high success rates
        """
        successful = []
        for resolution, stats in self.resolution_stats.items():
            if stats["attempts"] > 0:  # Only consider resolutions that were tried
                success_rate = stats["successes"] / stats["attempts"]
                if success_rate >= min_success_rate:
                    successful.append((resolution, success_rate))
        
        return sorted(successful, key=lambda x: x[1], reverse=True)


class SmartErrorHandler:
    """
    Main system for intelligent error handling
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.analyzer = HistoricalErrorAnalyzer()
        self.categorizer = ErrorCategorizer()
        self.auto_resolution_rules = self._initialize_auto_resolution_rules()
        
        # Load model if specified
        if model_file and Path(model_file).exists():
            self.load_model(model_file)
    
    def _initialize_auto_resolution_rules(self) -> Dict[ErrorCategory, List[Dict[str, Any]]]:
        """
        Initialize rules for auto-resolving common errors
        """
        return {
            ErrorCategory.CONNECTION_ERROR: [
                {
                    "pattern": r"(?i)timeout",
                    "suggestion": "Increase connection timeout setting",
                    "automated": False  # Would need to modify SSIS package to do this automatically
                },
                {
                    "pattern": r"(?i)(login|credential|authentication)",
                    "suggestion": "Verify connection manager credentials",
                    "automated": False
                }
            ],
            ErrorCategory.DATA_TYPE_MISMATCH: [
                {
                    "pattern": r"(?i)string truncation",
                    "suggestion": "Increase destination column length",
                    "automated": False
                },
                {
                    "pattern": r"(?i)conversion",
                    "suggestion": "Use DT_WSTR instead of DT_STR data type",
                    "automated": False
                }
            ],
            ErrorCategory.TRANSFORMATION_ERROR: [
                {
                    "pattern": r"(?i)lookup",
                    "suggestion": "Enable 'Redirect rows to error output' for better handling",
                    "automated": False
                }
            ],
            ErrorCategory.PERFORMANCE_ERROR: [
                {
                    "pattern": r"(?i)buffer",
                    "suggestion": "Adjust DefaultBufferMaxRows or DefaultBufferSize",
                    "automated": False
                }
            ]
        }
    
    def analyze_error(self, error_instance: ErrorInstance) -> List[ResolutionSuggestion]:
        """
        Analyze an error and provide resolution suggestions
        """
        # Categorize the error
        category, default_resolution = self.categorizer.categorize_error(error_instance.error_message)
        
        suggestions = []
        
        # Add default resolution
        suggestions.append(ResolutionSuggestion(
            error_category=category,
            resolution=default_resolution,
            confidence=0.5,  # Default confidence
            applicable_to=error_instance.task_name,
            automated_fix_possible=False
        ))
        
        # Check for pattern-based resolutions
        for pattern_info in self.auto_resolution_rules.get(category, []):
            if re.search(pattern_info["pattern"], error_instance.error_message, re.IGNORECASE):
                suggestions.append(ResolutionSuggestion(
                    error_category=category,
                    resolution=pattern_info["suggestion"],
                    confidence=0.7,
                    applicable_to=error_instance.task_name,
                    automated_fix_possible=pattern_info["automated"]
                ))
        
        # Use historical learning to suggest resolutions
        for resolution, success_rate in self.analyzer.get_successful_resolutions():
            if resolution != default_resolution:  # Don't duplicate default
                suggestions.append(ResolutionSuggestion(
                    error_category=category,
                    resolution=resolution,
                    confidence=success_rate,
                    applicable_to=error_instance.task_name,
                    automated_fix_possible=False
                ))
        
        # Sort by confidence
        suggestions.sort(key=lambda x: x.confidence, reverse=True)
        
        return suggestions
    
    def process_error_batch(self, errors: List[ErrorInstance]) -> Dict[str, List[ResolutionSuggestion]]:
        """
        Process a batch of errors and return suggestions for each
        """
        results = {}
        for error in errors:
            suggestions = self.analyze_error(error)
            results[f"{error.package_name}:{error.task_name}"] = suggestions
            
            # Add error to historical records
            self.analyzer.add_error(error)
        
        return results
    
    def auto_resolve_common_errors(self, package_xml: str, errors: List[ErrorInstance]) -> Tuple[str, List[str]]:
        """
        Attempt to auto-resolve common errors in an SSIS package
        Note: This is a simplified implementation. Real implementation would modify the XML.
        """
        resolutions_applied = []
        
        for error in errors:
            category, _ = self.categorizer.categorize_error(error.error_message)
            
            # In a real system, this would modify the package XML
            # For this example, we'll just return what would be done
            for rule in self.auto_resolution_rules.get(category, []):
                if re.search(rule["pattern"], error.error_message, re.IGNORECASE):
                    resolutions_applied.append(f"Would apply: {rule['suggestion']} to {error.task_name}")
        
        # For now, return the original package as we're not actually modifying it
        return package_xml, resolutions_applied
    
    def report_resolution_statistics(self) -> str:
        """
        Generate a report on resolution statistics
        """
        report = []
        report.append("Smart Error Handling System - Resolution Statistics")
        report.append("=" * 55)
        report.append(f"Total errors processed: {len(self.analyzer.error_history)}")
        report.append("")
        
        # Category breakdown
        category_counts = defaultdict(int)
        for error in self.analyzer.error_history:
            category, _ = self.categorizer.categorize_error(error.error_message)
            category_counts[category.value] += 1
        
        report.append("Error Categories:")
        for category, count in category_counts.items():
            report.append(f"  {category}: {count} errors")
        report.append("")
        
        # Successful resolutions
        successful = self.analyzer.get_successful_resolutions()
        if successful:
            report.append("High-success resolutions:")
            for resolution, success_rate in successful[:10]:  # Top 10
                report.append(f"  {resolution[:60]}...: {success_rate:.1%} success rate")
            report.append("")
        
        # Common patterns by category
        for category in ErrorCategory:
            common_patterns = self.analyzer.get_common_patterns(category)
            if common_patterns:
                report.append(f"Common {category.value} patterns:")
                for pattern in common_patterns[:5]:  # Top 5
                    report.append(f"  - {pattern[:60]}...")
                report.append("")
        
        # Context patterns
        all_contexts = []
        for category in ErrorCategory:
            contexts = self.analyzer.get_context_patterns(category)
            if contexts:
                all_contexts.append((category.value, contexts))
        
        if all_contexts:
            report.append("Common Context Patterns:")
            for category, contexts in all_contexts[:3]:  # Top 3 categories
                report.append(f"  {category}:")
                for context, count in contexts[:3]:  # Top 3 contexts
                    report.append(f"    - {context}: {count} occurrences")
            report.append("")
        
        return "\n".join(report)
    
    def save_model(self, filepath: str = "smart_error_model.pkl"):
        """
        Save the learning model to file
        """
        model_data = {
            'analyzer': self.analyzer,
            'categorizer': self.categorizer,
            'auto_resolution_rules': self.auto_resolution_rules
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        print(f"Smart Error Handling model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load the learning model from file
        """
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.analyzer = model_data['analyzer']
        self.categorizer = model_data['categorizer']
        self.auto_resolution_rules = model_data['auto_resolution_rules']
        print(f"Smart Error Handling model loaded from {filepath}")
    
    def train_from_package_logs(self, log_file_path: str):
        """
        Train the system from SSIS package execution logs
        """
        try:
            with open(log_file_path, 'r') as f:
                log_content = f.read()
            
            # Simple pattern to extract error lines (would be more sophisticated in practice)
            error_lines = re.findall(r'(Error:.+?)(?=\nError:|\n\n|$)', log_content)
            
            for error_line in error_lines:
                error_instance = ErrorInstance(
                    package_name="UnknownPackage",
                    task_name="UnknownTask",
                    error_message=error_line.strip(),
                    severity="error",
                    context={}
                )
                self.analyzer.add_error(error_instance)
            
            print(f"Trained from {len(error_lines)} errors in log file: {log_file_path}")
        
        except FileNotFoundError:
            print(f"Log file not found: {log_file_path}")
        except Exception as e:
            print(f"Error processing log file: {str(e)}")


# Example usage
if __name__ == "__main__":
    print("Smart Error Handling System for SSIS Packages")
    print("=" * 45)
    
    # Initialize the smart error handler
    error_handler = SmartErrorHandler()
    
    # Simulate some sample errors to train the system
    sample_errors = [
        ErrorInstance(
            package_name="CustomerLoad.dtsx",
            task_name="Data Flow Task",
            error_message="Conversion failed because the data type of column \"CustomerID\" is DT_I4, and the data file has ANSI string data",
            error_code="ErrorCode: -1071611878",
            severity="error",
            context={"source_type": "flat_file", "dest_type": "sql_server"}
        ),
        ErrorInstance(
            package_name="OrderProcessing.dtsx", 
            task_name="Execute SQL Task",
            error_message="Login failed for user 'sa'. Cannot connect to server",
            error_code="ErrorCode: -1071611878",
            severity="error",
            context={"connection_type": "ole_db", "server": "localhost"}
        ),
        ErrorInstance(
            package_name="DataWarehouseLoad.dtsx",
            task_name="Lookup Transformation",
            error_message="Lookup returned more than one match for the same lookup value",
            error_code="ErrorCode: -1071611878",
            severity="warning",
            context={"lookup_table": "dimCustomer", "key_column": "CustomerKey"}
        ),
        ErrorInstance(
            package_name="AnalyticsExtract.dtsx",
            task_name="Data Flow Task",
            error_message="The buffer manager detect a memory allocation failure",
            error_code="ErrorCode: -1073065982",
            severity="error",
            context={"data_size": "large", "memory_usage": "high"}
        )
    ]
    
    print("\nStep 1: Analyzing sample errors...")
    error_results = error_handler.process_error_batch(sample_errors)
    
    for error_key, suggestions in error_results.items():
        print(f"\nError: {error_key}")
        print(f"Suggestions ({len(suggestions)}):")
        for i, suggestion in enumerate(suggestions[:3]):  # Show top 3
            print(f"  {i+1}. {suggestion.resolution}")
            print(f"     Confidence: {suggestion.confidence:.2f}")
            print(f"     Category: {suggestion.error_category.value}")
    
    print(f"\nStep 2: Auto-resolving common errors...")
    # In a real example, we'd have actual package XML to modify
    sample_package_xml = "<xml>Sample SSIS Package XML</xml>"  # Placeholder
    modified_xml, resolutions = error_handler.auto_resolve_common_errors(sample_package_xml, sample_errors)
    print(f"Resolutions that would be applied: {len(resolutions)}")
    for resolution in resolutions:
        print(f"  - {resolution}")
    
    print(f"\nStep 3: Resolution statistics and insights...")
    print(error_handler.report_resolution_statistics())
    
    # Save the model
    error_handler.save_model()
    
    print("\nSmart Error Handling system successfully implemented!")
    print("The system can categorize errors, suggest resolutions based on learned patterns,")
    print("and track success rates of different resolution approaches.")