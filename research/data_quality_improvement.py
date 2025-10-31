"""
Data Quality Improvement System Based on Pattern Recognition
This module analyzes data and data processing patterns to suggest quality improvements.
"""

import re
import statistics
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from collections import defaultdict, Counter
import json


class QualityIssueType(Enum):
    """Types of data quality issues"""
    MISSING_VALUES = "missing_values"
    DUPLICATE_RECORDS = "duplicate_records"
    INCONSISTENT_FORMAT = "inconsistent_format"
    INVALID_RANGE = "invalid_range"
    LOGICAL_INCONSISTENCY = "logical_inconsistency"
    DATA_TYPE_ERROR = "data_type_error"
    REFERENTIAL_INTEGRITY = "referential_integrity"


class ImprovementSuggestion(Enum):
    """Types of improvement suggestions"""
    VALIDATION_RULE = "validation_rule"
    DATA_PROFILING = "data_profiling"
    STANDARDIZATION = "standardization"
    DEDUPLICATION = "deduplication"
    RANGE_CHECK = "range_check"
    FORMAT_CHECK = "format_check"
    REFERENTIAL_CHECK = "referential_check"


@dataclass
class QualityIssue:
    """Represents a data quality issue"""
    issue_type: QualityIssueType
    field_name: str
    severity: str  # "low", "medium", "high", "critical"
    occurrence_count: int
    occurrence_percentage: float
    example_values: List[str]
    suggested_improvement: ImprovementSuggestion
    confidence: float  # 0.0 to 1.0


@dataclass
class ImprovementSuggestionResult:
    """Result of improvement suggestion"""
    field_name: str
    suggestion_type: ImprovementSuggestion
    description: str
    implementation_notes: List[str]
    potential_benefit: str
    confidence: float


class DataProfiler:
    """
    Component to profile data and identify quality issues
    """
    
    def __init__(self):
        self.patterns = {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\+?1?-?\.?\s?\(?(\d{3})\)?[\s\.-]?(\d{3})[\s\.-]?(\d{4})$',
            'date': r'^\d{4}-\d{2}-\d{2}$',
            'us_zip': r'^\d{5}(-\d{4})?$',
            'credit_card': r'^(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13})$',
            'ssn': r'^\d{3}-\d{2}-\d{4}$'
        }
    
    def profile_data(self, data: List[Dict[str, Any]], sample_size: int = None) -> Dict[str, Any]:
        """
        Profile data to identify potential quality issues.
        
        Args:
            data: List of records to profile
            sample_size: Number of records to sample (None for all)
            
        Returns:
            Dictionary with profiling results
        """
        if not data:
            return {"error": "No data provided"}
        
        # Sample data if needed
        if sample_size and sample_size < len(data):
            sampled_data = data[:sample_size]
        else:
            sampled_data = data
        
        total_records = len(sampled_data)
        fields = set()
        field_profiles = defaultdict(lambda: {
            'values': [],
            'null_count': 0,
            'unique_count': 0,
            'data_types': Counter(),
            'patterns': Counter(),
            'min': None,
            'max': None,
            'mean': None
        })
        
        # Collect field values and basic stats
        for record in sampled_data:
            for field, value in record.items():
                fields.add(field)
                field_profiles[field]['values'].append(value)
                
                # Check for null/empty values
                if value is None or value == "" or (isinstance(value, str) and value.strip() == ""):
                    field_profiles[field]['null_count'] += 1
                
                # Track data types
                if value is not None:
                    field_profiles[field]['data_types'][type(value).__name__] += 1
        
        # Calculate additional statistics for each field
        for field in fields:
            values = [v for v in field_profiles[field]['values'] if v is not None and str(v).strip() != ""]
            
            if not values:
                continue
            
            # Calculate unique count
            unique_values = set(str(v) for v in values)
            field_profiles[field]['unique_count'] = len(unique_values)
            
            # Calculate min, max, mean for numeric fields
            numeric_values = []
            for v in values:
                try:
                    num_val = float(v)
                    numeric_values.append(num_val)
                except (ValueError, TypeError):
                    continue
            
            if numeric_values:
                field_profiles[field]['min'] = min(numeric_values)
                field_profiles[field]['max'] = max(numeric_values)
                field_profiles[field]['mean'] = statistics.mean(numeric_values)
            
            # Check for pattern matches
            for value in values[:100]:  # Limit to first 100 values for performance
                str_value = str(value)
                for pattern_name, pattern in self.patterns.items():
                    if re.match(pattern, str_value):
                        field_profiles[field]['patterns'][pattern_name] += 1
        
        return {
            'total_records': total_records,
            'sampled_records': len(sampled_data),
            'fields': list(fields),
            'field_profiles': dict(field_profiles)
        }


