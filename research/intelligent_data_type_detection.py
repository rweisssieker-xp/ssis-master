"""
Intelligent Data Type Detection Based on Content
This module analyzes column names and sample data to determine appropriate 
SSIS data types for table columns.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json


class SSISDataType(Enum):
    """SSIS data types"""
    DT_TEXT = ("DT_TEXT", "TextString")
    DT_NTEXT = ("DT_NTEXT", "UnicodeTextString")
    DT_STR = ("DT_STR", "AnsiString")
    DT_WSTR = ("DT_WSTR", "UnicodeString")
    DT_I1 = ("DT_I1", "SByte")
    DT_I2 = ("DT_I2", "Int16")
    DT_I4 = ("DT_I4", "Int32")
    DT_I8 = ("DT_I8", "Int64")
    DT_UI1 = ("DT_UI1", "Byte")
    DT_UI2 = ("DT_UI2", "UInt16")
    DT_UI4 = ("DT_UI4", "UInt32")
    DT_UI8 = ("DT_UI8", "UInt64")
    DT_R4 = ("DT_R4", "Single")
    DT_R8 = ("DT_R8", "Double")
    DT_CY = ("DT_CY", "Currency")
    DT_DATE = ("DT_DATE", "Date")
    DT_DBDATE = ("DT_DBDATE", "DBDate")
    DT_DBTIME = ("DT_DBTIME", "DBTime")
    DT_DBTIMESTAMP = ("DT_DBTIMESTAMP", "DBTimeStamp")
    DT_BOOL = ("DT_BOOL", "Boolean")
    DT_GUID = ("DT_GUID", "Guid")


@dataclass
class ColumnAnalysis:
    """Analysis results for a single column"""
    column_name: str
    suggested_data_type: SSISDataType
    confidence: float
    sample_values: List[str]
    length_recommendation: Optional[int]
    nullable: bool
    description: str


@dataclass
class DataTypeDetectionResult:
    """Results of data type detection for a table"""
    table_name: str
    columns: List[ColumnAnalysis]
    overall_confidence: float


class IntelligentDataTypeDetector:
    """
    Detector that intelligently determines appropriate SSIS data types
    based on column names and sample data.
    """
    
    def __init__(self):
        # Define patterns for different data types
        self.patterns = {
            'date': [
                r'.*date.*',
                r'.*time.*',
                r'.*timestamp.*',
                r'.*datetime.*',
                r'.*created.*',
                r'.*modified.*',
                r'.*updated.*',
                r'.*dob.*',  # date of birth
                r'.*birth.*'
            ],
            'numeric': [
                r'.*id.*',
                r'.*count.*',
                r'.*amount.*',
                r'.*price.*',
                r'.*cost.*',
                r'.*quantity.*',
                r'.*qty.*',
                r'.*value.*',
                r'.*number.*',
                r'.*num.*',
                r'.*age.*',
                r'.*year.*',
                r'.*month.*'
            ],
            'boolean': [
                r'.*active.*',
                r'.*enabled.*',
                r'.*disabled.*',
                r'.*flag.*',
                r'.*is_.*',
                r'.*has_.*',
                r'.*allow.*',
                r'.*can.*',
                r'.*(?<!_)ok.*'  # 'ok' but not as suffix
            ],
            'currency': [
                r'.*price.*',
                r'.*cost.*',
                r'.*amount.*',
                r'.*total.*',
                r'.*balance.*',
                r'.*salary.*',
                r'.*wage.*'
            ],
            'identifier': [
                r'.*guid.*',
                r'.*uuid.*',
                r'.*id.*',
                r'.*code.*',
                r'.*key.*',
                r'.*ref.*',
                r'.*reference.*'
            ]
        }
        
        # Define specific name mappings
        self.name_mappings = {
            'id': SSISDataType.DT_I4,
            'guid': SSISDataType.DT_GUID,
            'date': SSISDataType.DT_DBDATE,
            'time': SSISDataType.DT_DBTIME,
            'timestamp': SSISDataType.DT_DBTIMESTAMP,
            'datetime': SSISDataType.DT_DBTIMESTAMP,
            'amount': SSISDataType.DT_CY,
            'price': SSISDataType.DT_CY,
            'cost': SSISDataType.DT_CY,
            'total': SSISDataType.DT_CY,
            'balance': SSISDataType.DT_CY,
            'salary': SSISDataType.DT_CY,
            'age': SSISDataType.DT_I4,
            'year': SSISDataType.DT_I2,
            'month': SSISDataType.DT_UI1,
            'active': SSISDataType.DT_BOOL,
            'enabled': SSISDataType.DT_BOOL,
            'disabled': SSISDataType.DT_BOOL,
            'flag': SSISDataType.DT_BOOL
        }
    
    def detect_data_types(self, table_name: str, columns: List[str], 
                         sample_data: Optional[Dict[str, List[str]]] = None) -> DataTypeDetectionResult:
        """
        Detect data types for columns based on names and optional sample data.
        
        Args:
            table_name: Name of the table
            columns: List of column names
            sample_data: Optional dictionary mapping column names to sample values
            
        Returns:
            DataTypeDetectionResult with suggested types
        """
        column_analyses = []
        total_confidence = 0.0
        
        for col_name in columns:
            analysis = self._analyze_column(col_name, sample_data.get(col_name) if sample_data else [])
            column_analyses.append(analysis)
            total_confidence += analysis.confidence
        
        overall_confidence = total_confidence / len(columns) if columns else 0.0
        
        return DataTypeDetectionResult(
            table_name=table_name,
            columns=column_analyses,
            overall_confidence=overall_confidence
        )
    
    def _analyze_column(self, column_name: str, sample_values: List[str]) -> ColumnAnalysis:
        """
        Analyze a single column to determine the best data type.
        
        Args:
            column_name: Name of the column
            sample_values: Sample values for the column (optional)
            
        Returns:
            ColumnAnalysis with the suggested type
        """
        column_lower = column_name.lower().strip()
        
        # First, try exact name matches
        if column_lower in self.name_mappings:
            data_type = self.name_mappings[column_lower]
            confidence = 0.9
            description = f"Exact match for '{column_lower}'"
            return self._create_analysis(column_name, data_type, confidence, sample_values, description)
        
        # Check against patterns
        for data_type_category, patterns in self.patterns.items():
            for pattern in patterns:
                if re.match(pattern, column_lower):
                    # Determine specific data type based on category
                    data_type = self._get_data_type_for_category(data_type_category, sample_values)
                    confidence = 0.7
                    description = f"Pattern match for '{data_type_category}' category"
                    return self._create_analysis(column_name, data_type, confidence, sample_values, description)
        
        # If we have sample data, analyze the values
        if sample_values:
            return self._analyze_sample_data(column_name, sample_values)
        
        # Default to string type if no patterns match
        return self._create_analysis(column_name, SSISDataType.DT_WSTR, 0.5, sample_values, 
                                   "Default Unicode string type")
    
    def _get_data_type_for_category(self, category: str, sample_values: List[str]) -> SSISDataType:
        """
        Get appropriate data type based on category and sample data.
        """
        if category == 'date':
            if sample_values:
                # Analyze sample values to determine precision
                for value in sample_values:
                    if ' ' in value or 'T' in value:  # Contains time
                        return SSISDataType.DT_DBTIMESTAMP
                    elif ':' in value:  # Contains time
                        return SSISDataType.DT_DBTIMESTAMP
                return SSISDataType.DT_DBDATE
            
            return SSISDataType.DT_DBDATE
        
        elif category == 'numeric':
            if sample_values:
                # Check if values are integers or have decimals
                has_decimals = any('.' in str(val) for val in sample_values if str(val).replace('.', '').replace('-', '').isdigit())
                if has_decimals:
                    return SSISDataType.DT_R8
                else:
                    # Determine size based on value range
                    try:
                        max_val = max(int(val) for val in sample_values if str(val).replace('-', '').isdigit())
                        if max_val <= 32767 and max_val >= -32768:
                            return SSISDataType.DT_I2
                        elif max_val <= 2147483647 and max_val >= -2147483648:
                            return SSISDataType.DT_I4
                        else:
                            return SSISDataType.DT_I8
                    except ValueError:
                        # If conversion fails, default to int32
                        return SSISDataType.DT_I4
            return SSISDataType.DT_I4
        
        elif category == 'boolean':
            return SSISDataType.DT_BOOL
        
        elif category == 'currency':
            return SSISDataType.DT_CY
        
        elif category == 'identifier':
            # Check for GUID pattern in sample data
            if sample_values:
                for value in sample_values:
                    if re.match(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$', str(value)):
                        return SSISDataType.DT_GUID
            return SSISDataType.DT_WSTR  # Default to string for identifiers
        
        return SSISDataType.DT_WSTR  # Default fallback
    
    def _analyze_sample_data(self, column_name: str, sample_values: List[str]) -> ColumnAnalysis:
        """
        Analyze sample data to determine the best data type.
        """
        # Remove empty values
        sample_values = [v for v in sample_values if v is not None and str(v).strip() != '']
        
        if not sample_values:
            # If no valid samples, default to string
            return self._create_analysis(column_name, SSISDataType.DT_WSTR, 0.4, sample_values, 
                                       "No sample data provided, defaulted to string")
        
        # Analyze the values to determine data type
        # Check for GUIDs first
        all_guids = all(re.match(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$', str(v)) for v in sample_values)
        if all_guids:
            return self._create_analysis(column_name, SSISDataType.DT_GUID, 0.95, sample_values, 
                                       "All values match GUID pattern")
        
        # Check if all values are numeric
        all_numeric = all(self._is_numeric(str(v)) for v in sample_values)
        if all_numeric:
            # Check if they're integers (no decimal point)
            all_integers = all('.' not in str(v) for v in sample_values if self._is_numeric(str(v)))
            
            if all_integers:
                # Determine integer size
                try:
                    max_val = max(int(float(v)) for v in sample_values if self._is_numeric(str(v)))
                    min_val = min(int(float(v)) for v in sample_values if self._is_numeric(str(v)))
                    
                    if min_val >= -128 and max_val <= 127:
                        return self._create_analysis(column_name, SSISDataType.DT_I1, 0.85, sample_values, 
                                                   "All values are small integers")
                    elif min_val >= -32768 and max_val <= 32767:
                        return self._create_analysis(column_name, SSISDataType.DT_I2, 0.85, sample_values, 
                                                   "All values are integers in Int16 range")
                    elif min_val >= -2147483648 and max_val <= 2147483647:
                        return self._create_analysis(column_name, SSISDataType.DT_I4, 0.9, sample_values, 
                                                   "All values are integers in Int32 range")
                    else:
                        return self._create_analysis(column_name, SSISDataType.DT_I8, 0.8, sample_values, 
                                                   "All values are large integers")
                except ValueError:
                    # If conversion fails, default to Double
                    pass
            
            # Check for currency patterns (decimal numbers with 2 decimal places)
            all_currency = all(self._is_currency_format(str(v)) for v in sample_values)
            if all_currency:
                return self._create_analysis(column_name, SSISDataType.DT_CY, 0.8, sample_values, 
                                           "All values match currency format")
            
            # Default to double for numeric values
            return self._create_analysis(column_name, SSISDataType.DT_R8, 0.75, sample_values, 
                                       "All values are numeric, using Double")
        
        # Check for boolean values
        all_boolean = all(self._is_boolean(str(v)) for v in sample_values)
        if all_boolean:
            return self._create_analysis(column_name, SSISDataType.DT_BOOL, 0.85, sample_values, 
                                       "All values are boolean")
        
        # Check for date/datetime patterns
        all_dates = all(self._is_date_format(str(v)) for v in sample_values)
        if all_dates:
            # Determine if it's date or datetime based on format
            has_time = any(' ' in str(v) or 'T' in str(v) or ':' in str(v) for v in sample_values)
            if has_time:
                return self._create_analysis(column_name, SSISDataType.DT_DBTIMESTAMP, 0.8, sample_values, 
                                           "All values are datetime format")
            else:
                return self._create_analysis(column_name, SSISDataType.DT_DBDATE, 0.75, sample_values, 
                                           "All values are date format")
        
        # Default to string type
        # Determine if Unicode string is needed based on character content
        needs_unicode = any(ord(c) > 127 for val in sample_values for c in str(val))
        data_type = SSISDataType.DT_WSTR if needs_unicode else SSISDataType.DT_STR
        
        # Suggest length based on sample values
        max_length = max(len(str(v)) for v in sample_values) if sample_values else 50
        
        return self._create_analysis(column_name, data_type, 0.6, sample_values, 
                                   f"Defaulting to string type based on sample analysis, max length: {max_length}")
    
    def _is_numeric(self, value: str) -> bool:
        """Check if a value is numeric."""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def _is_currency_format(self, value: str) -> bool:
        """Check if a value is in currency format."""
        # Check for pattern like "123.45" where there are exactly 2 decimal places
        match = re.match(r'^-?\d+\.\d{2}$', value)
        if match:
            return True
        
        # Remove common currency symbols and check again
        value_clean = re.sub(r'[$€£¥₹]', '', value)
        match = re.match(r'^-?\d+\.\d{2}$', value_clean)
        return bool(match)
    
    def _is_boolean(self, value: str) -> bool:
        """Check if a value represents a boolean."""
        boolean_values = {'true', 'false', 'yes', 'no', '1', '0', 't', 'f', 'y', 'n'}
        return str(value).lower().strip() in boolean_values
    
    def _is_date_format(self, value: str) -> bool:
        """Check if a value is in a common date format."""
        # Common date patterns
        date_patterns = [
            r'^\d{4}-\d{2}-\d{2}$',  # YYYY-MM-DD
            r'^\d{2}/\d{2}/\d{4}$',  # MM/DD/YYYY
            r'^\d{2}-\d{2}-\d{4}$',  # MM-DD-YYYY
            r'^\d{4}/\d{2}/\d{2}$',  # YYYY/MM/DD
            r'^\d{1,2}/\d{1,2}/\d{4}$',  # M/D/YYYY or MM/DD/YYYY
            r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$',  # YYYY-MM-DD HH:MM:SS
            r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$',  # YYYY-MM-DDTHH:MM:SS
        ]
        
        for pattern in date_patterns:
            if re.match(pattern, value.strip()):
                return True
        return False
    
    def _create_analysis(self, column_name: str, data_type: SSISDataType, confidence: float, 
                        sample_values: List[str], description: str) -> ColumnAnalysis:
        """Create a ColumnAnalysis object with appropriate length recommendation."""
        # Determine length recommendation based on data type and sample data
        length_recommendation = None
        
        if data_type in (SSISDataType.DT_STR, SSISDataType.DT_WSTR):
            if sample_values:
                length_recommendation = max(len(str(v)) for v in sample_values) + 10  # Add buffer
            else:
                length_recommendation = 50  # Default for strings
        
        # Assume nullable if we don't have definitive information against it
        nullable = True
        
        return ColumnAnalysis(
            column_name=column_name,
            suggested_data_type=data_type,
            confidence=confidence,
            sample_values=sample_values[:3],  # Only store first 3 samples to save space
            length_recommendation=length_recommendation,
            nullable=nullable,
            description=description
        )


class DataTypeDetectionSystem:
    """
    Main system for intelligent data type detection
    """
    
    def __init__(self):
        self.detector = IntelligentDataTypeDetector()
    
    def analyze_table(self, table_name: str, columns: List[str], 
                     sample_data: Optional[Dict[str, List[str]]] = None) -> DataTypeDetectionResult:
        """
        Analyze a table's columns to suggest appropriate data types.
        
        Args:
            table_name: Name of the table to analyze
            columns: List of column names in the table
            sample_data: Optional dictionary mapping column names to lists of sample values
            
        Returns:
            DataTypeDetectionResult with suggested types
        """
        return self.detector.detect_data_types(table_name, columns, sample_data)
    
    def get_ssis_data_type_mapping(self) -> Dict[str, str]:
        """
        Get a mapping of SSIS data types to their names for reference.
        """
        return {dt.value[0]: dt.value[1] for dt in SSISDataType}
    
    def generate_data_type_report(self, result: DataTypeDetectionResult) -> str:
        """
        Generate a human-readable report of the data type analysis.
        """
        report = []
        report.append(f"SSIS Data Type Detection Report for Table: {result.table_name}")
        report.append("=" * 60)
        report.append(f"Overall Confidence: {result.overall_confidence:.2f}")
        report.append("")
        
        for i, col_analysis in enumerate(result.columns):
            report.append(f"Column {i+1}: {col_analysis.column_name}")
            report.append(f"  Suggested Type: {col_analysis.suggested_data_type.value[0]} ({col_analysis.suggested_data_type.value[1]})")
            report.append(f"  Confidence: {col_analysis.confidence:.2f}")
            report.append(f"  Description: {col_analysis.description}")
            
            if col_analysis.length_recommendation:
                report.append(f"  Recommended Length: {col_analysis.length_recommendation}")
            
            if col_analysis.sample_values:
                samples = ', '.join(repr(val) for val in col_analysis.sample_values)
                report.append(f"  Sample Values: {samples}")
            
            report.append("")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Intelligent Data Type Detection Based on Content")
    print("=" * 50)
    
    # Initialize the data type detection system
    detection_system = DataTypeDetectionSystem()
    
    # Test with sample data
    sample_columns = [
        "CustomerID",
        "CustomerName", 
        "RegistrationDate",
        "IsActive",
        "TotalPurchases",
        "AccountBalance",
        "CustomerGUID",
        "Age",
        "IsVip"
    ]
    
    # Provide sample data for some columns
    sample_data = {
        "CustomerID": ["1", "2", "3", "4", "5"],
        "CustomerName": ["John Smith", "Jane Doe", "Bob Johnson", "Alice Brown", "Charlie Wilson"],
        "RegistrationDate": ["2023-01-15", "2023-02-20", "2023-03-10", "2023-04-05", "2023-05-12"],
        "IsActive": ["true", "false", "true", "true", "false"],
        "TotalPurchases": ["12", "8", "25", "3", "42"],
        "AccountBalance": ["1250.75", "2800.00", "450.25", "12000.50", "875.99"],
        "CustomerGUID": [
            "550e8400-e29b-41d4-a716-446655440000",
            "550e8400-e29b-41d4-a716-446655440001", 
            "550e8400-e29b-41d4-a716-446655440002",
            "550e8400-e29b-41d4-a716-446655440003",
            "550e8400-e29b-41d4-a716-446655440004"
        ],
        "Age": ["25", "34", "45", "28", "52"],
        "IsVip": ["1", "0", "1", "0", "1"]
    }
    
    print("\nAnalyzing sample table with provided sample data...")
    result = detection_system.analyze_table("Customer", sample_columns, sample_data)
    
    # Generate and display the report
    report = detection_system.generate_data_type_report(result)
    print(report)
    
    # Test without sample data
    print("\n" + "="*60)
    print("Testing with NO sample data (relying on column names only)...")
    result_no_samples = detection_system.analyze_table("Orders", 
                                                      ["OrderID", "OrderDate", "OrderAmount", "IsProcessed"],
                                                      {})
    
    report_no_samples = detection_system.generate_data_type_report(result_no_samples)
    print(report_no_samples)
    
    print("\nData Type Detection System successfully implemented!")
    print("The system intelligently determines appropriate SSIS data types based on column names and sample data.")