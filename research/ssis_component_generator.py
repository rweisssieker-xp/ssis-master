"""
SSIS Component Generator Framework
This module establishes the foundation for generating SSIS components based on requirements
using our KI tool.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from enum import Enum
import uuid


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
        return f"""<DTS:ConnectionManager DTS:ObjectUID="{{{self.uid}}}" DTS:CreationName="{self.connection_type}" DTS:ObjectName="{self.name}">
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
        return f"""<DTS:Task DTS:CreationName="{self.creation_name}" DTS:ObjectName="{self.name}" DTS:TaskType="{self.task_type}">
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
        return f"""<DTS:Task DTS:CreationName="{self.creation_name}" DTS:ObjectName="{self.name}" DTS:TaskType="{self.task_type}">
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
            components_xml += f"          {comp.generate_xml()}\n"
        
        return f"""<DTS:Pipeline DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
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
            columns_xml += f"""              <DTS:OutputColumn>
                <DTS:Name>{col['name']}</DTS:Name>
                <DTS:DataType>{col['type']}</DTS:DataType>
                {precision_tag}
              </DTS:OutputColumn>
"""
        
        return f"""<DTS:ComponentMetaData DTS:ComponentClassID="{self.source_type}" DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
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
        return f"""<DTS:ComponentMetaData DTS:ComponentClassID="{self.destination_type}" DTS:ObjectUID="{{{self.uid}}}" DTS:ObjectName="{self.name}">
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
        return f"""<DTS:Variable DTS:Namespace="User" DTS:DataType="{self.data_type}" DTS:ObjectName="{self.name}">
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
        return f"""<DTS:ParameterInfo ParameterName="{self.name}" DataType="{self.data_type}" DTS:Required="{self.required}" DTS:ReadOnly="{self.read_only}">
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
            connection_xml += f"        {cm.generate_xml()}\n"
        
        task_xml = ""
        for task in self.tasks:
            task_xml += f"        {task.generate_xml()}\n"
        
        data_flow_xml = ""
        for df in self.data_flows:
            data_flow_xml += f"        {df.generate_xml()}\n"
        
        variable_xml = ""
        for var in self.variables:
            variable_xml += f"        {var.generate_xml()}\n"
        
        parameter_xml = ""
        for param in self.parameters:
            parameter_xml += f"        {param.generate_xml()}\n"
        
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


# Example usage and testing
if __name__ == "__main__":
    # Create a sample package to test our component generation
    package = SSISPackage("SampleGeneratedPackage")
    
    # Add connection managers
    source_conn = ConnectionManager("SourceConnection", "OLEDB", "Data Source=localhost;Initial Catalog=SourceDB;")
    dest_conn = ConnectionManager("DestinationConnection", "OLEDB", "Data Source=localhost;Initial Catalog=DestDB;")
    package.add_connection_manager(source_conn)
    package.add_connection_manager(dest_conn)
    
    # Add parameters
    param1 = Parameter("BatchID", "Int32", required=True)
    package.add_parameter(param1)
    
    # Add a SQL task
    sql_task = SQLTask("InitializeBatch", "INSERT INTO BatchLog (BatchID, StartTime) VALUES (@[User::BatchID], GETDATE())")
    package.add_task(sql_task)
    
    # Add a data flow task with source and destination
    data_flow = DataFlowTask("MainDataFlow")
    
    # Add a source to the data flow
    source = OLEDBSource("Source-Products")
    source.add_column("ProductID", "4")  # 4 is DT_I4 (integer)
    source.add_column("ProductName", "8")  # 8 is DT_STR (string)
    source.add_column("Price", "5")  # 5 is DT_R8 (double)
    data_flow.add_component(source)
    
    # Add a destination to the data flow
    destination = OLEDBDestination("Destination-Products")
    data_flow.add_component(destination)
    
    package.add_data_flow(data_flow)
    
    # Generate the package XML
    package_xml = package.generate_xml()
    
    # Save to file
    with open("generated_sample_package.dtsx", "w") as f:
        f.write(package_xml)
    
    print("Sample SSIS package generated successfully!")
    print("Package saved as: generated_sample_package.dtsx")