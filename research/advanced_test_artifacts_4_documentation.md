# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:20

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_document
- **Type:** OLEDB
- **Description:** No description

### CONN_archive
- **Type:** OLEDB
- **Description:** No description

## Tasks

### T_InitializeBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO BatchLog (BatchName, StartTime) VALUES ('document', GETDATE());
- **Description:** No description

### T_CompleteBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** UPDATE BatchLog SET EndTime = GETDATE(), Status = 'Success' WHERE BatchName = 'document' AND EndTime...
- **Description:** No description

## Data Flows

### DF_MainDataFlow
- **UID:** {5533e8cc-36bd-4b90-85b3-697ab4a8f066}
- **Components:** 2
  - **Component:** SRC_document_1
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_archive_1
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

