"""
SSIS Templates Framework
This module provides templates for common SSIS patterns and workflows.
"""

import re
from typing import Dict, List, Any
from ssis_component_generator import (
    SSISPackage,
    ConnectionManager,
    SQLTask,
    DataFlowTask,
    OLEDBSource,
    OLEDBDestination,
    Parameter,
    Variable
)


class SSISTemplate:
    """Base class for SSIS templates"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def generate_package(self, **kwargs) -> SSISPackage:
        """Generate an SSIS package based on this template"""
        raise NotImplementedError("Subclasses must implement generate_package")


class ELTTemplate(SSISTemplate):
    """Template for Extract, Load, Transform (ELT) patterns"""
    
    def __init__(self):
        super().__init__(
            "ELT_Template", 
            "Extract data from source, load to staging, then transform in destination"
        )
    
    def generate_package(self, source_db: str = "SourceDB", dest_db: str = "DestDB", 
                         source_table: str = "SourceTable", staging_table: str = "StagingTable", 
                         dest_table: str = "DestTable") -> SSISPackage:
        package = SSISPackage(f"PKG_ELT_From_{source_table}_To_{dest_table}")
        
        # Connection managers
        source_conn = ConnectionManager(
            f"CONN_{source_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={source_db};"
        )
        staging_conn = ConnectionManager(
            f"CONN_Staging_{dest_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={dest_db};"
        )
        dest_conn = ConnectionManager(
            f"CONN_{dest_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={dest_db};"
        )
        
        package.add_connection_manager(source_conn)
        package.add_connection_manager(staging_conn)
        package.add_connection_manager(dest_conn)
        
        # Initial SQL task - truncate staging table
        truncate_task = SQLTask(
            "T_TruncateStaging",
            f"TRUNCATE TABLE [{staging_table}];"
        )
        package.add_task(truncate_task)
        
        # Data flow from source to staging
        df_to_staging = DataFlowTask("DF_SourceToStaging")
        source_component = OLEDBSource(f"SRC_{source_table}")
        source_component.add_column("AllColumns", "8")
        df_to_staging.add_component(source_component)
        
        staging_destination = OLEDBDestination(f"DEST_{staging_table}")
        df_to_staging.add_component(staging_destination)
        package.add_data_flow(df_to_staging)
        
        # Data flow from staging to destination with transformation
        df_to_dest = DataFlowTask("DF_StagingToDest")
        staging_source = OLEDBSource(f"SRC_{staging_table}")
        staging_source.add_column("AllColumns", "8")
        df_to_dest.add_component(staging_source)
        
        dest_component = OLEDBDestination(f"DEST_{dest_table}")
        df_to_dest.add_component(dest_component)
        package.add_data_flow(df_to_dest)
        
        # Final SQL task - update log
        log_task = SQLTask(
            "T_UpdateLog",
            f"INSERT INTO ProcessLog (ProcessName, Status, Timestamp) VALUES ('ELT_{source_table}_to_{dest_table}', 'Success', GETDATE());"
        )
        package.add_task(log_task)
        
        return package


class IncrementalLoadTemplate(SSISTemplate):
    """Template for incremental data loading with change tracking"""
    
    def __init__(self):
        super().__init__(
            "Incremental_Load_Template", 
            "Load only new or changed records since last load"
        )
    
    def generate_package(self, source_db: str = "SourceDB", dest_db: str = "DestDB", 
                         source_table: str = "SourceTable", dest_table: str = "DestTable",
                         timestamp_column: str = "LastModified") -> SSISPackage:
        package = SSISPackage(f"PKG_Incremental_{source_table}_To_{dest_table}")
        
        # Connection managers
        source_conn = ConnectionManager(
            f"CONN_{source_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={source_db};"
        )
        dest_conn = ConnectionManager(
            f"CONN_{dest_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={dest_db};"
        )
        
        package.add_connection_manager(source_conn)
        package.add_connection_manager(dest_conn)
        
        # Parameter to store last load timestamp
        timestamp_param = Parameter("LastLoadTimestamp", "String", required=False)
        package.add_parameter(timestamp_param)
        
        # SQL task to get the max timestamp from destination
        get_timestamp_task = SQLTask(
            "T_GetMaxTimestamp",
            f"SELECT ISNULL(MAX({timestamp_column}), '1900-01-01') AS MaxTimestamp FROM [{dest_table}];"
        )
        package.add_task(get_timestamp_task)
        
        # Data flow with incremental logic
        df_incremental = DataFlowTask("DF_IncrementalLoad")
        source_component = OLEDBSource(f"SRC_{source_table}")
        source_component.add_column("AllColumns", "8")
        df_incremental.add_component(source_component)
        
        dest_component = OLEDBDestination(f"DEST_{dest_table}")
        df_incremental.add_component(dest_component)
        package.add_data_flow(df_incremental)
        
        # Final SQL task to update control table
        update_control_task = SQLTask(
            "T_UpdateControlTable",
            f"UPDATE LoadControl SET LastLoadDate = GETDATE() WHERE TableName = '{dest_table}';"
        )
        package.add_task(update_control_task)
        
        return package


class DataWarehouseTemplate(SSISTemplate):
    """Template for Data Warehouse loading with dimensions and facts"""
    
    def __init__(self):
        super().__init__(
            "Data_Warehouse_Template", 
            "Load dimensional model with dimensions and fact tables"
        )
    
    def generate_package(self, source_db: str = "SourceDB", dw_db: str = "DataWarehouseDB", 
                         fact_table: str = "FactSales", dim_tables: List[str] = None) -> SSISPackage:
        if dim_tables is None:
            dim_tables = ["DimCustomer", "DimProduct", "DimDate"]
        
        package = SSISPackage(f"PKG_DW_Load_{fact_table}")
        
        # Connection managers
        source_conn = ConnectionManager(
            f"CONN_{source_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={source_db};"
        )
        dw_conn = ConnectionManager(
            f"CONN_{dw_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={dw_db};"
        )
        
        package.add_connection_manager(source_conn)
        package.add_connection_manager(dw_conn)
        
        # SQL tasks to process dimensions first (due to foreign key constraints)
        for dim_table in dim_tables:
            truncate_task = SQLTask(
                f"T_Truncate_{dim_table}",
                f"TRUNCATE TABLE [{dim_table}];"
            )
            package.add_task(truncate_task)
        
        # Data flow for each dimension
        for dim_table in dim_tables:
            df_dim = DataFlowTask(f"DF_Load_{dim_table}")
            source_component = OLEDBSource(f"SRC_{dim_table}")
            source_component.add_column("AllColumns", "8")
            df_dim.add_component(source_component)
            
            dest_component = OLEDBDestination(f"DEST_{dim_table}")
            df_dim.add_component(dest_component)
            package.add_data_flow(df_dim)
        
        # Data flow for fact table
        df_fact = DataFlowTask(f"DF_Load_{fact_table}")
        fact_source = OLEDBSource(f"SRC_{fact_table}")
        fact_source.add_column("AllColumns", "8")
        df_fact.add_component(fact_source)
        
        fact_dest = OLEDBDestination(f"DEST_{fact_table}")
        df_fact.add_component(fact_dest)
        package.add_data_flow(df_fact)
        
        # Final logging task
        log_task = SQLTask(
            "T_LogDWLoad",
            f"INSERT INTO DWLoadLog (ProcessName, LoadDate, Status) VALUES ('{fact_table}_Load', GETDATE(), 'Success');"
        )
        package.add_task(log_task)
        
        return package


class FileProcessingTemplate(SSISTemplate):
    """Template for processing flat files"""
    
    def __init__(self):
        super().__init__(
            "File_Processing_Template", 
            "Extract data from flat files and load to database"
        )
    
    def generate_package(self, file_path: str = "C:\\Data\\input.csv", 
                         dest_db: str = "DestDB", dest_table: str = "DestTable") -> SSISPackage:
        package = SSISPackage(f"PKG_File_Processing_{dest_table}")
        
        # Connection manager for destination
        dest_conn = ConnectionManager(
            f"CONN_{dest_db}", 
            "OLEDB", 
            f"Data Source=localhost;Initial Catalog={dest_db};"
        )
        package.add_connection_manager(dest_conn)
        
        # Variable to store file path
        file_var = Variable("FilePath", "String", file_path)
        package.add_variable(file_var)
        
        # SQL task to check if file exists (simplified)
        check_file_task = SQLTask(
            "T_CheckFileExists",
            f"IF EXISTS (SELECT 1 FROM sys.objects WHERE name = 'FileCheck') SELECT 'File exists';"
        )
        package.add_task(check_file_task)
        
        # Data flow for file processing
        df_file = DataFlowTask("DF_ProcessFile")
        # Note: In real implementation, you'd use a Flat File Source instead of OLEDBSource
        file_source = OLEDBSource(f"SRC_File_{dest_table}")
        file_source.add_column("AllColumns", "8")
        df_file.add_component(file_source)
        
        db_dest = OLEDBDestination(f"DEST_{dest_table}")
        df_file.add_component(db_dest)
        package.add_data_flow(df_file)
        
        # Final logging
        log_task = SQLTask(
            "T_LogFileProcessing",
            f"INSERT INTO FileProcessLog (FileName, ProcessDate, Status) VALUES ('{file_path}', GETDATE(), 'Success');"
        )
        package.add_task(log_task)
        
        return package


class TemplateManager:
    """Manages available SSIS templates"""
    
    def __init__(self):
        self.templates: Dict[str, SSISTemplate] = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load all available templates"""
        self.templates["elt"] = ELTTemplate()
        self.templates["incremental"] = IncrementalLoadTemplate()
        self.templates["datawarehouse"] = DataWarehouseTemplate()
        self.templates["fileprocessing"] = FileProcessingTemplate()
    
    def get_template(self, name: str) -> SSISTemplate:
        """Get a template by name"""
        return self.templates.get(name.lower())
    
    def list_templates(self) -> List[str]:
        """List all available template names"""
        return list(self.templates.keys())
    
    def generate_from_template(self, template_name: str, **kwargs) -> SSISPackage:
        """Generate an SSIS package using a named template"""
        template = self.get_template(template_name)
        if not template:
            raise ValueError(f"Template '{template_name}' not found")
        
        return template.generate_package(**kwargs)


