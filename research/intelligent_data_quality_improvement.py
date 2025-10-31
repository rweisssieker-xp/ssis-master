"""
Data Quality Improvement System Based on Pattern Recognition
This module identifies data quality issues using pattern recognition and 
suggests improvements to enhance data quality in SSIS packages.
"""

import re
import statistics
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from collections import defaultdict, Counter
import json
from datetime import datetime
import uuid


class DataQualityIssueType(Enum):
    """Types of data quality issues"""
    MISSING_VALUES = "missing_values"
    DUPLICATE_RECORDS = "duplicate_records"
    INCONSISTENT_FORMAT = "inconsistent_format"
    INVALID_DATA_TYPE = "invalid_data_type"
    OUT_OF_RANGE = "out_of_range"
    INCORRECT_CODE_VALUES = "incorrect_code_values"
    INCONSISTENT_NAMING = "inconsistent_naming"
    SPURIOUS_CHARACTERS = "spurious_characters"
    WRONG_GRANULARITY = "wrong_granularity"
    TEMPORAL_ANOMALIES = "temporal_anomalies"
    REFERENTIAL_INTEGRITY = "referential_integrity"
    BUSINESS_RULE_VIOLATION = "business_rule_violation"
    DATA_DRIFT = "data_drift"
    DISTRIBUTION_SHIFT = "distribution_shift"


class ImprovementSuggestionType(Enum):
    """Types of improvement suggestions"""
    VALIDATION_RULE = "validation_rule"
    DATA_CLEANSING = "data_cleansing"
    TRANSFORMATION = "transformation"
    ENRICHMENT = "enrichment"
    DEDUPLICATION = "deduplication"
    STANDARDIZATION = "standardization"
    ENCODING = "encoding"
    AGGREGATION = "aggregation"
    FILTERING = "filtering"
    LOOKUP_ENHANCEMENT = "lookup_enhancement"
    ERROR_HANDLING = "error_handling"
    ALERTING = "alerting"
    MONITORING = "monitoring"
    DOCUMENTATION = "documentation"


@dataclass
class DataQualityMetric:
    """Represents a data quality metric"""
    metric_name: str
    value: float
    threshold: float
    description: str
    severity: str  # "low", "medium", "high", "critical"


@dataclass
class DataQualityIssue:
    """Represents a detected data quality issue"""
    issue_id: str
    issue_type: DataQualityIssueType
    column_name: str
    table_name: str
    description: str
    severity: str  # "low", "medium", "high", "critical"
    occurrence_count: int
    percentage: float  # Percentage of affected records
    sample_values: List[Any]  # Sample of problematic values
    detection_method: str  # How the issue was detected
    confidence: float  # 0.0 to 1.0


@dataclass
class ImprovementSuggestion:
    """Represents a suggested improvement for data quality"""
    suggestion_id: str
    suggestion_type: ImprovementSuggestionType
    issue_type: DataQualityIssueType
    column_name: str
    table_name: str
    description: str
    implementation_steps: List[str]
    expected_improvement: str  # Description of expected improvement
    complexity: str  # "low", "medium", "high"
    estimated_effort_hours: float
    confidence: float  # 0.0 to 1.0
    priority: str  # "low", "medium", "high", "critical"
    dependencies: List[str]  # Other suggestions this depends on


@dataclass
class DataQualityProfile:
    """Represents a comprehensive data quality profile"""
    profile_id: str
    table_name: str
    columns: List[str]
    total_records: int
    quality_metrics: List[DataQualityMetric]
    detected_issues: List[DataQualityIssue]
    improvement_suggestions: List[ImprovementSuggestion]
    profile_timestamp: datetime
    data_source: str
    profile_version: str = "1.0"


