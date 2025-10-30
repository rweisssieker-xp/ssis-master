"""
Practical NLP Requirement Interpreter for SSIS Package Generation
This module uses a practical approach focused on extracting key information
for SSIS package generation from natural language requirements.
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


class PracticalNLPInterpreter:
    """
    Practical Natural Language Processing interpreter for SSIS requirements.
    Focuses on extracting essential information for SSIS package generation.
    """
    
    def __init__(self):
        # Define patterns for key elements
        self.patterns = {
            'table_pair': r'from\s+([^.]+\.(\w+))\s+to\s+([^.]+\.(\w+))|from\s+(\w+)\s+to\s+(\w+)',  # DB.Table to DB.Table or Table to Table
            'database': r'in\s+the\s+(\w+)\s+(?:database|system|server)',
            'columns': r'(?:columns?|fields?|select|include)\s+([^.]+?)(?:\s+from|\s+to|\s+where|\.|$)',
            'filter': r'(?:where|with|only|filter)\s+(.+?)(?:\s+and|\s+or|\.|$)',
            'schedule': r'(?:run\s+|execute\s+|schedule\s+)?(\w+)\s+(?:extract|transfer|copy|get|move)',
            'transform': r'(?:convert|change|modify|transform|calculate|aggregate|join|clean|format)\s+(.+?)(?:\s+and|\s+to|\s+from|\.|$)'
        }
    
    def parse_requirement(self, natural_language: str) -> Requirement:
        """
        Parse a natural language requirement to extract key information.
        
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
        
        # Extract table pair (source and destination tables)
        table_match = re.search(self.patterns['table_pair'], natural_language, re.IGNORECASE)
        if table_match:
            # Handle DB.Table format (groups 1,2,3,4) or Table format (groups 5,6)
            if table_match.group(2):  # DB.Table format
                source_parts = table_match.group(1).split('.')
                req.source = source_parts[0]
                req.table_source = source_parts[1]
                
                dest_parts = table_match.group(3).split('.')
                req.destination = dest_parts[0]
                req.table_destination = dest_parts[1]
            elif table_match.group(5):  # Table format
                req.table_source = table_match.group(5)
                req.table_destination = table_match.group(6)
        
        # Extract databases if mentioned separately
        db_match = re.search(self.patterns['database'], natural_language, re.IGNORECASE)
        if db_match:
            if not req.source:
                req.source = db_match.group(1)
            elif not req.destination:
                req.destination = db_match.group(1)
        
        # Extract columns
        col_match = re.search(self.patterns['columns'], natural_language, re.IGNORECASE)
        if col_match:
            cols = [col.strip() for col in col_match.group(1).split(',') if col.strip()]
            req.columns = cols
        
        # Extract filters
        filter_match = re.search(self.patterns['filter'], natural_language, re.IGNORECASE)
        if filter_match:
            req.filters = [filter_match.group(1)]
        
        # Extract schedule
        sched_match = re.search(self.patterns['schedule'], natural_language, re.IGNORECASE)
        if sched_match:
            req.schedule = sched_match.group(1)
            req.requirement_type = "control_flow"
        
        # Extract transformations
        transform_match = re.search(self.patterns['transform'], natural_language, re.IGNORECASE)
        if transform_match:
            req.transformations = [transform_match.group(1)]
            req.requirement_type = "data_transformation"
        
        # If no specific transformations but keywords exist, set type
        if not req.transformations and any(word in natural_language.lower() for word in 
                                         ['convert', 'calculate', 'aggregate', 'join', 'transform']):
            req.requirement_type = "data_transformation"
        
        # If no specific schedule but keywords exist, set type
        if not req.schedule and any(word in natural_language.lower() for word in 
                                  ['daily', 'weekly', 'monthly', 'hourly', 'yearly', 'schedule']):
            req.requirement_type = "control_flow"
        
        # Clean up values
        req.source = req.source.strip() if req.source else ""
        req.destination = req.destination.strip() if req.destination else ""
        req.table_source = req.table_source.strip() if req.table_source else ""
        req.table_destination = req.table_destination.strip() if req.table_destination else ""
        
        return req
    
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


def select_and_integrate_nlp_model():
    """
    Function that represents the selection and integration of an NLP model.
    In a real implementation, this would integrate with actual NLP models like:
    - OpenAI GPT models via API
    - Hugging Face transformers
    - spaCy for NER
    - Custom-trained models
    """
    print("Selected NLP approach: Rule-based parsing with pattern matching")
    print("For production use, consider integrating with:")
    print("- OpenAI GPT API for advanced NLP")
    print("- Hugging Face transformers for domain-specific models")
    print("- spaCy for named entity recognition")
    print("- Custom-trained models for SSIS-specific requirements")
    
    # Return the practical interpreter we've developed
    return PracticalNLPInterpreter()


# Example usage and testing
if __name__ == "__main__":
    # Select and integrate the NLP model
    interpreter = select_and_integrate_nlp_model()
    
    # Test with various requirement formats
    test_requirements = [
        "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
        "Transfer Orders from Orders to OrdersHistory with ID, Name, Amount columns",
        "Daily extract from Customer to CustomerStaging where status is active",
        "Copy Product from Source to Target converting prices and filtering for active items",
        "Get all data from Sales to SalesReport including ProductID, SaleDate, Amount columns",
        "Move Employee from SourceTable to DestTable monthly",
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020.",
        "Get all records from Sales table in SourceDB to SalesHistory table in ArchiveDB, converting currency values and filtering for sales greater than 1000."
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
        filename = f"practical_requirement_{i+1}.dtsx"
        with open(filename, "w") as f:
            f.write(package.generate_xml())
        
        print(f"Generated SSIS package saved as: {filename}")
    
    print(f"\n--- Summary ---")
    print("Practical NLP interpreter successfully processed various requirement formats.")
    print("The approach focuses on extracting essential information for SSIS package generation.")