class PatternRecognizer:
    """
    Component to recognize patterns that indicate data quality issues
    """
    
    def __init__(self):
        self.quality_patterns = {
            'inconsistent_case': {
                'pattern': r'([A-Z][a-z]+ [A-Z][a-z]+)',  # Proper name format
                'description': 'Inconsistent case formatting in names'
            },
            'multiple_spaces': {
                'pattern': r'\s{2,}',
                'description': 'Multiple consecutive spaces in text fields'
            },
            'suspicious_values': {
                'values': ['N/A', 'NULL', 'null', 'Null', 'none', 'None', 'nan', 'NaN', 'Nan', '999', '999999999'],
                'description': 'Suspicious placeholder values'
            }
        }
    
    def identify_quality_issues(self, data_profile: Dict[str, Any]) -> List[QualityIssue]:
        """
        Identify data quality issues based on the profile.
        
        Args:
            data_profile: Result from DataProfiler.profile_data
            
        Returns:
            List of identified quality issues
        """
        issues = []
        total_records = data_profile['total_records']
        
        for field, profile in data_profile['field_profiles'].items():
            # Check for missing values
            missing_pct = (profile['null_count'] / total_records) * 100
            if missing_pct > 5:  # More than 5% missing
                severity = "high" if missing_pct > 20 else ("medium" if missing_pct > 10 else "low")
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.MISSING_VALUES,
                    field_name=field,
                    severity=severity,
                    occurrence_count=profile['null_count'],
                    occurrence_percentage=missing_pct,
                    example_values=[],
                    suggested_improvement=ImprovementSuggestion.VALIDATION_RULE,
                    confidence=0.8
                ))
            
            # Check for duplicates
            unique_count = profile['unique_count']
            total_non_null = len(profile['values']) - profile['null_count']
            if unique_count < total_non_null:  # There are duplicates
                duplicate_count = total_non_null - unique_count
                duplicate_pct = (duplicate_count / total_records) * 100
                if duplicate_pct > 1:  # More than 1% duplicates
                    severity = "high" if duplicate_pct > 5 else "medium"
                    issues.append(QualityIssue(
                        issue_type=QualityIssueType.DUPLICATE_RECORDS,
                        field_name=field,
                        severity=severity,
                        occurrence_count=duplicate_count,
                        occurrence_percentage=duplicate_pct,
                        example_values=[],
                        suggested_improvement=ImprovementSuggestion.DEDUPLICATION,
                        confidence=0.7
                    ))
            
            # Check for data type inconsistencies
            if len(profile['data_types']) > 1:
                severity = "high" if len(profile['data_types']) > 2 else "medium"
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.DATA_TYPE_ERROR,
                    field_name=field,
                    severity=severity,
                    occurrence_count=sum(profile['data_types'].values()),
                    occurrence_percentage=100.0,
                    example_values=[],
                    suggested_improvement=ImprovementSuggestion.VALIDATION_RULE,
                    confidence=0.9
                ))
        
        return issues


