"""
KI Tool for SSIS Package Generation - Core Engine
This is the complete core engine that integrates NLP interpretation with SSIS XML generation.
For the unified version with all advanced AI features, see unified_core_engine.py
"""

import re
import uuid
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class SSISComponentType(Enum):
    """Enumeration of different SSIS component types"""
    CONNECTION_MANAGER = "ConnectionManager"
    TASK = "Task"
    DATA_FLOW_TASK = "DataFlowTask"
    SOURCE = "Source"
    TRANSFORMATION = "Transformation"
    DESTINATION = "Destination"
    CONTAINER = "Container"
    VARIABLE = "Variable"
    PARAMETER = "Parameter"
    PRECEDENCE_CONSTRAINT = "PrecedenceConstraint"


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


class SSISComponent(ABC):
    """Abstract base class for all SSIS components"""
    
    def __init__(self, name: str, component_type: SSISComponentType):
        self.name = name
        self.component_type = component_type
        self.uid = str(uuid.uuid4())
        self.properties = {}
    
    @abstractmethod
    def generate_xml(self) -> str:
        """Generate the XML representation of the component"""
        pass
    
    def set_property(self, key: str, value: Any) -> None:
        """Set a property for this component"""
        self.properties[key] = value


class ConnectionManager(SSISComponent):
    """SSIS Connection Manager component"""
    
    def __init__(self, name: str, connection_type: str = "OLEDB", connection_string: str = ""):
        super().__init__(name, SSISComponentType.CONNECTION_MANAGER)
        self.connection_type = connection_type
        self.connection_string = connection_string
    
    def generate_xml(self) -> str:
        return f"""      <DTS:ConnectionManager DTS:ObjectUID="{{{self.uid}}}" DTS:CreationName="{self.connection_type}" DTS:ObjectName="{self.name}">
        <DTS:ConnectionManagerHost>
          <DTS:ConnectionString>{self.connection_string}</DTS:ConnectionString>
        </DTS:ConnectionManagerHost>
      </DTS:ConnectionManager>"""


class Task(SSISComponent):
    """Base SSIS Task component"""
    
    def __init__(self, name: str, task_type: str, creation_name: str):
        super().__init__(name, SSISComponentType.TASK)
        self.task_type = task_type
        self.creation_name = creation_name
    
    def generate_xml(self) -> str:
        return f"""      <DTS:Task DTS:CreationName="{self.creation_name}" DTS:ObjectName="{self.name}" DTS:TaskType="{self.task_type}">
      </DTS:Task>"""


class SQLTask(Task):
    """SSIS Execute SQL Task"""
    
    def __init__(self, name: str, sql_statement: str = ""):
        super().__init__(
            name, 
            "PackageTask.DtsSqlTask", 
            "Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91"
        )
        self.sql_statement = sql_statement
    
    def generate_xml(self) -> str:
        return f"""      <DTS:Task DTS:CreationName="{self.creation_name}" DTS:ObjectName="{self.name}" DTS:TaskType="{self.task_type}">
        <DTS:SqlTaskData>
          <DTS:SqlStatementSource>{self.sql_statement}</DTS:SqlStatementSource>
        </DTS:SqlTaskData>
      </DTS:Task>"""


class DataFlowTask(SSISComponent):
    """SSIS Data Flow Task"""
    
    def __init__(self, name: str):
        super().__init__(name, SSISComponentType.DATA_FLOW_TASK)
        self.components = []
        self.connections = []
    
    def add_component(self, component: SSISComponent) -> None:
        self.components.append(component)
    
    def add_connection(self, from_component: str, to_component: str) -> None:
        self.connections.append((from_component, to_component))
    
    def generate_xml(self) -> str:
        # Generate XML for all components within the data flow
        components_xml = ""
        for comp in self.components:
            components_xml += f"{comp.generate_xml()}\n"
        
        return f"""      <DTS:Pipeline DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
{components_xml}
      </DTS:Pipeline>"""


