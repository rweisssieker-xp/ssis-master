# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:21

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_SalesDB
- **Type:** OLEDB
- **Description:** No description

### CONN_Staging_ReportingDB
- **Type:** OLEDB
- **Description:** No description

### CONN_ReportingDB
- **Type:** OLEDB
- **Description:** No description

## Tasks

### T_TruncateStaging
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** TRUNCATE TABLE [StgOrders];
- **Description:** No description

### T_UpdateLog
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO ProcessLog (ProcessName, Status, Timestamp) VALUES ('ELT_Orders_to_FactOrders', 'Success...
- **Description:** No description

## Data Flows

### DF_SourceToStaging
- **UID:** {7c64efd4-c65d-4476-8d7b-c21b91f2c1c7}
- **Components:** 2
  - **Component:** SRC_Orders
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_StgOrders
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

### DF_StagingToDest
- **UID:** {2b35d8f9-66ed-423f-b983-a0c5c6275d72}
- **Components:** 2
  - **Component:** SRC_StgOrders
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_FactOrders
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

