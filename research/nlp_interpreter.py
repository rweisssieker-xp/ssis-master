"""
NLP Requirement Interpreter for SSIS Package Generation
This module handles the interpretation of natural language requirements 
and converts them into SSIS component specifications.
"""

import re
from typing import Dict, List, Tuple, Optional
from enum import Enum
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


class NLPInterpreter:
    """
    Natural Language Processing interpreter for SSIS requirements.
    Uses pattern matching and rule-based parsing to extract SSIS component specifications.
    """
    
    def __init__(self):
        # Define patterns to match different types of requirements
        self.patterns = {
            'extract': [
                r'extract.*?from\s+(?P<source>[\w\s-]+?)\s+(?:to|and).*?to\s+(?P<destination>[\w\s-]+)',
                r'get.*?from\s+(?P<source>[\w\s-]+)',
                r'pull.*?from\s+(?P<source>[\w\s-]+)',
                r'read.*?from\s+(?P<source>[\w\s-]+)',
                r'copy.*?from\s+(?P<source>[\w\s-]+?)\s+to\s+(?P<destination>[\w\s-]+)'
            ],
            'table_mapping': [
                r'from\s+(?P<table_source>[\w\._-]+)\s+to\s+(?P<table_destination>[\w\._-]+)',
                r'table\s+(?P<table_source>[\w\._-]+)\s*[,\.]?\s*to\s+(?P<table_destination>[\w\._-]+)',
                r'transfer\s+(?P<table_source>[\w\._-]+)\s+to\s+(?P<table_destination>[\w\._-]+)'
            ],
            'columns': [
                r'columns?\s+(?P<columns>[\w\s\.,_-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
                r'select\s+(?P<columns>[\w\s\.,_-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)',
                r'fields?\s+(?P<columns>[\w\s\.,_-]+?)(?:\s+from|\s+to|\s+where|\s+and|\s+on|\.|$)'
            ],
            'transformations': [
                r'convert\s+(?P<transform>[\w\s\.,-]+)',
                r'change\s+(?P<transform>[\w\s\.,-]+)',
                r'modify\s+(?P<transform>[\w\s\.,-]+)',
                r'calculate\s+(?P<transform>[\w\s\.,-]+)',
                r'aggregate\s+(?P<transform>[\w\s\.,-]+)',
                r'join\s+(?P<transform>[\w\s\.,-]+)',
                r'clean\s+(?P<transform>[\w\s\.,-]+)',
                r'format\s+(?P<transform>[\w\s\.,-]+)'
            ],
            'filters': [
                r'where\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
                r'with\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)',
                r'only\s+(?P<filter>[\w\s\.\'\"=<>!\-]+?)(?:\s+and|\s+or|\.|$)'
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
        
        # Convert to lowercase for easier matching
        text = natural_language.lower()
        
        # Match data extraction patterns
        for pattern in self.patterns['extract']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                req.source = match.group('source').strip()
                if 'destination' in match.groupdict():
                    req.destination = match.group('destination').strip()
                break
        
        # Match table mappings
        for pattern in self.patterns['table_mapping']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if 'table_source' in match.groupdict():
                    req.table_source = match.group('table_source').strip()
                if 'table_destination' in match.groupdict():
                    req.table_destination = match.group('table_destination').strip()
                break
        
        # Extract columns
        for pattern in self.patterns['columns']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                cols_text = match.group('columns').strip()
                # Split by comma and clean up
                columns = [col.strip() for col in cols_text.split(',') if col.strip()]
                req.columns.extend(columns)
                break
        
        # Extract transformations
        for pattern in self.patterns['transformations']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                transform = match.group('transform').strip()
                req.transformations.append(transform)
        
        # Extract filters
        for pattern in self.patterns['filters']:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                filter_condition = match.group('filter').strip()
                req.filters.append(filter_condition)
        
        # If no table names were found, try to infer them from the text
        if not req.table_source and not req.table_destination:
            # Look for patterns like "tableX to tableY"
            table_match = re.search(r'(\w+(?:\.\w+)?)\s+to\s+(\w+(?:\.\w+)?)', text)
            if table_match:
                req.table_source = table_match.group(1)
                req.table_destination = table_match.group(2)
        
        # Determine requirement type based on content
        if any(word in text for word in ['transform', 'calculate', 'aggregate', 'join']):
            req.requirement_type = "data_transformation"
        elif any(word in text for word in ['execute', 'run', 'schedule', 'daily', 'hourly', 'monthly']):
            req.requirement_type = "control_flow"
        
        return req
    
    def generate_ssis_components(self, requirement: Requirement) -> SSISPackage:
        """
        Generate SSIS components based on the parsed requirement.
        
        Args:
            requirement: The parsed requirement object
            
        Returns:
            SSISPackage with appropriate components
        """
        package = SSISPackage(f"Generated_{requirement.requirement_type.replace(' ', '_').title()}")
        
        # Create connection managers
        if requirement.source:
            source_conn = ConnectionManager(
                f"SourceConnection_{requirement.source.replace(' ', '')}",
                "OLEDB",
                f"Data Source={requirement.source};Initial Catalog=SourceDB;"
            )
            package.add_connection_manager(source_conn)
        
        if requirement.destination and requirement.destination != requirement.source:
            dest_conn = ConnectionManager(
                f"DestinationConnection_{requirement.destination.replace(' ', '')}",
                "OLEDB",
                f"Data Source={requirement.destination};Initial Catalog=DestDB;"
            )
            package.add_connection_manager(dest_conn)
        
        # Add parameters for filters
        for i, filter_condition in enumerate(requirement.filters):
            param = Parameter(f"FilterParam{i+1}", "String")
            package.add_parameter(param)
        
        # Create data flow if both source and destination tables are specified
        if requirement.table_source and requirement.table_destination:
            data_flow = DataFlowTask("MainDataFlow")
            
            # Create source component
            source_name = f"Source-{requirement.table_source.replace('.', '_').replace(' ', '')}"
            source = OLEDBSource(source_name)
            
            # Add columns to source (in a real implementation, we would get schema from source)
            if requirement.columns:
                for col in requirement.columns:
                    # In a real implementation, we would determine the actual data type
                    source.add_column(col, "8")  # Default to DT_STR
            else:
                # If no specific columns specified, add a generic column
                source.add_column("AllColumns", "8")
            
            data_flow.add_component(source)
            
            # Create destination component
            dest_name = f"Destination-{requirement.table_destination.replace('.', '_').replace(' ', '')}"
            destination = OLEDBDestination(dest_name)
            data_flow.add_component(destination)
            
            package.add_data_flow(data_flow)
        
        # Add SQL task if there are filters or specific SQL needs
        if requirement.filters:
            filter_sql = " AND ".join(requirement.filters)
            sql_task = SQLTask(
                "FilterValidation",
                f"SELECT * FROM [{requirement.table_source}] WHERE {filter_sql}"
            )
            package.add_task(sql_task)
        
        # Add initial SQL task for logging or batch initialization
        if requirement.table_source:
            sql_task = SQLTask(
                "InitializeBatch",
                f"INSERT INTO BatchLog (BatchName, StartTime) VALUES ('{requirement.table_source}', GETDATE())"
            )
            package.add_task(sql_task)
        
        return package


# Example usage and testing
if __name__ == "__main__":
    # Initialize the NLP interpreter
    interpreter = NLPInterpreter()
    
    # Test with sample requirements
    test_requirements = [
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020.",
        "Get all records from Sales table in SourceDB to SalesHistory table in ArchiveDB, converting currency values and filtering for sales greater than 1000.",
        "Copy Product information from our Oracle system to the Product table in SQL Server, only for active products."
    ]
    
    for i, req_text in enumerate(test_requirements):
        print(f"\n--- Test Case {i+1} ---")
        print(f"Original requirement: {req_text}")
        
        # Parse the requirement
        parsed_req = interpreter.parse_requirement(req_text)
        
        print(f"Parsed requirement type: {parsed_req.requirement_type}")
        print(f"Source: {parsed_req.source}")
        print(f"Destination: {parsed_req.destination}")
        print(f"Source table: {parsed_req.table_source}")
        print(f"Destination table: {parsed_req.table_destination}")
        print(f"Columns: {parsed_req.columns}")
        print(f"Filters: {parsed_req.filters}")
        print(f"Transformations: {parsed_req.transformations}")
        
        # Generate the SSIS components
        package = interpreter.generate_ssis_components(parsed_req)
        
        # Save each generated package with a unique name
        filename = f"generated_requirement_{i+1}.dtsx"
        with open(filename, "w") as f:
            f.write(package.generate_xml())
        
        print(f"Generated SSIS package saved as: {filename}")