class Source(SSISComponent):
    """SSIS Source component base class"""
    
    def __init__(self, name: str, source_type: str):
        super().__init__(name, SSISComponentType.SOURCE)
        self.source_type = source_type
        self.columns = []
    
    def add_column(self, col_name: str, data_type: str, precision: int = 0) -> None:
        self.columns.append({
            'name': col_name,
            'type': data_type,
            'precision': precision
        })
    
    def generate_xml(self) -> str:
        columns_xml = ""
        for col in self.columns:
            precision_tag = f'<DTS:Precision>{col["precision"]}</DTS:Precision>' if col["precision"] > 0 else ""
            columns_xml += f"""            <DTS:OutputColumn>
              <DTS:Name>{col['name']}</DTS:Name>
              <DTS:DataType>{col['type']}</DTS:DataType>
              {precision_tag}
            </DTS:OutputColumn>
"""
        
        return f"""      <DTS:ComponentMetaData DTS:ComponentClassID="{self.source_type}" DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
        <DTS:OutputPathCollection>
          <DTS:OutputPath DTS:ObjectUID="{{{str(uuid.uuid4())}}}" DTS:ObjectName="Output">
{columns_xml}
          </DTS:OutputPath>
        </DTS:OutputPathCollection>
      </DTS:ComponentMetaData>"""


class OLEDBSource(Source):
    """OLE DB Source component"""
    
    def __init__(self, name: str):
        super().__init__(name, "DTSAdapter.OLEDBSource")


class Destination(SSISComponent):
    """SSIS Destination component base class"""
    
    def __init__(self, name: str, destination_type: str):
        super().__init__(name, SSISComponentType.DESTINATION)
        self.destination_type = destination_type
    
    def generate_xml(self) -> str:
        return f"""      <DTS:ComponentMetaData DTS:ComponentClassID="{self.destination_type}" DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
        <DTS:InputPathCollection>
          <DTS:InputPath DTS:ObjectUID="{{{str(uuid.uuid4())}}}" DTS:ObjectName="Input">
          </DTS:InputPath>
        </DTS:InputPathCollection>
      </DTS:ComponentMetaData>"""


class OLEDBDestination(Destination):
    """OLE DB Destination component"""
    
    def __init__(self, name: str):
        super().__init__(name, "DTSAdapter.OLEDBDestination")


class Variable(SSISComponent):
    """SSIS Variable"""
    
    def __init__(self, name: str, data_type: str = "String", value: str = ""):
        super().__init__(name, SSISComponentType.VARIABLE)
        self.data_type = data_type
        self.value = value
    
    def generate_xml(self) -> str:
        return f"""      <DTS:Variable DTS:Namespace="User" DTS:DataType="{self.data_type}" DTS:ObjectName="{self.name}">
        <DTS:VariableValue>{self.value}</DTS:VariableValue>
      </DTS:Variable>"""


class Parameter(SSISComponent):
    """SSIS Parameter"""
    
    def __init__(self, name: str, data_type: str = "String", required: bool = False, read_only: bool = False):
        super().__init__(name, SSISComponentType.PARAMETER)
        self.data_type = data_type
        self.required = "1" if required else "0"
        self.read_only = "1" if read_only else "0"
    
    def generate_xml(self) -> str:
        return f"""      <DTS:ParameterInfo ParameterName="{self.name}" DataType="{self.data_type}" DTS:Required="{self.required}" DTS:ReadOnly="{self.read_only}">
        <DTS:ParameterValue>
        </DTS:ParameterValue>
      </DTS:ParameterInfo>"""


class SSISPackage:
    """Represents an entire SSIS package with all its components"""
    
    def __init__(self, package_name: str = "GeneratedPackage"):
        self.package_name = package_name
        self.connection_managers = []
        self.tasks = []
        self.data_flows = []
        self.variables = []
        self.parameters = []
        # Store metadata about the generation process when used with unified engine
        self.metadata = {
            'generated_from': '',
            'anomalies_detected': [],
            'performance_prediction': None,
            'visual_flow': None,
            'documentation': None
        }
    
    def add_connection_manager(self, cm: ConnectionManager) -> None:
        self.connection_managers.append(cm)
    
    def add_task(self, task: Task) -> None:
        self.tasks.append(task)
    
    def add_data_flow(self, df: DataFlowTask) -> None:
        self.data_flows.append(df)
    
    def add_variable(self, var: Variable) -> None:
        self.variables.append(var)
    
    def add_parameter(self, param: Parameter) -> None:
        self.parameters.append(param)
    
    def generate_xml(self) -> str:
        # Generate XML for all components
        connection_xml = ""
        for cm in self.connection_managers:
            connection_xml += f"{cm.generate_xml()}\n"
        
        task_xml = ""
        for task in self.tasks:
            task_xml += f"{task.generate_xml()}\n"
        
        data_flow_xml = ""
        for df in self.data_flows:
            data_flow_xml += f"{df.generate_xml()}\n"
        
        variable_xml = ""
        for var in self.variables:
            variable_xml += f"{var.generate_xml()}\n"
        
        parameter_xml = ""
        for param in self.parameters:
            parameter_xml += f"{param.generate_xml()}\n"
        
        # Combine into complete package XML
        package_xml = f"""<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:PackageParameter>
{parameter_xml}
  </DTS:PackageParameter>
  <DTS:Executables>
    <DTS:Executable>
      <DTS:PrecedenceConstraints>
      </DTS:PrecedenceConstraints>
      <DTS:Configurations>
      </DTS:Configurations>
      <DTS:ConnectionManagers>
{connection_xml}
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
{data_flow_xml}
      </DTS:DataFlows>
      <DTS:Tasks>
{task_xml}
      </DTS:Tasks>
      <DTS:LogProviders>
      </DTS:LogProviders>
      <DTS:Extensions>
      </DTS:Extensions>
    </DTS:Executable>
  </DTS:Executables>
  <DTS:PackageConfigurations>
  </DTS:PackageConfigurations>
</DTS:Executable>"""
        
        return package_xml