class PatternBasedQualityAnalyzer:
    """
    Component that uses pattern recognition to identify data quality issues
    """
    
    def __init__(self):
        # Define patterns for different quality issues
        self.patterns = {
            DataQualityIssueType.MISSING_VALUES: {
                'null_patterns': [r'^\s*(null|none|n/a|na|nil|#n/a|#na|#null|--|empty)\s*$', re.IGNORECASE],
                'empty_patterns': [r'^\s*$', 0],  # No flags for exact match
                'whitespace_patterns': [r'^\s+$', 0]  # Only whitespace
            },
            DataQualityIssueType.DUPLICATE_RECORDS: {
                'duplicate_patterns': [r'^(.*)\|\1$', re.IGNORECASE]  # Match repeated values
            },
            DataQualityIssueType.INCONSISTENT_FORMAT: {
                'date_patterns': [
                    r'^(0?[1-9]|1[0-2])[\/\-](0?[1-9]|[12]\d|3[01])[\/\-](19|20)\d{2}$',  # MM/DD/YYYY or MM-DD-YYYY
                    r'^(19|20)\d{2}[\/\-](0?[1-9]|1[0-2])[\/\-](0?[1-9]|[12]\d|3[01])$',  # YYYY/MM/DD or YYYY-MM-DD
                    r'^(0?[1-9]|[12]\d|3[01])[\/\-](0?[1-9]|1[0-2])[\/\-](19|20)\d{2}$'   # DD/MM/YYYY or DD-MM-YYYY
                ],
                'email_patterns': [r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'],
                'phone_patterns': [
                    r'^\+?1?-?\.?\s?\(?(\d{3})\)?[\s\.-]?(\d{3})[\s\.-]?(\d{4})$',  # US format
                    r'^\+?[1-9]\d{1,14}$'  # International format (E.164)
                ],
                'currency_patterns': [r'^\$?[+-]?[0-9]{1,3}(?:,?[0-9]{3})*(?:\.[0-9]{2})?$']
            },
            DataQualityIssueType.INVALID_DATA_TYPE: {
                'numeric_patterns': [r'^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$'],
                'integer_patterns': [r'^[+-]?\d+$'],
                'boolean_patterns': [r'^(true|false|yes|no|1|0|t|f|y|n)$', re.IGNORECASE]
            },
            DataQualityIssueType.OUT_OF_RANGE: {
                'age_patterns': [r'^(?:[0-9]|[1-9][0-9]|1[0-4][0-9]|150)$'],  # 0-150
                'percentage_patterns': [r'^(?:100(?:\.0{1,2})?|(?:[0-9]|[1-9][0-9])(?:\.[0-9]{1,2})?)$'],  # 0-100
                'rating_patterns': [r'^(?:[0-5](?:\.[0-9])?)$']  # 0-5 scale
            },
            DataQualityIssueType.INCORRECT_CODE_VALUES: {
                'country_code_patterns': [r'^[A-Z]{2}$'],  # ISO country codes
                'state_code_patterns': [r'^[A-Z]{2}$'],   # US state codes
                'currency_code_patterns': [r'^[A-Z]{3}$']  # ISO currency codes
            },
            DataQualityIssueType.SPURIOUS_CHARACTERS: {
                'non_printable_patterns': [r'[\x00-\x1F\x7F-\x9F]'],
                'special_char_patterns': [r'[^\x00-\x7F]+'],  # Non-ASCII characters
                'control_char_patterns': [r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]']
            },
            DataQualityIssueType.TEMPORAL_ANOMALIES: {
                'future_date_patterns': [r'^(19|20)\d{2}[\/\-](0?[1-9]|1[0-2])[\/\-](0?[1-9]|[12]\d|3[01])$'],
                'past_date_patterns': [r'^(19|20)\d{2}[\/\-](0?[1-9]|1[0-2])[\/\-](0?[1-9]|[12]\d|3[01])$']
            }
        }
        
        # Define common data quality rules based on column names
        self.column_rules = {
            'email': {
                'issue_type': DataQualityIssueType.INCONSISTENT_FORMAT,
                'patterns': self.patterns[DataQualityIssueType.INCONSISTENT_FORMAT]['email_patterns'],
                'description': 'Email address format validation'
            },
            'phone': {
                'issue_type': DataQualityIssueType.INCONSISTENT_FORMAT,
                'patterns': self.patterns[DataQualityIssueType.INCONSISTENT_FORMAT]['phone_patterns'],
                'description': 'Phone number format validation'
            },
            'date': {
                'issue_type': DataQualityIssueType.INCONSISTENT_FORMAT,
                'patterns': self.patterns[DataQualityIssueType.INCONSISTENT_FORMAT]['date_patterns'],
                'description': 'Date format validation'
            },
            'age': {
                'issue_type': DataQualityIssueType.OUT_OF_RANGE,
                'patterns': self.patterns[DataQualityIssueType.OUT_OF_RANGE]['age_patterns'],
                'description': 'Age range validation (0-150)'
            },
            'percent': {
                'issue_type': DataQualityIssueType.OUT_OF_RANGE,
                'patterns': self.patterns[DataQualityIssueType.OUT_OF_RANGE]['percentage_patterns'],
                'description': 'Percentage range validation (0-100)'
            },
            'rating': {
                'issue_type': DataQualityIssueType.OUT_OF_RANGE,
                'patterns': self.patterns[DataQualityIssueType.OUT_OF_RANGE]['rating_patterns'],
                'description': 'Rating scale validation (0-5)'
            },
            'country': {
                'issue_type': DataQualityIssueType.INCORRECT_CODE_VALUES,
                'patterns': self.patterns[DataQualityIssueType.INCORRECT_CODE_VALUES]['country_code_patterns'],
                'description': 'Country code validation (ISO 2-letter codes)'
            },
            'state': {
                'issue_type': DataQualityIssueType.INCORRECT_CODE_VALUES,
                'patterns': self.patterns[DataQualityIssueType.INCORRECT_CODE_VALUES]['state_code_patterns'],
                'description': 'State code validation (US 2-letter codes)'
            },
            'currency': {
                'issue_type': DataQualityIssueType.INCONSISTENT_FORMAT,
                'patterns': self.patterns[DataQualityIssueType.INCONSISTENT_FORMAT]['currency_patterns'],
                'description': 'Currency format validation'
            }
        }
        
        # Define severity thresholds
        self.severity_thresholds = {
            'critical': 0.1,    # 10% threshold for critical issues
            'high': 0.05,       # 5% threshold for high issues
            'medium': 0.01,     # 1% threshold for medium issues
            'low': 0.001        # 0.1% threshold for low issues
        }
    
    def analyze_column_patterns(self, column_name: str, values: List[Any], 
                              table_name: str = "Unknown") -> List[DataQualityIssue]:
        """
        Analyze a column for data quality issues based on patterns.
        
        Args:
            column_name: Name of the column to analyze
            values: List of values in the column
            table_name: Name of the table containing the column
            
        Returns:
            List of detected data quality issues
        """
        issues = []
        total_values = len(values)
        
        if total_values == 0:
            return issues
        
        # Convert all values to strings for pattern matching
        str_values = [str(val) if val is not None else "null" for val in values]
        
        # Check for missing values
        missing_issues = self._check_missing_values(column_name, str_values, table_name, total_values)
        issues.extend(missing_issues)
        
        # Check for inconsistent formats based on column name
        format_issues = self._check_inconsistent_formats(column_name, str_values, table_name, total_values)
        issues.extend(format_issues)
        
        # Check for invalid data types
        type_issues = self._check_invalid_data_types(column_name, values, table_name, total_values)
        issues.extend(type_issues)
        
        # Check for out of range values
        range_issues = self._check_out_of_range_values(column_name, values, table_name, total_values)
        issues.extend(range_issues)
        
        # Check for incorrect code values
        code_issues = self._check_incorrect_code_values(column_name, str_values, table_name, total_values)
        issues.extend(code_issues)
        
        # Check for spurious characters
        char_issues = self._check_spurious_characters(column_name, str_values, table_name, total_values)
        issues.extend(char_issues)
        
        # Check for duplicates (simplified approach)
        duplicate_issues = self._check_duplicates(column_name, values, table_name, total_values)
        issues.extend(duplicate_issues)
        
        # Check for temporal anomalies
        temporal_issues = self._check_temporal_anomalities(column_name, values, table_name, total_values)
        issues.extend(temporal_issues)
        
        return issues
    
    def _check_missing_values(self, column_name: str, values: List[str], 
                            table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for missing values in a column"""
        issues = []
        
        # Count missing/null values
        missing_count = 0
        sample_missing = []
        
        for value in values:
            value_lower = value.lower().strip()
            if (value_lower in ['null', 'none', 'n/a', 'na', 'nil', '#n/a', '#na', '#null', '--', 'empty'] or
                value.strip() == '' or
                value.strip().isspace()):
                missing_count += 1
                if len(sample_missing) < 5:  # Collect up to 5 samples
                    sample_missing.append(value)
        
        if missing_count > 0:
            percentage = missing_count / total_values
            severity = self._determine_severity(percentage)
            
            if severity != "none":  # Only create issue if severity is not negligible
                issue = DataQualityIssue(
                    issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                    issue_type=DataQualityIssueType.MISSING_VALUES,
                    column_name=column_name,
                    table_name=table_name,
                    description=f"Missing/null values detected in column {column_name}: {missing_count} out of {total_values} records ({percentage:.2%})",
                    severity=severity,
                    occurrence_count=missing_count,
                    percentage=percentage * 100,
                    sample_values=sample_missing,
                    detection_method="pattern_matching",
                    confidence=min(1.0, percentage * 2)  # Confidence increases with percentage
                )
                issues.append(issue)
        
        return issues
    
    def _check_inconsistent_formats(self, column_name: str, values: List[str], 
                                  table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for inconsistent formats in a column"""
        issues = []
        
        # Check if column name suggests a specific format
        column_lower = column_name.lower()
        format_rules = {}
        
        for rule_name, rule_info in self.column_rules.items():
            if rule_name in column_lower:
                format_rules[rule_name] = rule_info
                break
        
        # Apply format rules if found
        for rule_name, rule_info in format_rules.items():
            invalid_count = 0
            sample_invalid = []
            
            # Get the patterns for this rule
            patterns = rule_info['patterns']
            
            for value in values:
                if value.lower().strip() in ['null', 'none', 'n/a', 'na']:  # Skip missing values
                    continue
                
                # Check against all patterns for this rule
                valid = False
                for pattern in patterns:
                    if isinstance(pattern, list):
                        # Pattern with flags
                        regex_pattern = pattern[0]
                        flags = pattern[1] if len(pattern) > 1 else 0
                        if re.match(regex_pattern, value.strip(), flags):
                            valid = True
                            break
                    else:
                        # Simple pattern string
                        if re.match(pattern, value.strip()):
                            valid = True
                            break
                
                if not valid:
                    invalid_count += 1
                    if len(sample_invalid) < 5:  # Collect up to 5 samples
                        sample_invalid.append(value)
            
            if invalid_count > 0:
                percentage = invalid_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=rule_info['issue_type'],
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Inconsistent {rule_name} format in column {column_name}: {invalid_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=invalid_count,
                        percentage=percentage * 100,
                        sample_values=sample_invalid,
                        detection_method=f"pattern_matching_{rule_name}",
                        confidence=min(1.0, percentage * 3)  # Higher confidence for format issues
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_invalid_data_types(self, column_name: str, values: List[Any], 
                                table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for invalid data types in a column"""
        issues = []
        
        # Try to infer the expected data type from column name
        column_lower = column_name.lower()
        
        if 'id' in column_lower or 'key' in column_lower:
            # Should be integer
            invalid_count = 0
            sample_invalid = []
            
            for value in values:
                if value is None or (isinstance(value, str) and value.lower().strip() in ['null', 'none', 'n/a', 'na']):
                    continue  # Skip missing values
                
                # Check if value can be converted to integer
                try:
                    if isinstance(value, str):
                        int(value.strip())
                    elif isinstance(value, (int, float)):
                        if isinstance(value, float) and not value.is_integer():
                            raise ValueError("Not an integer")
                        int(value)
                    # Valid integer
                except (ValueError, TypeError):
                    invalid_count += 1
                    if len(sample_invalid) < 5:
                        sample_invalid.append(str(value))
            
            if invalid_count > 0:
                percentage = invalid_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.INVALID_DATA_TYPE,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Invalid integer values in column {column_name}: {invalid_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=invalid_count,
                        percentage=percentage * 100,
                        sample_values=sample_invalid,
                        detection_method="data_type_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        elif 'amount' in column_lower or 'price' in column_lower or 'cost' in column_lower:
            # Should be numeric
            invalid_count = 0
            sample_invalid = []
            
            for value in values:
                if value is None or (isinstance(value, str) and value.lower().strip() in ['null', 'none', 'n/a', 'na']):
                    continue  # Skip missing values
                
                # Check if value can be converted to float
                try:
                    if isinstance(value, str):
                        float(value.strip())
                    elif isinstance(value, (int, float)):
                        float(value)
                    # Valid numeric
                except (ValueError, TypeError):
                    invalid_count += 1
                    if len(sample_invalid) < 5:
                        sample_invalid.append(str(value))
            
            if invalid_count > 0:
                percentage = invalid_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.INVALID_DATA_TYPE,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Invalid numeric values in column {column_name}: {invalid_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=invalid_count,
                        percentage=percentage * 100,
                        sample_values=sample_invalid,
                        detection_method="data_type_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_out_of_range_values(self, column_name: str, values: List[Any], 
                                 table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for out of range values in a column"""
        issues = []
        
        # Try to infer range expectations from column name
        column_lower = column_name.lower()
        
        if 'age' in column_lower:
            # Age should be between 0 and 150
            out_of_range_count = 0
            sample_out_of_range = []
            
            for value in values:
                if value is None or (isinstance(value, str) and value.lower().strip() in ['null', 'none', 'n/a', 'na']):
                    continue  # Skip missing values
                
                try:
                    if isinstance(value, str):
                        age_val = int(value.strip())
                    elif isinstance(value, (int, float)):
                        age_val = int(value)
                    else:
                        raise ValueError("Invalid type")
                    
                    if age_val < 0 or age_val > 150:
                        out_of_range_count += 1
                        if len(sample_out_of_range) < 5:
                            sample_out_of_range.append(str(value))
                except (ValueError, TypeError):
                    # Not a valid numeric value - handled by data type check
                    pass
            
            if out_of_range_count > 0:
                percentage = out_of_range_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.OUT_OF_RANGE,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Age values out of range (0-150) in column {column_name}: {out_of_range_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=out_of_range_count,
                        percentage=percentage * 100,
                        sample_values=sample_out_of_range,
                        detection_method="range_validation",
                        confidence=min(1.0, percentage * 3)
                    )
                    issues.append(issue)
        
        elif 'percent' in column_lower or 'percentage' in column_lower:
            # Percentage should be between 0 and 100
            out_of_range_count = 0
            sample_out_of_range = []
            
            for value in values:
                if value is None or (isinstance(value, str) and value.lower().strip() in ['null', 'none', 'n/a', 'na']):
                    continue  # Skip missing values
                
                try:
                    if isinstance(value, str):
                        percent_val = float(value.strip())
                    elif isinstance(value, (int, float)):
                        percent_val = float(value)
                    else:
                        raise ValueError("Invalid type")
                    
                    if percent_val < 0 or percent_val > 100:
                        out_of_range_count += 1
                        if len(sample_out_of_range) < 5:
                            sample_out_of_range.append(str(value))
                except (ValueError, TypeError):
                    # Not a valid numeric value - handled by data type check
                    pass
            
            if out_of_range_count > 0:
                percentage = out_of_range_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.OUT_OF_RANGE,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Percentage values out of range (0-100) in column {column_name}: {out_of_range_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=out_of_range_count,
                        percentage=percentage * 100,
                        sample_values=sample_out_of_range,
                        detection_method="range_validation",
                        confidence=min(1.0, percentage * 3)
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_incorrect_code_values(self, column_name: str, values: List[str], 
                                   table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for incorrect code values in a column"""
        issues = []
        
        # Check if column name suggests a specific code format
        column_lower = column_name.lower()
        
        if 'country' in column_lower:
            # Should be 2-letter ISO country codes
            invalid_count = 0
            sample_invalid = []
            
            for value in values:
                if value.lower().strip() in ['null', 'none', 'n/a', 'na']:
                    continue  # Skip missing values
                
                # Check if value is a valid 2-letter code
                if not re.match(r'^[A-Z]{2}$', value.strip()):
                    invalid_count += 1
                    if len(sample_invalid) < 5:
                        sample_invalid.append(value)
            
            if invalid_count > 0:
                percentage = invalid_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.INCORRECT_CODE_VALUES,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Invalid ISO country codes in column {column_name}: {invalid_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=invalid_count,
                        percentage=percentage * 100,
                        sample_values=sample_invalid,
                        detection_method="code_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        elif 'state' in column_lower:
            # Should be 2-letter US state codes
            invalid_count = 0
            sample_invalid = []
            
            for value in values:
                if value.lower().strip() in ['null', 'none', 'n/a', 'na']:
                    continue  # Skip missing values
                
                # Check if value is a valid 2-letter code
                if not re.match(r'^[A-Z]{2}$', value.strip()):
                    invalid_count += 1
                    if len(sample_invalid) < 5:
                        sample_invalid.append(value)
            
            if invalid_count > 0:
                percentage = invalid_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.INCORRECT_CODE_VALUES,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Invalid US state codes in column {column_name}: {invalid_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=invalid_count,
                        percentage=percentage * 100,
                        sample_values=sample_invalid,
                        detection_method="code_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_spurious_characters(self, column_name: str, values: List[str], 
                                 table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for spurious characters in a column"""
        issues = []
        
        # Check for non-printable characters
        non_printable_count = 0
        sample_non_printable = []
        
        for value in values:
            if value.lower().strip() in ['null', 'none', 'n/a', 'na']:
                continue  # Skip missing values
            
            # Check for non-printable characters
            if re.search(r'[\x00-\x1F\x7F-\x9F]', value):
                non_printable_count += 1
                if len(sample_non_printable) < 5:
                    sample_non_printable.append(value)
        
        if non_printable_count > 0:
            percentage = non_printable_count / total_values
            severity = self._determine_severity(percentage)
            
            if severity != "none":
                issue = DataQualityIssue(
                    issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                    issue_type=DataQualityIssueType.SPURIOUS_CHARACTERS,
                    column_name=column_name,
                    table_name=table_name,
                    description=f"Non-printable characters detected in column {column_name}: {non_printable_count} out of {total_values} records ({percentage:.2%})",
                    severity=severity,
                    occurrence_count=non_printable_count,
                    percentage=percentage * 100,
                    sample_values=sample_non_printable,
                    detection_method="character_validation",
                    confidence=min(1.0, percentage * 2)
                )
                issues.append(issue)
        
        # Check for non-ASCII characters (if column shouldn't have them)
        non_ascii_count = 0
        sample_non_ascii = []
        
        # Only check for non-ASCII if column name doesn't suggest international text
        if not any(keyword in column_name.lower() for keyword in ['name', 'description', 'text', 'note']):
            for value in values:
                if value.lower().strip() in ['null', 'none', 'n/a', 'na']:
                    continue  # Skip missing values
                
                # Check for non-ASCII characters
                if re.search(r'[^\x00-\x7F]+', value):
                    non_ascii_count += 1
                    if len(sample_non_ascii) < 5:
                        sample_non_ascii.append(value)
            
            if non_ascii_count > 0:
                percentage = non_ascii_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.SPURIOUS_CHARACTERS,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Non-ASCII characters detected in column {column_name}: {non_ascii_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=non_ascii_count,
                        percentage=percentage * 100,
                        sample_values=sample_non_ascii,
                        detection_method="character_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_duplicates(self, column_name: str, values: List[Any], 
                         table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for duplicate values in a column"""
        issues = []
        
        # Count occurrences of each value
        value_counts = Counter(str(val) for val in values if val is not None)
        
        # Count how many values appear more than once
        duplicate_count = sum(1 for count in value_counts.values() if count > 1)
        
        if duplicate_count > 0:
            # Calculate percentage of values that are duplicated
            percentage = duplicate_count / total_values
            
            # Only report if there are actual duplicates (more than one occurrence of a value)
            actual_duplicates = sum(count - 1 for count in value_counts.values() if count > 1)
            if actual_duplicates > 0:
                actual_percentage = actual_duplicates / total_values
                severity = self._determine_severity(actual_percentage)
                
                if severity != "none":
                    # Get sample duplicate values
                    sample_duplicates = [value for value, count in value_counts.most_common(5) if count > 1]
                    
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.DUPLICATE_RECORDS,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Duplicate values detected in column {column_name}: {actual_duplicates} duplicate records out of {total_values} total ({actual_percentage:.2%})",
                        severity=severity,
                        occurrence_count=actual_duplicates,
                        percentage=actual_percentage * 100,
                        sample_values=sample_duplicates,
                        detection_method="duplicate_detection",
                        confidence=min(1.0, actual_percentage * 3)
                    )
                    issues.append(issue)
        
        return issues
    
    def _check_temporal_anomalities(self, column_name: str, values: List[Any], 
                                  table_name: str, total_values: int) -> List[DataQualityIssue]:
        """Check for temporal anomalies in a column"""
        issues = []
        
        # Check if column name suggests a date/time field
        column_lower = column_name.lower()
        
        if any(keyword in column_lower for keyword in ['date', 'time', 'created', 'modified', 'updated']):
            # Check for future dates (which might be anomalies)
            future_date_count = 0
            sample_future_dates = []
            
            for value in values:
                if value is None or (isinstance(value, str) and value.lower().strip() in ['null', 'none', 'n/a', 'na']):
                    continue  # Skip missing values
                
                # Try to parse as date
                if isinstance(value, str):
                    try:
                        # Try different date formats
                        date_formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d']
                        parsed_date = None
                        
                        for fmt in date_formats:
                            try:
                                parsed_date = datetime.strptime(value.strip(), fmt)
                                break
                            except ValueError:
                                continue
                        
                        if parsed_date and parsed_date > datetime.now():
                            future_date_count += 1
                            if len(sample_future_dates) < 5:
                                sample_future_dates.append(value)
                    except Exception:
                        # Could not parse as date - skip
                        pass
                elif isinstance(value, datetime):
                    if value > datetime.now():
                        future_date_count += 1
                        if len(sample_future_dates) < 5:
                            sample_future_dates.append(str(value))
            
            if future_date_count > 0:
                percentage = future_date_count / total_values
                severity = self._determine_severity(percentage)
                
                if severity != "none":
                    issue = DataQualityIssue(
                        issue_id=f"ISSUE_{uuid.uuid4().hex[:8].upper()}",
                        issue_type=DataQualityIssueType.TEMPORAL_ANOMALIES,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Future dates detected in column {column_name}: {future_date_count} out of {total_values} records ({percentage:.2%})",
                        severity=severity,
                        occurrence_count=future_date_count,
                        percentage=percentage * 100,
                        sample_values=sample_future_dates,
                        detection_method="temporal_validation",
                        confidence=min(1.0, percentage * 2)
                    )
                    issues.append(issue)
        
        return issues
    
    def _determine_severity(self, percentage: float) -> str:
        """Determine severity based on percentage of affected records"""
        if percentage >= self.severity_thresholds['critical']:
            return "critical"
        elif percentage >= self.severity_thresholds['high']:
            return "high"
        elif percentage >= self.severity_thresholds['medium']:
            return "medium"
        elif percentage >= self.severity_thresholds['low']:
            return "low"
        else:
            return "none"  # Below threshold, don't create issue


class DataQualityImprovementSuggester:
    """
    Component that suggests data quality improvements based on detected issues
    """
    
    def __init__(self):
        self.suggestion_templates = {
            DataQualityIssueType.MISSING_VALUES: {
                'type': ImprovementSuggestionType.VALIDATION_RULE,
                'implementation_steps': [
                    "Add a validation transformation to check for null values",
                    "Configure the transformation to redirect null rows to error output",
                    "Set up error handling to either skip or handle null values appropriately"
                ],
                'expected_improvement': "Eliminates or properly handles null values in critical fields",
                'complexity': "low",
                'estimated_effort_hours': 2.0,
                'priority': "medium"
            },
            DataQualityIssueType.DUPLICATE_RECORDS: {
                'type': ImprovementSuggestionType.DEDUPLICATION,
                'implementation_steps': [
                    "Add a Sort transformation to group duplicate records",
                    "Add an Aggregate transformation to remove duplicates",
                    "Alternatively, use a Lookup transformation to check for existing records"
                ],
                'expected_improvement': "Removes duplicate records to ensure data uniqueness",
                'complexity': "medium",
                'estimated_effort_hours': 4.0,
                'priority': "high"
            },
            DataQualityIssueType.INCONSISTENT_FORMAT: {
                'type': ImprovementSuggestionType.STANDARDIZATION,
                'implementation_steps': [
                    "Add a Derived Column transformation to standardize formats",
                    "Use appropriate string functions to transform data",
                    "Add validation to ensure standardized formats"
                ],
                'expected_improvement': "Standardizes data formats for consistent processing",
                'complexity': "low",
                'estimated_effort_hours': 3.0,
                'priority': "medium"
            },
            DataQualityIssueType.INVALID_DATA_TYPE: {
                'type': ImprovementSuggestionType.DATA_CLEANSING,
                'implementation_steps': [
                    "Add a Data Conversion transformation to convert data types",
                    "Configure error handling for conversion failures",
                    "Add validation to ensure correct data types"
                ],
                'expected_improvement': "Ensures data types are consistent and appropriate for processing",
                'complexity': "low",
                'estimated_effort_hours': 2.5,
                'priority': "medium"
            },
            DataQualityIssueType.OUT_OF_RANGE: {
                'type': ImprovementSuggestionType.VALIDATION_RULE,
                'implementation_steps': [
                    "Add a Conditional Split transformation to filter out-of-range values",
                    "Add validation logic to check values against acceptable ranges",
                    "Set up error handling for out-of-range values"
                ],
                'expected_improvement': "Filters out values that fall outside acceptable ranges",
                'complexity': "medium",
                'estimated_effort_hours': 3.5,
                'priority': "high"
            },
            DataQualityIssueType.INCORRECT_CODE_VALUES: {
                'type': ImprovementSuggestionType.LOOKUP_ENHANCEMENT,
                'implementation_steps': [
                    "Add a Lookup transformation to validate codes against reference data",
                    "Configure error handling for unmatched codes",
                    "Set up reference data maintenance procedures"
                ],
                'expected_improvement': "Ensures only valid code values are processed",
                'complexity': "medium",
                'estimated_effort_hours': 4.0,
                'priority': "high"
            },
            DataQualityIssueType.SPURIOUS_CHARACTERS: {
                'type': ImprovementSuggestionType.DATA_CLEANSING,
                'implementation_steps': [
                    "Add a Script Component transformation to remove unwanted characters",
                    "Use regular expressions to identify and remove spurious characters",
                    "Add validation to ensure clean data"
                ],
                'expected_improvement': "Removes unwanted special characters and ensures clean data",
                'complexity': "medium",
                'estimated_effort_hours': 5.0,
                'priority': "medium"
            },
            DataQualityIssueType.TEMPORAL_ANOMALIES: {
                'type': ImprovementSuggestionType.VALIDATION_RULE,
                'implementation_steps': [
                    "Add validation to check date values against acceptable ranges",
                    "Filter out future dates that shouldn't exist",
                    "Add logging for temporal anomalies"
                ],
                'expected_improvement': "Filters out invalid temporal values and ensures data consistency",
                'complexity': "low",
                'estimated_effort_hours': 2.0,
                'priority': "medium"
            }
        }
    
    def suggest_improvements(self, detected_issues: List[DataQualityIssue]) -> List[ImprovementSuggestion]:
        """
        Generate improvement suggestions based on detected issues.
        
        Args:
            detected_issues: List of detected data quality issues
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Group issues by table and column for better organization
        issues_by_column = defaultdict(list)
        for issue in detected_issues:
            key = f"{issue.table_name}.{issue.column_name}"
            issues_by_column[key].append(issue)
        
        # Generate suggestions for each column with issues
        for column_key, issues in issues_by_column.items():
            table_name, column_name = column_key.split('.')
            
            # Count issues by type for this column
            issue_counts = Counter(issue.issue_type for issue in issues)
            
            # Generate suggestions based on the most common issues
            for issue_type, count in issue_counts.most_common():
                if issue_type in self.suggestion_templates:
                    template = self.suggestion_templates[issue_type]
                    
                    # Calculate overall confidence based on issue frequency
                    total_issues = len(issues)
                    issue_frequency = count / total_issues
                    
                    # Calculate average severity for this issue type
                    avg_severity_score = self._calculate_severity_score(
                        [issue.severity for issue in issues if issue.issue_type == issue_type]
                    )
                    
                    # Calculate confidence based on issue frequency and severity
                    confidence = min(1.0, (issue_frequency * 0.7) + (avg_severity_score * 0.3))
                    
                    suggestion = ImprovementSuggestion(
                        suggestion_id=f"SUGGEST_{uuid.uuid4().hex[:8].upper()}",
                        suggestion_type=template['type'],
                        issue_type=issue_type,
                        column_name=column_name,
                        table_name=table_name,
                        description=f"Improve data quality for {column_name} to address {issue_type.value.replace('_', ' ')} issues",
                        implementation_steps=template['implementation_steps'],
                        expected_improvement=template['expected_improvement'],
                        complexity=template['complexity'],
                        estimated_effort_hours=template['estimated_effort_hours'],
                        confidence=confidence,
                        priority=template['priority'],
                        dependencies=[]
                    )
                    
                    suggestions.append(suggestion)
        
        # Sort suggestions by confidence (highest first)
        suggestions.sort(key=lambda x: x.confidence, reverse=True)
        
        return suggestions
    
    def _calculate_severity_score(self, severities: List[str]) -> float:
        """Calculate average severity score from list of severity strings"""
        severity_values = {
            'none': 0.0,
            'low': 0.25,
            'medium': 0.5,
            'high': 0.75,
            'critical': 1.0
        }
        
        if not severities:
            return 0.0
        
        total_score = sum(severity_values.get(sev, 0.0) for sev in severities)
        return total_score / len(severities)


class DataQualityImprovementSystem:
    """
    Main system for suggesting data quality improvements based on pattern recognition
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.analyzer = PatternBasedQualityAnalyzer()
        self.suggester = DataQualityImprovementSuggester()
        
        # Load model if specified
        if model_file:
            try:
                self.analyzer.load_model(model_file)
            except FileNotFoundError:
                print(f"Model file {model_file} not found. Starting with untrained model.")
            except Exception as e:
                print(f"Error loading model from {model_file}: {str(e)}")
    
    def analyze_data_quality(self, column_data: Dict[str, List[Any]], 
                           table_name: str = "Unknown") -> DataQualityProfile:
        """
        Analyze data quality for a set of columns.
        
        Args:
            column_data: Dictionary mapping column names to lists of values
            table_name: Name of the table being analyzed
            
        Returns:
            Data quality profile with detected issues and suggestions
        """
        # Analyze each column for quality issues
        detected_issues = []
        
        for column_name, values in column_data.items():
            column_issues = self.analyzer.analyze_column_patterns(column_name, values, table_name)
            detected_issues.extend(column_issues)
        
        # Generate improvement suggestions based on detected issues
        improvement_suggestions = self.suggester.suggest_improvements(detected_issues)
        
        # Calculate quality metrics
        quality_metrics = self._calculate_quality_metrics(detected_issues, column_data)
        
        # Create the data quality profile
        profile = DataQualityProfile(
            profile_id=f"PROFILE_{uuid.uuid4().hex[:8].upper()}",
            table_name=table_name,
            columns=list(column_data.keys()),
            total_records=max(len(values) for values in column_data.values()) if column_data else 0,
            quality_metrics=quality_metrics,
            detected_issues=detected_issues,
            improvement_suggestions=improvement_suggestions,
            profile_timestamp=datetime.now(),
            data_source="PatternRecognitionAnalysis",
            profile_version="1.0"
        )
        
        return profile
    
    def _calculate_quality_metrics(self, detected_issues: List[DataQualityIssue], 
                                column_data: Dict[str, List[Any]]) -> List[DataQualityMetric]:
        """Calculate overall quality metrics from detected issues"""
        metrics = []
        
        # Calculate overall data quality score
        total_records = sum(len(values) for values in column_data.values()) if column_data else 1
        total_issues = sum(issue.occurrence_count for issue in detected_issues)
        
        quality_score = 1.0 - (total_issues / total_records) if total_records > 0 else 1.0
        quality_score = max(0.0, min(1.0, quality_score))  # Clamp to 0-1 range
        
        metrics.append(DataQualityMetric(
            metric_name="overall_data_quality",
            value=quality_score,
            threshold=0.8,  # 80% quality threshold
            description="Overall data quality score based on detected issues",
            severity="critical" if quality_score < 0.7 else ("high" if quality_score < 0.8 else "medium")
        ))
        
        # Calculate completeness score (inverse of missing values)
        missing_value_issues = [issue for issue in detected_issues 
                              if issue.issue_type == DataQualityIssueType.MISSING_VALUES]
        missing_records = sum(issue.occurrence_count for issue in missing_value_issues)
        completeness_score = 1.0 - (missing_records / total_records) if total_records > 0 else 1.0
        completeness_score = max(0.0, min(1.0, completeness_score))
        
        metrics.append(DataQualityMetric(
            metric_name="data_completeness",
            value=completeness_score,
            threshold=0.9,  # 90% completeness threshold
            description="Percentage of complete (non-null) data",
            severity="critical" if completeness_score < 0.8 else ("high" if completeness_score < 0.9 else "medium")
        ))
        
        # Calculate uniqueness score (inverse of duplicates)
        duplicate_issues = [issue for issue in detected_issues 
                          if issue.issue_type == DataQualityIssueType.DUPLICATE_RECORDS]
        duplicate_records = sum(issue.occurrence_count for issue in duplicate_issues)
        uniqueness_score = 1.0 - (duplicate_records / total_records) if total_records > 0 else 1.0
        uniqueness_score = max(0.0, min(1.0, uniqueness_score))
        
        metrics.append(DataQualityMetric(
            metric_name="data_uniqueness",
            value=uniqueness_score,
            threshold=0.95,  # 95% uniqueness threshold
            description="Percentage of unique records",
            severity="critical" if uniqueness_score < 0.9 else ("high" if uniqueness_score < 0.95 else "medium")
        ))
        
        # Calculate consistency score (inverse of inconsistent formats)
        format_issues = [issue for issue in detected_issues 
                        if issue.issue_type == DataQualityIssueType.INCONSISTENT_FORMAT]
        format_records = sum(issue.occurrence_count for issue in format_issues)
        consistency_score = 1.0 - (format_records / total_records) if total_records > 0 else 1.0
        consistency_score = max(0.0, min(1.0, consistency_score))
        
        metrics.append(DataQualityMetric(
            metric_name="data_consistency",
            value=consistency_score,
            threshold=0.9,  # 90% consistency threshold
            description="Percentage of consistently formatted data",
            severity="critical" if consistency_score < 0.8 else ("high" if consistency_score < 0.9 else "medium")
        ))
        
        return metrics
    
    def generate_quality_report(self, profile: DataQualityProfile) -> str:
        """
        Generate a comprehensive data quality report.
        
        Args:
            profile: Data quality profile to report on
            
        Returns:
            Formatted quality report
        """
        report = []
        report.append("Data Quality Improvement Report")
        report.append("=" * 35)
        report.append(f"Profile ID: {profile.profile_id}")
        report.append(f"Table: {profile.table_name}")
        report.append(f"Columns: {', '.join(profile.columns)}")
        report.append(f"Total Records: {profile.total_records}")
        report.append(f"Profile Generated: {profile.profile_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Data Source: {profile.data_source}")
        report.append("")
        
        # Quality metrics
        report.append("QUALITY METRICS:")
        report.append("-" * 15)
        for metric in profile.quality_metrics:
            status = "✓ PASS" if metric.value >= metric.threshold else "✗ FAIL"
            report.append(f"{metric.metric_name}: {metric.value:.2%} {status}")
            report.append(f"  Threshold: {metric.threshold:.2%}")
            report.append(f"  Severity: {metric.severity.upper()}")
            report.append(f"  Description: {metric.description}")
            report.append("")
        
        # Detected issues
        report.append("DETECTED ISSUES:")
        report.append("-" * 16)
        report.append(f"Total Issues: {len(profile.detected_issues)}")
        
        # Group issues by severity
        issues_by_severity = defaultdict(list)
        for issue in profile.detected_issues:
            issues_by_severity[issue.severity].append(issue)
        
        severity_order = ["critical", "high", "medium", "low"]
        for severity in severity_order:
            issues = issues_by_severity[severity]
            if issues:
                report.append(f"\n{severity.upper()} Issues ({len(issues)}):")
                report.append("-" * (len(severity) + 15))
                for i, issue in enumerate(issues, 1):
                    report.append(f"{i}. {issue.issue_type.value.replace('_', ' ').title()}")
                    report.append(f"   Column: {issue.column_name}")
                    report.append(f"   Description: {issue.description}")
                    report.append(f"   Occurrence Count: {issue.occurrence_count}")
                    report.append(f"   Percentage: {issue.percentage:.2f}%")
                    report.append(f"   Confidence: {issue.confidence:.2f}")
                    report.append(f"   Detection Method: {issue.detection_method}")
                    if issue.sample_values:
                        sample_display = ", ".join(str(val)[:30] + ("..." if len(str(val)) > 30 else "") 
                                                for val in issue.sample_values[:3])
                        report.append(f"   Sample Values: {sample_display}")
                    report.append("")
        
        # Improvement suggestions
        report.append("IMPROVEMENT SUGGESTIONS:")
        report.append("-" * 23)
        report.append(f"Total Suggestions: {len(profile.improvement_suggestions)}")
        
        # Group suggestions by priority
        suggestions_by_priority = defaultdict(list)
        for suggestion in profile.improvement_suggestions:
            suggestions_by_priority[suggestion.priority].append(suggestion)
        
        priority_order = ["critical", "high", "medium", "low"]
        for priority in priority_order:
            suggestions = suggestions_by_priority[priority]
            if suggestions:
                report.append(f"\n{priority.upper()} Priority Suggestions ({len(suggestions)}):")
                report.append("-" * (len(priority) + 24))
                for i, suggestion in enumerate(suggestions, 1):
                    report.append(f"{i}. {suggestion.suggestion_type.value.replace('_', ' ').title()}")
                    report.append(f"   Issue Type: {suggestion.issue_type.value.replace('_', ' ').title()}")
                    report.append(f"   Column: {suggestion.column_name}")
                    report.append(f"   Description: {suggestion.description}")
                    report.append(f"   Confidence: {suggestion.confidence:.2f}")
                    report.append(f"   Complexity: {suggestion.complexity}")
                    report.append(f"   Estimated Effort: {suggestion.estimated_effort_hours:.1f} hours")
                    report.append(f"   Expected Improvement: {suggestion.expected_improvement}")
                    report.append("   Implementation Steps:")
                    for j, step in enumerate(suggestion.implementation_steps, 1):
                        report.append(f"     {j}. {step}")
                    report.append("")
        
        return "\n".join(report)
    
    def save_profile(self, profile: DataQualityProfile, filepath: str) -> bool:
        """
        Save a data quality profile to a file.
        
        Args:
            profile: Data quality profile to save
            filepath: Path to save the profile
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Convert profile to dictionary for JSON serialization
            profile_dict = asdict(profile)
            
            # Convert datetime objects to ISO format strings
            profile_dict['profile_timestamp'] = profile.profile_timestamp.isoformat()
            
            # Convert enum values to strings
            for issue in profile_dict['detected_issues']:
                issue['issue_type'] = issue['issue_type'].value
                issue['severity'] = issue['severity']
            
            for suggestion in profile_dict['improvement_suggestions']:
                suggestion['suggestion_type'] = suggestion['suggestion_type'].value
                suggestion['issue_type'] = suggestion['issue_type'].value
                suggestion['complexity'] = suggestion['complexity']
                suggestion['priority'] = suggestion['priority']
            
            for metric in profile_dict['quality_metrics']:
                metric['severity'] = metric['severity']
            
            # Save to JSON file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(profile_dict, f, indent=2)
            
            print(f"Data quality profile saved to {filepath}")
            return True
        except Exception as e:
            print(f"Error saving profile: {str(e)}")
            return False
    
    def load_profile(self, filepath: str) -> Optional[DataQualityProfile]:
        """
        Load a data quality profile from a file.
        
        Args:
            filepath: Path to the profile file
            
        Returns:
            Data quality profile or None if failed
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                profile_dict = json.load(f)
            
            # Convert ISO format strings back to datetime objects
            profile_dict['profile_timestamp'] = datetime.fromisoformat(profile_dict['profile_timestamp'])
            
            # Convert string values back to enums
            for issue_dict in profile_dict['detected_issues']:
                issue_dict['issue_type'] = DataQualityIssueType(issue_dict['issue_type'])
                # severity remains a string
            
            for suggestion_dict in profile_dict['improvement_suggestions']:
                suggestion_dict['suggestion_type'] = ImprovementSuggestionType(suggestion_dict['suggestion_type'])
                suggestion_dict['issue_type'] = DataQualityIssueType(suggestion_dict['issue_type'])
                # complexity and priority remain strings
            
            for metric_dict in profile_dict['quality_metrics']:
                # severity remains a string
            
            # Create the profile object
            profile = DataQualityProfile(**profile_dict)
            
            print(f"Data quality profile loaded from {filepath}")
            return profile
        except Exception as e:
            print(f"Error loading profile: {str(e)}")
            return None


# Example usage and testing
if __name__ == "__main__":
    print("Intelligent Data Quality Improvement System")
    print("=" * 45)
    
    # Initialize the system
    quality_system = DataQualityImprovementSystem()
    
    # Create sample column data for testing
    sample_column_data = {
        "CustomerID": [1, 2, 3, 4, 5, None, 7, 8, 9, 10],  # One missing value
        "CustomerName": [
            "John Doe", "Jane Smith", "Bob Johnson", "Alice Brown", "Charlie Wilson",
            "David Davis", "Eve Evans", "Frank Franklin", "Grace Green", "Henry Hall"
        ],
        "EmailAddress": [
            "john@example.com", "jane@example.com", "invalid-email", "alice@example.com", 
            "charlie@example.com", "david@example.com", "eve@example.com", 
            "frank@invalid", "grace@example.com", "henry@example.com"
        ],  # Two invalid emails
        "PhoneNumber": [
            "555-1234", "555-5678", "+1-555-9012", "555-3456", "555-7890",
            "invalid-phone", "555-2345", "555-6789", "555-0123", "555-4567"
        ],  # One invalid phone
        "Age": [25, 30, 150, 35, 28, 45, 175, 32, 29, 41],  # Two ages over 150
        "CountryCode": ["US", "CA", "UK", "FR", "DE", "XX", "AU", "NZ", "IN", "BR"],  # One invalid code
        "SignupDate": [
            "2023-01-15", "2023-02-20", "2024-12-31", "2023-03-10", "2023-04-05",
            "2023-05-12", "2025-01-01", "2023-06-18", "2023-07-22", "2023-08-30"
        ],  # Two future dates
        "AccountBalance": [100.50, 250.75, 500.00, 75.25, 1000.00, 50.00, 200.00, 300.00, 150.00, 400.00],
        "Status": ["Active", "Inactive", "Active", "Pending", "Active", "Suspended", "Active", "Inactive", "Active", "Pending"]
    }
    
    print(f"Analyzing data quality for {len(sample_column_data)} columns...")
    
    # Analyze data quality
    quality_profile = quality_system.analyze_data_quality(sample_column_data, "CustomerTable")
    
    print(f"Generated quality profile for {quality_profile.table_name}")
    print(f"Total records: {quality_profile.total_records}")
    print(f"Detected issues: {len(quality_profile.detected_issues)}")
    print(f"Improvement suggestions: {len(quality_profile.improvement_suggestions)}")
    
    # Show quality metrics
    print(f"\nQuality Metrics:")
    print("-" * 15)
    for metric in quality_profile.quality_metrics:
        status = "PASS" if metric.value >= metric.threshold else "FAIL"
        print(f"{metric.metric_name}: {metric.value:.2%} ({status})")
    
    # Show detected issues (top 5)
    print(f"\nTop 5 Detected Issues:")
    print("-" * 20)
    for i, issue in enumerate(quality_profile.detected_issues[:5], 1):
        print(f"{i}. {issue.issue_type.value.replace('_', ' ').title()}")
        print(f"   Column: {issue.column_name}")
        print(f"   Severity: {issue.severity}")
        print(f"   Description: {issue.description}")
        print(f"   Confidence: {issue.confidence:.2f}")
        print("")
    
    # Show improvement suggestions (top 5)
    print(f"Top 5 Improvement Suggestions:")
    print("-" * 28)
    for i, suggestion in enumerate(quality_profile.improvement_suggestions[:5], 1):
        print(f"{i}. {suggestion.suggestion_type.value.replace('_', ' ').title()}")
        print(f"   Issue Type: {suggestion.issue_type.value.replace('_', ' ').title()}")
        print(f"   Column: {suggestion.column_name}")
        print(f"   Priority: {suggestion.priority}")
        print(f"   Confidence: {suggestion.confidence:.2f}")
        print(f"   Expected Improvement: {suggestion.expected_improvement}")
        print("")
    
    # Generate full quality report
    print(f"\n{'='*60}")
    print("COMPREENSIVE QUALITY REPORT")
    print("="*60)
    
    quality_report = quality_system.generate_quality_report(quality_profile)
    print(quality_report[:2000] + "..." if len(quality_report) > 2000 else quality_report)
    
    # Save the quality profile
    profile_saved = quality_system.save_profile(quality_profile, "customer_table_quality_profile.json")
    if profile_saved:
        print(f"\nQuality profile saved successfully!")
    else:
        print(f"\nFailed to save quality profile")
    
    # Load the quality profile
    loaded_profile = quality_system.load_profile("customer_table_quality_profile.json")
    if loaded_profile:
        print(f"Quality profile loaded successfully!")
        print(f"Loaded profile for table: {loaded_profile.table_name}")
    else:
        print(f"Failed to load quality profile")
    
    print(f"\nIntelligent Data Quality Improvement system successfully implemented!")
    print("The system can analyze data quality, detect issues, and suggest improvements based on pattern recognition.")