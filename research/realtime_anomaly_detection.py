"""
Real-time Anomaly Detection for Data Quality Issues and Outliers
This module implements algorithms to detect data quality issues and outliers 
in real-time during data integration processes.
"""

import statistics
import numpy as np
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict, deque
import json
import datetime
from scipy import stats
import re


class AnomalyType(Enum):
    """Types of anomalies in data"""
    OUTLIER = "outlier"
    MISSING_VALUE = "missing_value"
    INVALID_FORMAT = "invalid_format"
    RANGE_VIOLATION = "range_violation"
    INCONSISTENCY = "inconsistency"
    UNEXPECTED_PATTERN = "unexpected_pattern"
    DUPLICATE_RECORD = "duplicate_record"
    REFERENTIAL_INTEGRITY = "referential_integrity"


class SeverityLevel(Enum):
    """Severity levels for anomalies"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class DataPoint:
    """Represents a single data point with metadata"""
    field_name: str
    value: Any
    record_id: Optional[str] = None
    timestamp: Optional[datetime.datetime] = None
    row_number: Optional[int] = None


@dataclass
class Anomaly:
    """Represents a detected anomaly"""
    anomaly_type: AnomalyType
    field_name: str
    value: Any
    severity: SeverityLevel
    description: str
    confidence: float  # 0.0 to 1.0
    record_id: Optional[str] = None
    row_number: Optional[int] = None
    additional_info: Optional[Dict[str, Any]] = None


@dataclass
class AnomalyDetectionConfig:
    """Configuration for anomaly detection"""
    # Statistical outlier detection
    zscore_threshold: float = 3.0
    iqr_multiplier: float = 1.5
    
    # Missing value thresholds
    missing_value_threshold: float = 0.1  # 10% threshold
    
    # Pattern validation
    enable_format_validation: bool = True
    enable_range_validation: bool = True
    enable_cross_field_validation: bool = True
    
    # Performance parameters
    historical_window_size: int = 1000  # Number of records to keep in history
    min_records_for_stats: int = 10  # Minimum records needed for statistical analysis


class RealTimeAnomalyDetector:
    """
    Real-time anomaly detection system for data quality issues and outliers
    """
    
    def __init__(self, config: Optional[AnomalyDetectionConfig] = None):
        self.config = config or AnomalyDetectionConfig()
        
        # Historical data for statistical analysis
        self.numeric_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=self.config.historical_window_size))
        self.categorical_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=self.config.historical_window_size))
        self.all_values_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=self.config.historical_window_size))
        
        # Statistical tracking
        self.field_stats: Dict[str, Dict[str, float]] = defaultdict(dict)
        
        # Pattern definitions for format validation
        self.patterns = {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\+?1?-?\.?\s?\(?(\d{3})\)?[\s\.-]?(\d{3})[\s\.-]?(\d{4})$',
            'date': r'^\d{4}-\d{2}-\d{2}$',
            'us_zip': r'^\d{5}(-\d{4})?$',
            'credit_card': r'^(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3[0-9]{13})$',
            'ssn': r'^\d{3}-\d{2}-\d{4}$'
        }
        
        # Tracking for missing values
        self.missing_count: Dict[str, int] = defaultdict(int)
        self.total_count: Dict[str, int] = defaultdict(int)
        
        # Tracking for duplicates
        self.seen_values: Dict[str, set] = defaultdict(set)
        
        # Cross-field validation rules
        self.cross_field_rules = [
            self._validate_age_range,
            self._validate_email_format,
            self._validate_date_relationships
        ]
    
    def detect_anomalies_in_record(self, record: Dict[str, Any], record_id: Optional[str] = None, 
                                   row_number: Optional[int] = None) -> List[Anomaly]:
        """
        Detect anomalies in a single record.
        
        Args:
            record: Dictionary representing a data record
            record_id: Optional identifier for the record
            row_number: Optional row number in the data stream
            
        Returns:
            List of detected anomalies
        """
        anomalies = []
        
        for field_name, value in record.items():
            # Update history and statistics
            self._update_field_history(field_name, value)
            
            # Check for missing values
            if self._is_missing_value(value):
                anomalies.append(self._create_missing_value_anomaly(field_name, value, record_id, row_number))
            
            # Check for outliers if the value is numeric
            if isinstance(value, (int, float)) and not self._is_missing_value(value):
                anomaly = self._detect_numeric_outliers(field_name, value, record_id, row_number)
                if anomaly:
                    anomalies.append(anomaly)
            
            # Check for format violations
            if self.config.enable_format_validation and not self._is_missing_value(value):
                format_anomalies = self._validate_format(field_name, value, record_id, row_number)
                anomalies.extend(format_anomalies)
            
            # Check for range violations
            if self.config.enable_range_validation and isinstance(value, (int, float)) and not self._is_missing_value(value):
                range_anomaly = self._validate_range(field_name, value, record_id, row_number)
                if range_anomaly:
                    anomalies.append(range_anomaly)
            
            # Check for duplicates
            if not self._is_missing_value(value):
                duplicate_anomaly = self._check_for_duplicates(field_name, value, record_id, row_number)
                if duplicate_anomaly:
                    anomalies.append(duplicate_anomaly)
        
        # Cross-field validation
        if self.config.enable_cross_field_validation:
            cross_field_anomalies = self._validate_cross_fields(record, record_id, row_number)
            anomalies.extend(cross_field_anomalies)
        
        return anomalies
    
    def _is_missing_value(self, value: Any) -> bool:
        """Check if a value should be considered missing"""
        if value is None:
            return True
        if isinstance(value, str) and value.strip().lower() in ['', 'null', 'none', 'n/a', 'na']:
            return True
        return False
    
    def _update_field_history(self, field_name: str, value: Any):
        """Update historical data for a field"""
        self.total_count[field_name] += 1
        
        if self._is_missing_value(value):
            self.missing_count[field_name] += 1
        else:
            self.all_values_history[field_name].append(value)
            
            if isinstance(value, (int, float)):
                self.numeric_history[field_name].append(value)
                
                # Update statistics for numeric fields
                numeric_vals = list(self.numeric_history[field_name])
                if len(numeric_vals) >= 2:
                    self.field_stats[field_name]['mean'] = statistics.mean(numeric_vals)
                    self.field_stats[field_name]['std'] = statistics.stdev(numeric_vals) if len(numeric_vals) > 1 else 0
                    self.field_stats[field_name]['min'] = min(numeric_vals)
                    self.field_stats[field_name]['max'] = max(numeric_vals)
            
            else:
                self.categorical_history[field_name].append(str(value))
    
    def _create_missing_value_anomaly(self, field_name: str, value: Any, record_id: Optional[str], 
                                      row_number: Optional[int]) -> Anomaly:
        """Create an anomaly for missing values"""
        # Calculate missing value percentage
        missing_pct = self.missing_count[field_name] / self.total_count[field_name] if self.total_count[field_name] > 0 else 0
        severity = SeverityLevel.HIGH if missing_pct > 0.3 else (SeverityLevel.MEDIUM if missing_pct > 0.1 else SeverityLevel.LOW)
        
        return Anomaly(
            anomaly_type=AnomalyType.MISSING_VALUE,
            field_name=field_name,
            value=value,
            severity=severity,
            description=f"Missing or null value detected in field '{field_name}'",
            confidence=min(1.0, missing_pct * 3),  # Confidence increases with missing rate
            record_id=record_id,
            row_number=row_number
        )
    
    def _detect_numeric_outliers(self, field_name: str, value: float, record_id: Optional[str], 
                                 row_number: Optional[int]) -> Optional[Anomaly]:
        """Detect outliers in numeric values using statistical methods"""
        if field_name not in self.field_stats or len(self.numeric_history[field_name]) < self.config.min_records_for_stats:
            return None  # Not enough data to detect outliers
        
        # Z-score method
        mean = self.field_stats[field_name]['mean']
        std = self.field_stats[field_name]['std']
        if std == 0:
            return None  # Avoid division by zero
        
        z_score = abs((value - mean) / std)
        if z_score > self.config.zscore_threshold:
            return Anomaly(
                anomaly_type=AnomalyType.OUTLIER,
                field_name=field_name,
                value=value,
                severity=SeverityLevel.HIGH,
                description=f"Value {value} is an outlier (z-score: {z_score:.2f}) in field '{field_name}'",
                confidence=min(1.0, z_score / (self.config.zscore_threshold * 2)),
                record_id=record_id,
                row_number=row_number
            )
        
        # IQR method
        sorted_vals = sorted(self.numeric_history[field_name])
        n = len(sorted_vals)
        q1_idx = n // 4
        q3_idx = 3 * n // 4
        q1 = sorted_vals[q1_idx]
        q3 = sorted_vals[q3_idx]
        iqr = q3 - q1
        lower_bound = q1 - (self.config.iqr_multiplier * iqr)
        upper_bound = q3 + (self.config.iqr_multiplier * iqr)
        
        if value < lower_bound or value > upper_bound:
            return Anomaly(
                anomaly_type=AnomalyType.OUTLIER,
                field_name=field_name,
                value=value,
                severity=SeverityLevel.HIGH,
                description=f"Value {value} is an outlier (outside IQR bounds [{lower_bound:.2f}, {upper_bound:.2f}]) in field '{field_name}'",
                confidence=0.8,
                record_id=record_id,
                row_number=row_number
            )
        
        return None
    
    def _validate_format(self, field_name: str, value: Any, record_id: Optional[str], 
                         row_number: Optional[int]) -> List[Anomaly]:
        """Validate format of field values"""
        anomalies = []
        
        # Check against known patterns
        for pattern_name, pattern in self.patterns.items():
            if pattern_name in field_name.lower():
                str_value = str(value)
                if not re.match(pattern, str_value):
                    severity = SeverityLevel.HIGH if pattern_name in ['email', 'ssn', 'credit_card'] else SeverityLevel.MEDIUM
                    anomalies.append(Anomaly(
                        anomaly_type=AnomalyType.INVALID_FORMAT,
                        field_name=field_name,
                        value=value,
                        severity=severity,
                        description=f"Value '{value}' does not match expected {pattern_name} format in field '{field_name}'",
                        confidence=0.9,
                        record_id=record_id,
                        row_number=row_number
                    ))
        
        # Additional custom validations
        if 'phone' in field_name.lower() and isinstance(value, str):
            # Remove common separators and check for 10 digits
            clean_phone = re.sub(r'[\s\-\(\)\+\.]', '', value)
            if not clean_phone.isdigit() or len(clean_phone) not in [10, 11]:
                anomalies.append(Anomaly(
                    anomaly_type=AnomalyType.INVALID_FORMAT,
                    field_name=field_name,
                    value=value,
                    severity=SeverityLevel.MEDIUM,
                    description=f"Phone number '{value}' does not have valid format in field '{field_name}'",
                    confidence=0.8,
                    record_id=record_id,
                    row_number=row_number
                ))
        
        return anomalies
    
    def _validate_range(self, field_name: str, value: Union[int, float], record_id: Optional[str], 
                        row_number: Optional[int]) -> Optional[Anomaly]:
        """Validate that numeric values are within expected ranges"""
        # Predefined expected ranges for common fields
        expected_ranges = {
            'age': (0, 150),
            'price': (0, float('inf')),
            'quantity': (0, float('inf')),
            'percentage': (0, 100),
            'score': (0, 100),
            'temperature': (-273, float('inf')),  # Celsius minimum
        }
        
        for common_field, (min_val, max_val) in expected_ranges.items():
            if common_field in field_name.lower():
                if value < min_val or value > max_val:
                    severity = SeverityLevel.HIGH if value < min_val else SeverityLevel.MEDIUM
                    return Anomaly(
                        anomaly_type=AnomalyType.RANGE_VIOLATION,
                        field_name=field_name,
                        value=value,
                        severity=severity,
                        description=f"Value {value} is outside expected range [{min_val}, {max_val}] for field '{field_name}'",
                        confidence=0.9,
                        record_id=record_id,
                        row_number=row_number
                    )
        
        return None
    
    def _check_for_duplicates(self, field_name: str, value: Any, record_id: Optional[str], 
                              row_number: Optional[int]) -> Optional[Anomaly]:
        """Check for duplicate values in fields where uniqueness is expected"""
        # Fields that are expected to be unique (can be customized based on schema)
        unique_fields = {'id', 'key', 'email', 'username', 'ssn', 'social_security', 'unique_id'}
        
        for unique_field in unique_fields:
            if unique_field in field_name.lower():
                str_val = str(value).lower()  # Case-insensitive comparison for some fields
                if str_val in self.seen_values[field_name]:
                    return Anomaly(
                        anomaly_type=AnomalyType.DUPLICATE_RECORD,
                        field_name=field_name,
                        value=value,
                        severity=SeverityLevel.HIGH,
                        description=f"Duplicate value '{value}' detected in field '{field_name}' expected to be unique",
                        confidence=1.0,
                        record_id=record_id,
                        row_number=row_number
                    )
                else:
                    self.seen_values[field_name].add(str_val)
        
        return None
    
    def _validate_cross_fields(self, record: Dict[str, Any], record_id: Optional[str], 
                               row_number: Optional[int]) -> List[Anomaly]:
        """Validate relationships between fields"""
        anomalies = []
        
        for rule in self.cross_field_rules:
            rule_anomalies = rule(record, record_id, row_number)
            anomalies.extend(rule_anomalies)
        
        return anomalies
    
    def _validate_age_range(self, record: Dict[str, Any], record_id: Optional[str], 
                           row_number: Optional[int]) -> List[Anomaly]:
        """Validate age-related fields"""
        anomalies = []
        
        # Look for age-related fields
        for field_name, value in record.items():
            if 'age' in field_name.lower() and isinstance(value, (int, float)):
                if value < 0 or value > 150:
                    anomalies.append(Anomaly(
                        anomaly_type=AnomalyType.RANGE_VIOLATION,
                        field_name=field_name,
                        value=value,
                        severity=SeverityLevel.HIGH,
                        description=f"Age value {value} is outside valid range [0, 150]",
                        confidence=0.95,
                        record_id=record_id,
                        row_number=row_number
                    ))
        
        # Check age against birth date if both present
        age = None
        birth_year = None
        
        for field_name, value in record.items():
            if 'age' in field_name.lower() and isinstance(value, (int, float)):
                age = int(value)
            elif 'birth' in field_name.lower() and 'date' in field_name.lower():
                try:
                    if isinstance(value, str) and len(value) >= 4:
                        birth_year = int(value[:4])
                    elif isinstance(value, datetime.date):
                        birth_year = value.year
                except (ValueError, TypeError):
                    pass
        
        if age is not None and birth_year is not None:
            current_year = datetime.datetime.now().year
            calculated_age = current_year - birth_year
            
            # Allow for some variance (e.g., if birth date is end of year)
            if abs(age - calculated_age) > 2:
                anomalies.append(Anomaly(
                    anomaly_type=AnomalyType.INCONSISTENCY,
                    field_name='age',
                    value=age,
                    severity=SeverityLevel.MEDIUM,
                    description=f"Age {age} doesn't match calculated age {calculated_age} from birth year {birth_year}",
                    confidence=0.8,
                    record_id=record_id,
                    row_number=row_number,
                    additional_info={'calculated_age': calculated_age, 'birth_year': birth_year}
                ))
        
        return anomalies
    
    def _validate_email_format(self, record: Dict[str, Any], record_id: Optional[str], 
                              row_number: Optional[int]) -> List[Anomaly]:
        """Validate email format"""
        anomalies = []
        
        for field_name, value in record.items():
            if 'email' in field_name.lower() and isinstance(value, str):
                if not re.match(self.patterns['email'], value):
                    anomalies.append(Anomaly(
                        anomaly_type=AnomalyType.INVALID_FORMAT,
                        field_name=field_name,
                        value=value,
                        severity=SeverityLevel.HIGH,
                        description=f"Invalid email format '{value}' in field '{field_name}'",
                        confidence=0.9,
                        record_id=record_id,
                        row_number=row_number
                    ))
        
        return anomalies
    
    def _validate_date_relationships(self, record: Dict[str, Any], record_id: Optional[str], 
                                    row_number: Optional[int]) -> List[Anomaly]:
        """Validate relationships between date fields"""
        anomalies = []
        
        date_fields = {}
        for field_name, value in record.items():
            if 'date' in field_name.lower() or 'time' in field_name.lower():
                if isinstance(value, str) and re.match(r'^\d{4}-\d{2}-\d{2}', value):
                    try:
                        date_fields[field_name] = datetime.datetime.fromisoformat(value.split('T')[0])
                    except ValueError:
                        continue
                elif isinstance(value, datetime.datetime):
                    date_fields[field_name] = value
        
        # Check for impossible date relationships (e.g., end date before start date)
        for start_field, start_date in date_fields.items():
            for end_field, end_date in date_fields.items():
                if 'start' in start_field.lower() and 'end' in end_field.lower():
                    if start_date > end_date:
                        anomalies.append(Anomaly(
                            anomaly_type=AnomalyType.INCONSISTENCY,
                            field_name=f"{start_field} and {end_field}",
                            value=f"{start_date} > {end_date}",
                            severity=SeverityLevel.HIGH,
                            description=f"Start date {start_date} is after end date {end_date}",
                            confidence=0.95,
                            record_id=record_id,
                            row_number=row_number
                        ))
        
        return anomalies
    
    def get_field_statistics(self, field_name: str) -> Dict[str, Any]:
        """Get statistics for a specific field"""
        stats = {
            'field_name': field_name,
            'total_count': self.total_count[field_name],
            'missing_count': self.missing_count[field_name],
            'missing_percentage': self.missing_count[field_name] / self.total_count[field_name] if self.total_count[field_name] > 0 else 0,
            'numeric_stats': {},
            'categorical_stats': {}
        }
        
        if field_name in self.field_stats:
            stats['numeric_stats'] = dict(self.field_stats[field_name])
        
        if field_name in self.categorical_history:
            value_counts = {}
            for val in self.categorical_history[field_name]:
                value_counts[val] = value_counts.get(val, 0) + 1
            stats['categorical_stats']['value_counts'] = value_counts
            stats['categorical_stats']['unique_count'] = len(value_counts)
        
        return stats
    
    def reset_field_history(self, field_name: str):
        """Reset historical data for a specific field"""
        if field_name in self.numeric_history:
            self.numeric_history[field_name].clear()
        if field_name in self.categorical_history:
            self.categorical_history[field_name].clear()
        if field_name in self.all_values_history:
            self.all_values_history[field_name].clear()
        if field_name in self.field_stats:
            self.field_stats[field_name].clear()
        if field_name in self.seen_values:
            self.seen_values[field_name].clear()
        
        self.missing_count[field_name] = 0
        self.total_count[field_name] = 0


class RealTimeAnomalyDetectionSystem:
    """
    Main system for real-time anomaly detection in data integration
    """
    
    def __init__(self, config: Optional[AnomalyDetectionConfig] = None):
        self.detector = RealTimeAnomalyDetector(config)
        self.global_anomalies: List[Anomaly] = []
        self.session_start_time = datetime.datetime.now()
    
    def process_record(self, record: Dict[str, Any], record_id: Optional[str] = None, 
                      row_number: Optional[int] = None) -> List[Anomaly]:
        """
        Process a single record and detect anomalies.
        
        Args:
            record: Dictionary representing a data record
            record_id: Optional identifier for the record
            row_number: Optional row number in the data stream
            
        Returns:
            List of detected anomalies
        """
        anomalies = self.detector.detect_anomalies_in_record(record, record_id, row_number)
        self.global_anomalies.extend(anomalies)
        return anomalies
    
    def process_batch(self, records: List[Dict[str, Any]]) -> List[Anomaly]:
        """
        Process a batch of records and detect anomalies.
        
        Args:
            records: List of dictionaries representing data records
            
        Returns:
            List of all detected anomalies
        """
        all_anomalies = []
        for i, record in enumerate(records):
            record_anomalies = self.process_record(record, f"record_{i}", i)
            all_anomalies.extend(record_anomalies)
        return all_anomalies
    
    def get_detection_summary(self) -> Dict[str, Any]:
        """Get a summary of anomaly detection results"""
        if not self.global_anomalies:
            return {"message": "No anomalies detected yet"}
        
        summary = {
            "total_anomalies": len(self.global_anomalies),
            "session_duration": str(datetime.datetime.now() - self.session_start_time),
            "anomalies_by_type": {},
            "anomalies_by_severity": {},
            "affected_fields": set(),
            "top_fields_by_anomaly_count": {}
        }
        
        # Count anomalies by type
        type_counts = defaultdict(int)
        severity_counts = defaultdict(int)
        
        for anomaly in self.global_anomalies:
            type_counts[anomaly.anomaly_type.value] += 1
            severity_counts[anomaly.severity.value] += 1
            summary["affected_fields"].add(anomaly.field_name)
        
        summary["anomalies_by_type"] = dict(type_counts)
        summary["anomalies_by_severity"] = dict(severity_counts)
        summary["affected_fields"] = list(summary["affected_fields"])
        
        # Count anomalies by field
        field_counts = defaultdict(int)
        for anomaly in self.global_anomalies:
            field_counts[anomaly.field_name] += 1
        
        # Sort fields by anomaly count
        sorted_fields = sorted(field_counts.items(), key=lambda x: x[1], reverse=True)
        summary["top_fields_by_anomaly_count"] = dict(sorted_fields[:10])  # Top 10 fields
        
        return summary
    
    def get_field_insights(self, field_name: str) -> Dict[str, Any]:
        """Get detailed insights for a specific field"""
        return self.detector.get_field_statistics(field_name)
    
    def generate_detection_report(self) -> str:
        """Generate a comprehensive anomaly detection report"""
        summary = self.get_detection_summary()
        
        report = []
        report.append("Real-Time Anomaly Detection Report")
        report.append("=" * 40)
        report.append(f"Session Duration: {summary.get('session_duration', 'N/A')}")
        report.append(f"Total Anomalies Detected: {summary.get('total_anomalies', 0)}")
        report.append("")
        
        if 'anomalies_by_type' in summary:
            report.append("Anomalies by Type:")
            report.append("-" * 18)
            for anomaly_type, count in summary['anomalies_by_type'].items():
                report.append(f"  {anomaly_type}: {count}")
            report.append("")
        
        if 'anomalies_by_severity' in summary:
            report.append("Anomalies by Severity:")
            report.append("-" * 20)
            for severity, count in summary['anomalies_by_severity'].items():
                report.append(f"  {severity}: {count}")
            report.append("")
        
        if 'top_fields_by_anomaly_count' in summary:
            report.append("Top Fields by Anomaly Count:")
            report.append("-" * 28)
            for field, count in list(summary['top_fields_by_anomaly_count'].items())[:10]:
                report.append(f"  {field}: {count} anomalies")
            report.append("")
        
        if 'affected_fields' in summary and summary['affected_fields']:
            report.append(f"Affected Fields: {', '.join(list(summary['affected_fields'])[:10])}")
            if len(summary['affected_fields']) > 10:
                report.append(f"  ... and {len(summary['affected_fields']) - 10} more fields")
            report.append("")
        
        return "\n".join(report)
    
    def reset_detection_session(self):
        """Reset the detection session to start fresh"""
        self.global_anomalies = []
        self.session_start_time = datetime.datetime.now()
        # Reset the detector's history as well
        for field in list(self.detector.numeric_history.keys()):
            self.detector.reset_field_history(field)


def main():
    """
    Main function to demonstrate the Real-time Anomaly Detection system
    """
    print("Initializing Real-time Anomaly Detection System...")
    
    # Create configuration
    config = AnomalyDetectionConfig(
        zscore_threshold=2.0,  # Lower threshold for demo purposes
        iqr_multiplier=1.0,
        missing_value_threshold=0.05
    )
    
    # Initialize the anomaly detection system
    anomaly_system = RealTimeAnomalyDetectionSystem(config)
    
    print("\n--- Real-time Anomaly Detection Demo ---")
    
    # Simulate a data stream with various anomalies
    test_records = [
        {"id": 1, "name": "John Doe", "age": 25, "email": "john@example.com", "salary": 50000, "start_date": "2023-01-15"},
        {"id": 2, "name": "Jane Smith", "age": 30, "email": "jane@example.com", "salary": 60000, "start_date": "2023-02-20"},
        {"id": 3, "name": "Bob Johnson", "age": 150, "email": "invalid-email", "salary": 1000000, "start_date": "2023-03-10"},  # Anomalies: age, email, salary
        {"id": 4, "name": "", "age": 35, "email": "charlie@example.com", "salary": 75000, "start_date": "2022-12-01"},  # Anomalies: empty name
        {"id": 5, "name": "Diana Prince", "age": 28, "email": "diana@justice.league", "salary": 80000, "start_date": "2024-10-01"},  # Anomalies: unusual domain, future date
        {"id": 5, "name": "Duplicate Entry", "age": 32, "email": "different@email.com", "salary": 70000, "start_date": "2023-05-05"},  # Anomalies: duplicate ID
        {"id": 6, "name": "Eve Wilson", "age": -5, "email": "eve@example.com", "salary": 55000, "start_date": "2023-05-05"},  # Anomalies: negative age
    ]
    
    print(f"Processing {len(test_records)} records with anomalies...")
    
    for i, record in enumerate(test_records):
        print(f"\nProcessing record {i+1}: {record}")
        
        anomalies = anomaly_system.process_record(record, f"rec_{i+1}", i+1)
        
        if anomalies:
            print(f"  Detected {len(anomalies)} anomaly/ies:")
            for anomaly in anomalies:
                print(f"    - {anomaly.severity.value.upper()}: {anomaly.description} (confidence: {anomaly.confidence:.2f})")
        else:
            print("  No anomalies detected")
    
    # Generate a summary report
    print("\n" + "="*60)
    print("ANOMALY DETECTION SUMMARY")
    print("="*60)
    
    summary = anomaly_system.get_detection_summary()
    print(f"Total anomalies detected: {summary['total_anomalies']}")
    print(f"Anomalies by type: {summary['anomalies_by_type']}")
    print(f"Anomalies by severity: {summary['anomalies_by_severity']}")
    print(f"Top affected fields: {dict(list(summary['top_fields_by_anomaly_count'].items())[:5])}")
    
    # Generate detailed report
    print("\n" + anomaly_system.generate_detection_report())
    
    # Show detailed field insights for age field
    print("\nDetailed insights for 'age' field:")
    age_insights = anomaly_system.get_field_insights('age')
    print(f"  Missing percentage: {age_insights['missing_percentage']:.2%}")
    if age_insights['numeric_stats']:
        print(f"  Mean: {age_insights['numeric_stats'].get('mean', 'N/A')}")
        print(f"  Min: {age_insights['numeric_stats'].get('min', 'N/A')}")
        print(f"  Max: {age_insights['numeric_stats'].get('max', 'N/A')}")
    
    print("\nReal-time Anomaly Detection system successfully implemented!")
    print("The system can detect various types of data quality issues in real-time.")


if __name__ == "__main__":
    main()