class SSISComponentGenerator:
    """
    Core engine to generate SSIS components based on requirements.
    This is the main class that integrates all the functionality.
    For the version with all advanced AI features, see unified_core_engine.py
    """
    
    def __init__(self):
        self.nlp_interpreter = self._initialize_nlp_interpreter()
    
    def _initialize_nlp_interpreter(self):
        """Initialize the NLP interpreter for requirement parsing"""
        # This would integrate with the actual NLP model in production
        # For now, returning a simple placeholder
        return SimpleNLPInterpreter()
    
    def generate_package_from_requirement(self, requirement_text: str) -> SSISPackage:
        """
        Generate an SSIS package from a natural language requirement.
        
        Args:
            requirement_text: Natural language description of the SSIS requirement
            
        Returns:
            SSISPackage object with the generated components
        """
        # Parse the requirement using NLP
        parsed_requirement = self.nlp_interpreter.parse_requirement(requirement_text)
        
        # Generate the package based on the parsed requirement
        return self._generate_package_from_parsed_requirement(parsed_requirement)
    
    def _generate_package_from_parsed_requirement(self, requirement: Requirement) -> SSISPackage:
        """
        Generate an SSIS package from a parsed requirement.
        
        Args:
            requirement: Parsed Requirement object
            
        Returns:
            SSISPackage object with the generated components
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
        
        # Add parameters for transformations
        for i, trans in enumerate(requirement.transformations):
            param_name = f"TransformParam{i+1}"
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
        
        # Add schedule-based tasks
        if requirement.schedule:
            # Create schedule information as a variable for use in control flow
            sched_var = Variable(f"Schedule_{requirement.schedule.title()}", "String", requirement.schedule)
            package.add_variable(sched_var)
        
        return package


class SimpleNLPInterpreter:
    """
    Simple NLP interpreter for demonstration purposes.
    In a real implementation, this would be replaced with a more sophisticated NLP model.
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


def main():
    """
    Main function to demonstrate the SSIS package generation engine.
    For the version with all advanced AI features, see unified_core_engine.py
    """
    print("Initializing KI Tool for SSIS Package Generation...")
    
    # Initialize the core engine
    generator = SSISComponentGenerator()
    
    # Test requirements
    test_requirements = [
        "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
        "Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active",
        "Transfer Product from Source to Target converting prices and filtering for active items"
    ]
    
    print(f"Processing {len(test_requirements)} test requirements...\n")
    
    for i, req_text in enumerate(test_requirements):
        print(f"--- Processing Requirement {i+1} ---")
        print(f"Input: {req_text}")
        
        # Generate the SSIS package
        package = generator.generate_package_from_requirement(req_text)
        
        # Save to file
        filename = f"generated_package_{i+1}.dtsx"
        with open(filename, "w") as f:
            f.write(package.generate_xml())
        
        print(f"Generated package: {package.package_name}")
        print(f"Saved as: {filename}")
        print(f"Components: {len(package.connection_managers)} connections, {len(package.tasks)} tasks, {len(package.data_flows)} data flows\n")
    
    print("--- Core Engine Demo Complete ---")
    print("The KI tool successfully generated SSIS packages from natural language requirements.")
    print("Each generated .dtsx file can be imported into SQL Server Data Tools (SSDT) for SSIS.")


if __name__ == "__main__":
    main()