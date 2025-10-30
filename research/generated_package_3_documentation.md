# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:21

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_Source
- **Type:** OLEDB
- **Description:** No description

### CONN_Destination
- **Type:** OLEDB
- **Description:** No description

## Tasks

### T_InitializeBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO BatchLog (BatchName, StartTime) VALUES ('Source', GETDATE());
- **Description:** No description

### T_CompleteBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** UPDATE BatchLog SET EndTime = GETDATE(), Status = 'Success' WHERE BatchName = 'Source' AND EndTime I...
- **Description:** No description

## Data Flows

### DF_MainDataFlow
- **UID:** {a317ac8f-2259-476c-8f5c-2430b4479988}
- **Components:** 2
  - **Component:** SRC_Source
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_Target
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

