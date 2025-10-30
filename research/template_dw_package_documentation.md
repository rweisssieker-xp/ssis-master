# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:21

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_OLTPDB
- **Type:** OLEDB
- **Description:** No description

### CONN_DWDATABASE
- **Type:** OLEDB
- **Description:** No description

## Tasks

### T_Truncate_DimCustomer
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** TRUNCATE TABLE [DimCustomer];
- **Description:** No description

### T_Truncate_DimProduct
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** TRUNCATE TABLE [DimProduct];
- **Description:** No description

### T_Truncate_DimTime
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** TRUNCATE TABLE [DimTime];
- **Description:** No description

### T_LogDWLoad
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO DWLoadLog (ProcessName, LoadDate, Status) VALUES ('FactSales_Load', GETDATE(), 'Success'...
- **Description:** No description

## Data Flows

### DF_Load_DimCustomer
- **UID:** {842dfeac-4ae8-463a-8e4c-b2d255f40281}
- **Components:** 2
  - **Component:** SRC_DimCustomer
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_DimCustomer
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

### DF_Load_DimProduct
- **UID:** {323da754-ae73-4134-839f-26be0aca3ba8}
- **Components:** 2
  - **Component:** SRC_DimProduct
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_DimProduct
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

### DF_Load_DimTime
- **UID:** {89645897-ff63-4714-9efb-77c573da3e1d}
- **Components:** 2
  - **Component:** SRC_DimTime
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_DimTime
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

### DF_Load_FactSales
- **UID:** {4c3c1d1e-32c0-435e-bd1f-9ddce018e48b}
- **Components:** 2
  - **Component:** SRC_FactSales
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_FactSales
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