class ImprovementSuggester:
    """
    Component to suggest improvements based on identified issues
    """
    
    def __init__(self):
        self.improvement_templates = {
            ImprovementSuggestion.VALIDATION_RULE: {
                "description": "Implement validation rule to check data consistency",
                "implementation_notes": [
                    "Add validation task to SSIS package",
                    "Define business rules for the field",
                    "Set up error handling for invalid data"
                ],
                "potential_benefit": "Prevents invalid data from entering the system"
            },
            ImprovementSuggestion.DATA_PROFILING: {
                "description": "Implement data profiling to understand data characteristics",
                "implementation_notes": [
                    "Add profiling task to package",
                    "Analyze results regularly",
                    "Adjust business rules based on profiling results"
                ],
                "potential_benefit": "Better understanding of data patterns and issues"
            },
            ImprovementSuggestion.STANDARDIZATION: {
                "description": "Standardize data format to ensure consistency",
                "implementation_notes": [
                    "Add transformation to clean/standardize data",
                    "Apply consistent formatting rules",
                    "Use reference data for standardization"
                ],
                "potential_benefit": "Consistent data format across the system"
            },
            ImprovementSuggestion.DEDUPLICATION: {
                "description": "Implement deduplication logic to remove duplicate records",
                "implementation_notes": [
                    "Add lookup to check for existing records",
                    "Implement merge/update logic for duplicates",
                    "Track duplicate detection metrics"
                ],
                "potential_benefit": "Cleaner, deduplicated data"
            },
            ImprovementSuggestion.RANGE_CHECK: {
                "description": "Add range validation to ensure data falls within expected limits",
                "implementation_notes": [
                    "Define acceptable min/max values",
                    "Implement range check transformation",
                    "Route out-of-range values to error handling"
                ],
                "potential_benefit": "Prevents out-of-range values from causing issues"
            },
            ImprovementSuggestion.FORMAT_CHECK: {
                "description": "Validate data format against expected patterns",
                "implementation_notes": [
                    "Define expected format patterns",
                    "Implement format validation transformation",
                    "Handle format violations appropriately"
                ],
                "potential_benefit": "Ensures data format compliance"
            }
        }
    
    def generate_suggestions(self, quality_issues: List[QualityIssue]) -> List[ImprovementSuggestionResult]:
        """
        Generate improvement suggestions based on quality issues.
        
        Args:
            quality_issues: List of identified quality issues
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        for issue in quality_issues:
            template = self.improvement_templates.get(issue.suggested_improvement, {})
            
            suggestion = ImprovementSuggestionResult(
                field_name=issue.field_name,
                suggestion_type=issue.suggested_improvement,
                description=template.get("description", f"Address the quality issue in field {issue.field_name}"),
                implementation_notes=template.get("implementation_notes", []),
                potential_benefit=template.get("potential_benefit", "Improve data quality"),
                confidence=issue.confidence
            )
            
            suggestions.append(suggestion)
        
        return suggestions


class DataQualityImprovementSystem:
    """
    Main system for suggesting data quality improvements based on pattern recognition
    """
    
    def __init__(self):
        self.data_profiler = DataProfiler()
        self.pattern_recognizer = PatternRecognizer()
        self.improvement_suggester = ImprovementSuggester()
        
        # Store historical quality metrics
        self.quality_history = defaultdict(list)
    
    def analyze_data_quality(self, data: List[Dict[str, Any]], 
                           sample_size: int = None) -> Tuple[List[QualityIssue], List[ImprovementSuggestionResult]]:
        """
        Analyze data quality and generate improvement suggestions.
        
        Args:
            data: List of data records to analyze
            sample_size: Number of records to sample (None for all)
            
        Returns:
            Tuple of (quality issues, improvement suggestions)
        """
        # Profile the data
        profile = self.data_profiler.profile_data(data, sample_size)
        
        if "error" in profile:
            return [], []
        
        # Identify quality issues
        quality_issues = self.pattern_recognizer.identify_quality_issues(profile)
        
        # Generate improvement suggestions
        suggestions = self.improvement_suggester.generate_suggestions(quality_issues)
        
        return quality_issues, suggestions
    
    def analyze_package_data_flow(self, data_flow_results: List[Dict[str, Any]]) -> Tuple[List[QualityIssue], List[ImprovementSuggestionResult]]:
        """
        Analyze data from a package data flow to identify quality issues.
        
        Args:
            data_flow_results: Results from a data flow execution with actual data
            
        Returns:
            Tuple of (quality issues, improvement suggestions)
        """
        # For this implementation, we'll convert the results to the format expected by analyze_data_quality
        # In a real implementation, this would extract actual data records from the flow
        
        if not data_flow_results:
            return [], []
        
        # Convert data flow results to list of records
        simulated_data = []
        for result in data_flow_results[:100]:  # Limit to first 100 for performance
            record = {}
            for key, value in result.items():
                if isinstance(value, (str, int, float, bool)) or value is None:
                    record[key] = value
            if record:  # Only add non-empty records
                simulated_data.append(record)
        
        if not simulated_data:
            return [], []
        
        return self.analyze_data_quality(simulated_data)
    
    def generate_quality_report(self, data: List[Dict[str, Any]], 
                              sample_size: int = None) -> str:
        """
        Generate a comprehensive data quality report.
        
        Args:
            data: List of data records to analyze
            sample_size: Number of records to sample (None for all)
            
        Returns:
            Quality report as string
        """
        quality_issues, suggestions = self.analyze_data_quality(data, sample_size)
        
        report = []
        report.append("Data Quality Improvement Report")
        report.append("=" * 35)
        report.append(f"Total records analyzed: {len(data) if data else 0}")
        report.append(f"Quality issues identified: {len(quality_issues)}")
        report.append(f"Improvement suggestions: {len(suggestions)}")
        report.append("")
        
        if quality_issues:
            report.append("QUALITY ISSUES IDENTIFIED:")
            report.append("-" * 25)
            
            # Group issues by type
            by_type = defaultdict(list)
            for issue in quality_issues:
                by_type[issue.issue_type.value].append(issue)
            
            for issue_type, issues in by_type.items():
                report.append(f"{issue_type.upper()}:")
                for issue in issues:
                    report.append(f"  • Field '{issue.field_name}': {issue.occurrence_count} occurrences "
                                f"({issue.occurrence_percentage:.2f}%) - {issue.severity} severity")
                report.append("")
        
        if suggestions:
            report.append("IMPROVEMENT SUGGESTIONS:")
            report.append("-" * 25)
            
            # Group suggestions by type
            by_type = defaultdict(list)
            for suggestion in suggestions:
                by_type[suggestion.suggestion_type.value].append(suggestion)
            
            for suggestion_type, suggestion_list in by_type.items():
                report.append(f"{suggestion_type.upper()}:")
                for i, suggestion in enumerate(suggestion_list, 1):
                    report.append(f"  {i}. For field '{suggestion.field_name}': {suggestion.description}")
                    report.append(f"     Benefit: {suggestion.potential_benefit}")
                    if suggestion.implementation_notes:
                        report.append(f"     Implementation: {suggestion.implementation_notes[0]}")
                report.append("")
        
        if not quality_issues and not suggestions:
            report.append("No significant quality issues were identified in the data.")
        
        # Add statistics
        report.append("DATA STATISTICS:")
        report.append("-" * 15)
        
        if data:
            # Calculate basic statistics
            fields = set()
            for record in data:
                fields.update(record.keys())
            
            report.append(f"Fields analyzed: {len(fields)}")
            report.append(f"Total records: {len(data)}")
        
        avg_confidence = statistics.mean([s.confidence for s in suggestions]) if suggestions else 0
        report.append(f"Average confidence in suggestions: {avg_confidence:.2f}")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Data Quality Improvement System Based on Pattern Recognition")
    print("=" * 58)
    
    # Initialize the system
    dq_system = DataQualityImprovementSystem()
    
    # Sample data with various quality issues
    sample_data = [
        {"customer_id": 1, "name": "John Doe", "email": "john@example.com", "age": 30, "zip_code": "12345"},
        {"customer_id": 2, "name": "jane smith", "email": "jane@example.com", "age": 25, "zip_code": "67890"},
        {"customer_id": 3, "name": "Bob Johnson", "email": "invalid-email", "age": 35, "zip_code": "54321"},
        {"customer_id": 4, "name": "Alice Brown", "email": "alice@example.com", "age": 28, "zip_code": "98765"},
        {"customer_id": 5, "name": "Charlie  Wilson", "email": "charlie@example.com", "age": 45, "zip_code": "12345"},  # Duplicate zip
        {"customer_id": 6, "name": "Diana Prince", "email": "diana@example.com", "age": 150, "zip_code": "11111"},  # Invalid age
        {"customer_id": 7, "name": "", "email": "empty_name@example.com", "age": 30, "zip_code": "22222"},  # Empty name
        {"customer_id": 8, "name": "  Eve  Wilson  ", "email": "eve@example.com", "age": 29, "zip_code": "33333"},  # Extra spaces
        {"customer_id": 1, "name": "John Doe", "email": "john_duplicate@example.com", "age": 30, "zip_code": "44444"},  # Duplicate ID
        {"customer_id": 9, "name": "Grace Lee", "email": "grace@example.com", "age": 32, "zip_code": "12345"},  # Duplicate zip
    ]
    
    print(f"Analyzing sample data with {len(sample_data)} records...")
    
    # Analyze the data
    quality_issues, suggestions = dq_system.analyze_data_quality(sample_data)
    
    print(f"Identified {len(quality_issues)} quality issues:")
    for i, issue in enumerate(quality_issues, 1):
        print(f"  {i}. {issue.issue_type.value} in '{issue.field_name}' - {issue.occurrence_count} occurrences "
              f"({issue.occurrence_percentage:.2f}%) - {issue.severity} severity")
    
    print(f"\nGenerated {len(suggestions)} improvement suggestions:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"  {i}. {suggestion.suggestion_type.value} for '{suggestion.field_name}': {suggestion.description}")
        print(f"     Implementation: {suggestion.implementation_notes[0] if suggestion.implementation_notes else 'TBD'}")
    
    # Generate a comprehensive report
    print(f"\nGenerating comprehensive quality report...")
    report = dq_system.generate_quality_report(sample_data)
    print(report)
    
    # Example of analyzing a simulated package data flow result
    print(f"\nSimulating analysis of package data flow results...")
    flow_results = [
        {"source_field": "customer_name", "value": "Mixed Case Name", "row_id": 1},
        {"source_field": "customer_email", "value": "invalid-format", "row_id": 1},
        {"source_field": "customer_name", "value": "Another Name", "row_id": 2},
        {"source_field": "customer_email", "value": "valid@example.com", "row_id": 2},
    ]
    
    flow_issues, flow_suggestions = dq_system.analyze_package_data_flow(flow_results)
    print(f"Identified {len(flow_issues)} issues in data flow results")
    print(f"Generated {len(flow_suggestions)} suggestions for flow improvements")
    
    print(f"\nData Quality Improvement system successfully implemented!")
    print("The system can analyze data patterns and suggest improvements to enhance data quality.")