# Example usage
if __name__ == "__main__":
    print("SSIS Templates Framework Demo")
    print("=" * 40)
    
    # Initialize template manager
    tm = TemplateManager()
    
    print(f"Available templates: {', '.join(tm.list_templates())}\n")
    
    # Example 1: Generate ELT package
    print("--- Example 1: ELT Template ---")
    elt_package = tm.generate_from_template(
        "elt",
        source_db="SalesDB",
        dest_db="ReportingDB",
        source_table="Orders",
        staging_table="StgOrders",
        dest_table="FactOrders"
    )
    
    # Save the generated package
    with open("template_elt_package.dtsx", "w") as f:
        f.write(elt_package.generate_xml())
    print(f"ELT package generated: {elt_package.package_name}")
    print(f"Saved as: template_elt_package.dtsx\n")
    
    # Example 2: Generate incremental load package
    print("--- Example 2: Incremental Load Template ---")
    inc_package = tm.generate_from_template(
        "incremental",
        source_db="SourceDB",
        dest_db="DestDB",
        source_table="Customers",
        dest_table="DimCustomers",
        timestamp_column="ModifiedDate"
    )
    
    # Save the generated package
    with open("template_incremental_package.dtsx", "w") as f:
        f.write(inc_package.generate_xml())
    print(f"Incremental package generated: {inc_package.package_name}")
    print(f"Saved as: template_incremental_package.dtsx\n")
    
    # Example 3: Generate Data Warehouse package
    print("--- Example 3: Data Warehouse Template ---")
    dw_package = tm.generate_from_template(
        "datawarehouse",
        source_db="OLTPDB",
        dw_db="DWDATABASE",
        fact_table="FactSales",
        dim_tables=["DimCustomer", "DimProduct", "DimTime"]
    )
    
    # Save the generated package
    with open("template_dw_package.dtsx", "w") as f:
        f.write(dw_package.generate_xml())
    print(f"Data Warehouse package generated: {dw_package.package_name}")
    print(f"Saved as: template_dw_package.dtsx\n")
    
    print("Templates framework successfully demonstrated!")
    print("Each template creates a complete SSIS package for common ETL patterns.")