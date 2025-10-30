"""
Refined Grammar-based NLP Requirement Interpreter for SSIS Package Generation
This module uses improved structured parsing patterns for SSIS requirements.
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


class RefinedNLPInterpreter:
    """
    Refined Grammar-based Natural Language Processing interpreter for SSIS requirements.
    Uses improved structured parsing patterns that better match common SSIS requirement formats.
    """
    
    def __init__(self):
        # Improved grammar patterns with better capturing groups
        self.grammar_patterns = [
            # Pattern: "Action from [DB].[Table] to [DB].[Table] [optional_details]"
            {
                'regex': r'(?P<action>\w+)\s+from\s+(?P<source_db>[\w]+)\.(?P<table_source>[\w]+)\s+to\s+(?P<dest_db>[\w]+)\.(?P<table_dest>[\w]+)(?P<details>.*)',
                'type': 'db_table_mapping'
            },
            # Pattern: "Action from [Table] to [Table] [optional_details]"
            {
                'regex': r'(?P<action>\w+)\s+from\s+(?P<table_source>[\w]+)\s+to\s+(?P<table_dest>[\w]+)(?P<details>.*)',
                'type': 'table_mapping'
            },
            # Pattern: "Action [columns] from [Table] to [Table] [optional_details]"
            {
                'regex': r'(?P<action>\w+)\s+(?:columns\s+)?(?P<columns>[\w\s,]+?)\s+from\s+(?P<table_source>[\w]+)\s+to\s+(?P<table_dest>[\w]+)(?P<details>.*)',
                'type': 'column_mapping'
            },
            # Pattern: "[Schedule] [action] from [Table] to [Table] [optional_details]"
            {
                'regex': r'(?P<schedule>\w+)\s+(?P<action>\w+)\s+from\s+(?P<table_source>[\w]+)\s+to\s+(?P<table_dest>[\w]+)(?P<details>.*)',
                'type': 'scheduled_table_mapping'
            }
        ]
        
        # Define keywords for different aspects
        self.keywords = {
            'actions': ['extract', 'get', 'pull', 'read', 'copy', 'transfer', 'move', 'export', 'import'],
            'transformations': ['convert', 'change', 'modify', 'transform', 'calculate', 'aggregate', 'join', 'clean', 'format', 'derive'],
            'filters': ['where', 'with', 'only', 'filter', 'condition', 'if'],
            'schedules': ['daily', 'hourly', 'weekly', 'monthly', 'yearly'],
            'column_indicators': ['columns', 'fields', 'select', 'include', 'with'],
            'db_indicators': ['database', 'db', 'system', 'server']
        }
    
    def parse_requirement(self, natural_language: str) -> Requirement:
        """
        Parse a natural language requirement using refined grammar-based approach.
        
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
        
        # Normalize the text
        text = self._normalize_text(natural_language)
        
        # Try each grammar pattern
        matched = False
        for pattern_info in self.grammar_patterns:
            match = re.search(pattern_info['regex'], text, re.IGNORECASE)
            if match:
                matched = True
                groups = match.groupdict()
                
                # Extract basic elements
                if 'action' in groups:
                    action = groups['action'].lower()
                    req.requirement_type = "data_extraction" 
                    if any(trans in text for trans in self.keywords['transformations']):
                        req.requirement_type = "data_transformation"
                    elif any(sched in text for sched in self.keywords['schedules']):
                        req.requirement_type = "control_flow"
                
                if 'table_source' in groups:
                    req.table_source = groups['table_source']
                
                if 'table_dest' in groups:
                    req.table_destination = groups['table_dest']
                
                if 'source_db' in groups:
                    req.source = groups['source_db']
                
                if 'dest_db' in groups:
                    req.destination = groups['dest_db']
                
                if 'schedule' in groups:
                    req.schedule = groups['schedule']
                
                # Process details section for columns, filters, and transformations
                if 'details' in groups:
                    self._extract_details(groups['details'], req)
                
                break
        
        # If no pattern matched, use improved fallback parsing
        if not matched:
            self._improved_fallback_parse(text, req)
        
        return req
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize the input text to improve parsing.
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra punctuation that might interfere with parsing
        text = re.sub(r'[,.]+', ' ', text)  # Replace commas and periods with spaces
        text = re.sub(r'\s+', ' ', text).strip()  # Normalize whitespace
        
        return text
    
    def _extract_details(self, details: str, req: Requirement) -> None:
        """
        Extract additional details like filters and transformations from the details section.
        """
        # First check for columns after column indicators
        for col_indicator in self.keywords['column_indicators']:
            col_match = re.search(rf'{col_indicator}\s+(.*?)(?:\s+from|\s+to|\s+where|\s+and|$)', details, re.IGNORECASE)
            if col_match:
                cols = [col.strip() for col in col_match.group(1).split(',') if col.strip()]
                req.columns = cols
                break
        
        # Look for transformations (phrases following transformation keywords)
        for i, word in enumerate(details.split()):
            if word in self.keywords['transformations']:
                # Get the full transformation description
                transform_phrase = ' '.join(details.split()[i:i+3])  # Take up to 3 words
                req.transformations.append(transform_phrase)
        
        # Look for filters (phrases after filter keywords)
        for i, word in enumerate(details.split()):
            if word in self.keywords['filters']:
                # Get the filter condition following the keyword
                filter_condition = ' '.join(details.split()[i+1:])
                if filter_condition.strip():
                    req.filters.append(filter_condition.strip())
    
    def _improved_fallback_parse(self, text: str, req: Requirement) -> None:
        """
        Improved fallback parsing method when grammar patterns don't match.
        """
        # Look for "from" and "to" keywords to identify source/dest tables
        words = text.split()
        from_idx = -1
        to_idx = -1
        
        for i, word in enumerate(words):
            if word == 'from':
                from_idx = i
            elif word == 'to':
                to_idx = i
        
        if from_idx != -1 and to_idx != -1 and from_idx < to_idx:
            # Extract source table (word after 'from')
            if from_idx + 1 < len(words):
                # Check if it's in DB.Table format
                if '.' in words[from_idx + 1]:
                    parts = words[from_idx + 1].split('.')
                    if len(parts) == 2:
                        req.source = parts[0]
                        req.table_source = parts[1]
                else:
                    req.table_source = words[from_idx + 1]
            
            # Extract destination table (word after 'to')
            if to_idx + 1 < len(words):
                # Check if it's in DB.Table format
                if '.' in words[to_idx + 1]:
                    parts = words[to_idx + 1].split('.')
                    if len(parts) == 2:
                        req.destination = parts[0]
                        req.table_destination = parts[1]
                else:
                    req.table_destination = words[to_idx + 1]
        
        # Look for schedule
        for word in words:
            if word in self.keywords['schedules']:
                req.schedule = word
                req.requirement_type = "control_flow"
                break
        
        # Look for transformations
        for word in words:
            if word in self.keywords['transformations']:
                req.transformations.append(word)
                req.requirement_type = "data_transformation"
        
        # Look for filters
        for i, word in enumerate(words):
            if word in self.keywords['filters'] and i + 1 < len(words):
                filter_phrase = ' '.join(words[i+1:])
                req.filters.append(filter_phrase)
                break
        
        # Look for columns after column indicators
        for i, word in enumerate(words):
            if word in self.keywords['column_indicators'] and i + 1 < len(words):
                # Get columns until next significant keyword
                j = i + 1
                cols = []
                while j < len(words) and words[j] not in ['from', 'to', 'where', 'and']:
                    if words[j] not in [',', 'and'] and words[j].isalpha():
                        cols.append(words[j])
                    j += 1
                if cols:
                    req.columns = cols
                break
    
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
        if requirement.source and requirement.source.lower() != "unknown":
            # Clean up the source name for use in identifiers
            clean_source = re.sub(r'[^a-zA-Z0-9_]', '', requirement.source.replace(' ', '_'))
            source_name = f"CONN_{clean_source}" if clean_source else "CONN_Source"
        
        source_conn_str = f"Data Source=localhost;Initial Catalog="
        if requirement.source and requirement.source.lower() != "unknown":
            clean_source = re.sub(r'[^a-zA-Z0-9_]', '', requirement.source.replace(' ', ''))
            source_conn_str += clean_source if clean_source else "SourceDB"
        else:
            source_conn_str += "SourceDB"
        
        source_conn = ConnectionManager(source_name, "OLEDB", source_conn_str + ";")
        package.add_connection_manager(source_conn)
        
        # Create destination connection manager
        dest_name = f"CONN_Destination"
        if requirement.destination and requirement.destination.lower() != "unknown":
            # Clean up the destination name for use in identifiers
            clean_dest = re.sub(r'[^a-zA-Z0-9_]', '', requirement.destination.replace(' ', '_'))
            dest_name = f"CONN_{clean_dest}" if clean_dest else "CONN_Destination"
        
        dest_conn_str = f"Data Source=localhost;Initial Catalog="
        if requirement.destination and requirement.destination.lower() != "unknown":
            clean_dest = re.sub(r'[^a-zA-Z0-9_]', '', requirement.destination.replace(' ', ''))
            dest_conn_str += clean_dest if clean_dest else "DestDB"
        else:
            dest_conn_str += "DestDB"
        
        dest_conn = ConnectionManager(dest_name, "OLEDB", dest_conn_str + ";")
        package.add_connection_manager(dest_conn)
        
        # Add parameters for filters and other dynamic values
        for i, filter_condition in enumerate(requirement.filters):
            param_name = f"FilterParam{i+1}"
            param = Parameter(param_name, "String")
            package.add_parameter(param)
        
        # Create data flow if both source and destination tables are specified
        if requirement.table_source and requirement.table_source.lower() != "unknown" and \
           requirement.table_destination and requirement.table_destination.lower() != "unknown":
            data_flow = DataFlowTask("DF_MainDataFlow")
            
            # Create source component
            clean_source_table = re.sub(r'[^a-zA-Z0-9_]', '', requirement.table_source.replace('.', '_').replace(' ', ''))
            source_obj = OLEDBSource(f"SRC_{clean_source_table}")
            
            # Add columns to source (in a real implementation, we would get schema from source)
            if requirement.columns and any(col.strip() for col in requirement.columns):
                for col in requirement.columns:
                    clean_col = col.strip()
                    if clean_col:  # Only add non-empty columns
                        # In a real implementation, we would determine the actual data type
                        source_obj.add_column(clean_col, "8")  # Default to DT_STR
            else:
                # If no specific columns specified, add a generic column
                source_obj.add_column("AllColumns", "8")
            
            data_flow.add_component(source_obj)
            
            # Create destination component
            clean_dest_table = re.sub(r'[^a-zA-Z0-9_]', '', requirement.table_destination.replace('.', '_').replace(' ', ''))
            dest_obj = OLEDBDestination(f"DEST_{clean_dest_table}")
            data_flow.add_component(dest_obj)
            
            package.add_data_flow(data_flow)
        
        # Add SQL task if there are transformations or filters
        if requirement.filters or requirement.transformations:
            # Create a more complex SQL statement based on filters
            sql_conditions = " AND ".join(requirement.filters) if requirement.filters else "1=1"
            sql_stmt = f"SELECT * FROM [{requirement.table_source or 'UnknownTable'}] WHERE {sql_conditions}"
            
            # Add transformations to the SQL if applicable
            for transform in requirement.transformations:
                if 'calculate' in transform.lower() or 'aggregate' in transform.lower():
                    # This is a simplified example - in practice, transformations would be more complex
                    sql_stmt = f"-- Transformations: {transform}\n" + sql_stmt
            
            sql_task = SQLTask("T_SQLPreprocessing", sql_stmt)
            package.add_task(sql_task)
        
        # Add initial SQL task for logging or batch initialization
        log_name = requirement.table_source if requirement.table_source and requirement.table_source.lower() != "unknown" else "BatchJob"
        sql_task = SQLTask(
            "T_InitializeBatch",
            f"INSERT INTO BatchLog (BatchName, StartTime) VALUES ('{log_name}', GETDATE());"
        )
        package.add_task(sql_task)
        
        # Add final SQL task to log completion if needed
        sql_task_complete = SQLTask(
            "T_CompleteBatch",
            f"UPDATE BatchLog SET EndTime = GETDATE(), Status = 'Success' WHERE BatchName = '{log_name}' AND EndTime IS NULL;"
        )
        package.add_task(sql_task_complete)
        
        return package


