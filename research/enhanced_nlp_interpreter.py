"""
Enhanced NLP Requirement Interpreter for SSIS Package Generation
This module handles the interpretation of natural language requirements 
and converts them into SSIS component specifications with improved parsing.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from ssis_component_generator import (
    SSISComponentType, 
    ConnectionManager, 
    SQLTask, 
    DataFlowTask, 
    OLEDBSource, 
    OLEDBDestination,
    Parameter,
    SSISPackage
)


@dataclass
class Requirement:
    """Represents a parsed requirement from natural language"""
    requirement_type: str  # e.g., "data_extraction", "data_transformation", "control_flow"
    source: str  # source system/database
    destination: str  # destination system/database
    table_source: str  # source table
    table_destination: str  # destination table
    columns: List[str]  # columns to process
    transformations: List[str]  # transformations to apply
    schedule: str  # execution schedule
    filters: List[str]  # filter conditions
    description: str  # original description


class EnhancedNLPInterpreter:
    """
    Enhanced Natural Language Processing interpreter for SSIS requirements.
    Uses advanced pattern matching and rule-based parsing to extract SSIS component specifications.
    """
    
    def __init__(self):
        # Improved patterns for better parsing
        self.patterns = {
            'database_extraction': [
                # Pattern: "from [DatabaseName] [TableName] to [DatabaseName] [TableName]"
                r'from\s+(?P<source_db>[\w\s-]+?)\s+(?P<table_source>[\w\._-]+?)\s+to\s+(?P<dest_db>[\w\s-]+?)\s+(?P<table_dest>[\w\._-]+)',
                # Pattern: "from [DatabaseName].[TableName] to [DatabaseName].[TableName]"
                r'from\s+(?P<source_db>[\w\._-]+?)\.(?P<table_source>[\w\._-]+?)\s+to\s+(?P<dest_db>[\w\._-]+?)\.(?P<table_dest>[\w\._-]+)',
                # Pattern: "from [TableName] in [DatabaseName] to [TableName] in [DatabaseName]"
                r'from\s+(?P<table_source>[\w\._-]+?)\s+in\s+(?P<source_db>[\w\s-]+?)\s+to\s+(?P<table_dest>[\w\._-]+?)\s+in\s+(?P<dest_db>[\w\s-]+?)',
            ],
            'simple_extraction': [
                # Pattern: "from [TableName] to [TableName]"
                r'from\s+(?P<table_source>[\w\._-]+?)\s+to\s+(?P<table_dest>[\w\._-]+)',
                # Pattern: "extract [TableName] to [TableName]"
                r'extract\s+(?P<table_source>[\w\._-]+?)\s+to\s+(?P<table_dest>[\w\._-]+)',
                # Pattern: "copy [TableName] to [TableName]"
                r'copy\s+(?P<table_source>[\w\._-]+?)\s+to\s+(?P<table_dest>[\w\._-]+)',
            ],
            'source_destination': [
                # Pattern: "from [SystemName] to [SystemName]"
                r'from\s+(?P<source>[\w\s-]+?)\s+(?:system|database|server)\s+to\s+(?P<destination>[\w\s-]+?)\s+(?:system|database|server)',
                # Pattern: "from [SystemName] to [SystemName]" (without system/database labels)
                r'from\s+(?P<source>[\w\s-]+?)\s+to\s+(?P<destination>[\w\s-]+?)',
            ],
            'columns': [
                # Pattern: "columns [col1, col2, col3]"
                r'columns?\s+(?:as\s+)?(?P<columns>[\w\s\._,-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
                # Pattern: "select [col1, col2, col3]"
                r'select\s+(?P<columns>[\w\s\._,-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
                # Pattern: "fields [col1, col2, col3]"
                r'fields?\s+(?P<columns>[\w\s\._,-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
                # Pattern: "[col1, col2, col3] columns"
                r'(?P<columns>[\w\s\._,-]+?)\s+columns?(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
            ],
            'transformations': [
                # Pattern: "convert [details]", "change [details]", etc.
                r'(?:convert|change|modify|transform)\s+(?P<transform>[\w\s\.\-,\(\)]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:calculate|compute)\s+(?P<transform>[\w\s\.\-,\(\)]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:aggregate|summarize)\s+(?P<transform>[\w\s\.\-,\(\)]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:join)\s+(?P<transform>[\w\s\.\-,\(\)]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:clean|format|standardize)\s+(?P<transform>[\w\s\.\-,\(\)]+?)(?:\s+and|\s+to|\s+from|\.|$)',
            ],
            'filters': [
                # Pattern: "where [condition]"
                r'where\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
                # Pattern: "with [condition]"
                r'with\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
                # Pattern: "only [condition]"
                r'only\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
                # Pattern: "for [condition]"
                r'for\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
            ],
            'schedules': [
                # Pattern: "daily", "hourly", "weekly", etc.
                r'(?:run\s+|execute\s+)?(?:daily|hourly|weekly|monthly|yearly)',
            ]
        }
    
    def parse_requirement(self, natural_language: str) -> Requirement:
        """
        Parse a natural language requirement and extract structured information.
        
        Args:
            natural_language: Natural language description of the requirement
            
        Returns:
            Requirement object with parsed information
        """
        # Initialize requirements with default values
        req = Requirement(
            requirement_type="data_extraction",
            source="",
            destination="",
            table_source="",
            table_destination="",
            columns=[],
            transformations=[],
            schedule="",
            filters=[],
            description=natural_language
        )
        
        # Clean and normalize the text
        text = self._normalize_text(natural_language)
        
        # Try to extract using database-specific patterns first
        for pattern in self.patterns['database_extraction']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                req.source = match.group('source_db').strip()
                req.destination = match.group('dest_db').strip()
                req.table_source = match.group('table_source').strip()
                req.table_destination = match.group('table_dest').strip()
                break
        
        # If no database-specific pattern matched, try simple extraction
        if not req.table_source or not req.table_destination:
            for pattern in self.patterns['simple_extraction']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    req.table_source = match.group('table_source').strip()
                    req.table_destination = match.group('table_dest').strip()
                    break
        
        # Extract source and destination systems
        for pattern in self.patterns['source_destination']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match and not req.source:
                req.source = match.group('source').strip()
                req.destination = match.group('destination').strip()
                break
        
        # Extract columns
        for pattern in self.patterns['columns']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cols_text = match.group('columns').strip()
                # Split by comma and clean up
                columns = [col.strip().rstrip('.,') for col in cols_text.split(',') if col.strip()]
                req.columns.extend(columns)
                break
        
        # Extract transformations
        for pattern in self.patterns['transformations']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            req.transformations.extend([m.strip().rstrip('.,') for m in matches])
        
        # Extract filters
        for pattern in self.patterns['filters']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            req.filters.extend([f.strip().rstrip('.,') for f in matches])
        
        # Extract schedule
        for pattern in self.patterns['schedules']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                req.schedule = match.group(0).strip()
                break
        
        # Determine requirement type based on content
        if any(word in text for word in ['transform', 'calculate', 'aggregate', 'join', 'convert', 'change', 'modify']):
            req.requirement_type = "data_transformation"
        elif any(word in text for word in ['execute', 'run', 'schedule', 'daily', 'hourly', 'monthly']):
            req.requirement_type = "control_flow"
        
        # Clean up any lingering punctuation
        req.source = req.source.rstrip('.,')
        req.destination = req.destination.rstrip('.,')
        req.table_source = req.table_source.rstrip('.,')
        req.table_destination = req.table_destination.rstrip('.,')
        
        return req
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize the input text to improve pattern matching.
        
        Args:
            text: Input text to normalize
            
        Returns:
            Normalized text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Expand common contractions and abbreviations
        expansions = {
            "don't": "do not",
            "doesn't": "does not",
            "didn't": "did not",
            "won't": "will not",
            "can't": "cannot",
            "shouldn't": "should not",
            "couldn't": "could not",
            "wouldn't": "would not",
            "isn't": "is not",
            "aren't": "are not",
            "wasn't": "was not",
            "weren't": "were not",
            "db": "database",
            "sql": "structured query language",
            "ssis": "sql server integration services"
        }
        
        for abbrev, expansion in expansions.items():
            text = text.replace(abbrev, expansion)
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def generate_ssis_components(self, requirement: Requirement) -> SSISPackage:
        """
        Generate SSIS components based on the parsed requirement.
        
        Args:
            requirement: The parsed requirement object
            
        Returns:
            SSISPackage with appropriate components
        """
        # Generate a meaningful package name
        pkg_name = f"PKG_{requirement.requirement_type.replace(' ', '_').title()}"
        if requirement.table_source:
            pkg_name += f"_From_{requirement.table_source.replace('.', '_').replace(' ', '')}"
        if requirement.table_destination:
            pkg_name += f"_To_{requirement.table_destination.replace('.', '_').replace(' ', '')}"
            
        package = SSISPackage(pkg_name)
        
        # Create source connection manager
        source_name = f"CONN_Source"
        if requirement.source:
            source_name = f"CONN_{requirement.source.replace(' ', '')}"
        
        source_conn_str = f"Data Source=localhost;Initial Catalog="
        if requirement.source:
            source_conn_str += requirement.source.replace(' ', '')
        else:
            source_conn_str += "SourceDB"
        
        source_conn = ConnectionManager(source_name, "OLEDB", source_conn_str + ";")
        package.add_connection_manager(source_conn)
        
        # Create destination connection manager
        dest_name = f"CONN_Destination"
        if requirement.destination:
            dest_name = f"CONN_{requirement.destination.replace(' ', '')}"
        
        dest_conn_str = f"Data Source=localhost;Initial Catalog="
        if requirement.destination:
            dest_conn_str += requirement.destination.replace(' ', '')
        else:
            dest_conn_str += "DestDB"
        
        dest_conn = ConnectionManager(dest_name, "OLEDB", dest_conn_str + ";")
        package.add_connection_manager(dest_conn)
        
        # Add parameters for filters and other dynamic values
        for i, filter_condition in enumerate(requirement.filters):
            param = Parameter(f"FilterParam{i+1}", "String")
            package.add_parameter(param)
        
        # Create data flow if both source and destination tables are specified
        if requirement.table_source and requirement.table_destination:
            data_flow = DataFlowTask("DF_MainDataFlow")
            
            # Create source component
            source_obj = OLEDBSource(f"SRC_{requirement.table_source.replace('.', '_').replace(' ', '')}")
            
            # Add columns to source (in a real implementation, we would get schema from source)
            if requirement.columns and requirement.columns != [""]:
                for col in requirement.columns:
                    # In a real implementation, we would determine the actual data type
                    source_obj.add_column(col, "8")  # Default to DT_STR
            else:
                # If no specific columns specified, add a generic column
                source_obj.add_column("AllColumns", "8")
            
            data_flow.add_component(source_obj)
            
            # Create destination component
            dest_obj = OLEDBDestination(f"DEST_{requirement.table_destination.replace('.', '_').replace(' ', '')}")
            data_flow.add_component(dest_obj)
            
            package.add_data_flow(data_flow)
        
        # Add SQL task if there are transformations or filters
        if requirement.filters or requirement.transformations:
            # Create a more complex SQL statement based on filters
            sql_conditions = " AND ".join(requirement.filters) if requirement.filters else "1=1"
            sql_task = SQLTask(
                "T_SQLValidation",
                f"SELECT * FROM [{requirement.table_source}] WHERE {sql_conditions}"
            )
            package.add_task(sql_task)
        
        # Add initial SQL task for logging or batch initialization
        if requirement.table_source or requirement.description:
            log_name = requirement.table_source if requirement.table_source else "BatchJob"
            sql_task = SQLTask(
                "T_InitializeBatch",
                f"INSERT INTO BatchLog (BatchName, StartTime) VALUES ('{log_name}', GETDATE());"
            )
            package.add_task(sql_task)
        
        return package


# Example usage and testing
if __name__ == "__main__":
    # Initialize the enhanced NLP interpreter
    interpreter = EnhancedNLPInterpreter()
    
    # Test with sample requirements
    test_requirements = [
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020.",
        "Get all records from Sales table in SourceDB to SalesHistory table in ArchiveDB, converting currency values and filtering for sales greater than 1000.",
        "Copy Product information from our Oracle system to the Product table in SQL Server, only for active products.",
        "Daily extract from Customer table to Customer_Staging table with ID, Name, Email, and Address columns where status is active.",
        "Transfer Orders table from ProductionDB to ReportingDB, aggregating order totals by customer and month."
    ]
    
    for i, req_text in enumerate(test_requirements):
        print(f"\n--- Test Case {i+1} ---")
        print(f"Original requirement: {req_text}")
        
        # Parse the requirement
        parsed_req = interpreter.parse_requirement(req_text)
        
        print(f"Parsed requirement type: {parsed_req.requirement_type}")
        print(f"Source: '{parsed_req.source}'")
        print(f"Destination: '{parsed_req.destination}'")
        print(f"Source table: '{parsed_req.table_source}'")
        print(f"Destination table: '{parsed_req.table_destination}'")
        print(f"Columns: {parsed_req.columns}")
        print(f"Filters: {parsed_req.filters}")
        print(f"Transformations: {parsed_req.transformations}")
        print(f"Schedule: {parsed_req.schedule}")
        
        # Generate the SSIS components
        package = interpreter.generate_ssis_components(parsed_req)
        
        # Save each generated package with a unique name
        filename = f"enhanced_generated_requirement_{i+1}.dtsx"
        with open(filename, "w") as f:
            f.write(package.generate_xml())
        
        print(f"Generated SSIS package saved as: {filename}")
    
    print(f"\n--- Summary ---")
    print("Enhanced NLP interpreter successfully processed all test requirements.")
    print("Generated packages demonstrate better parsing of database names, tables, columns, and filters.")