# Example usage and testing
if __name__ == "__main__":
    # Initialize the refined NLP interpreter
    interpreter = RefinedNLPInterpreter()
    
    # Test with sample requirements that follow common patterns
    test_requirements = [
        "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
        "Transfer Orders from Orders to OrdersHistory with ID, Name, Amount columns",
        "Daily extract from Customer to CustomerStaging where status is active",
        "Copy Product from Source to Target converting prices and filtering for active items",
        "Get all data from Sales to SalesReport including ProductID, SaleDate, Amount columns",
        "Move Employee from SourceTable to DestTable monthly"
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
        filename = f"refined_requirement_{i+1}.dtsx"
        with open(filename, "w") as f:
            f.write(package.generate_xml())
        
        print(f"Generated SSIS package saved as: {filename}")
    
    print(f"\n--- Summary ---")
    print("Refined grammar-based NLP interpreter processed requirements with improved accuracy.")
    
    # Test with original complex requirements
    print(f"\n--- Testing with Original Complex Requirements ---")
    original_requirements = [
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020.",
        "Get all records from Sales table in SourceDB to SalesHistory table in ArchiveDB, converting currency values and filtering for sales greater than 1000.",
        "Copy Product information from our Oracle system to the Product table in SQL Server, only for active products.",
    ]
    
    for i, req_text in enumerate(original_requirements):
        print(f"\n--- Original Requirement Test {i+1} ---")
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