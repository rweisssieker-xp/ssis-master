# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:21

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_customer
- **Type:** OLEDB
- **Description:** No description

### CONN_customer_staging
- **Type:** OLEDB
- **Description:** No description

## Parameters

### FilterParam1
- **Data Type:** String
- **Required:** 0
- **Read Only:** 0
- **Description:** No description

## Tasks

### T_SQLValidation
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** SELECT * FROM [table] WHERE status is active
- **Description:** No description

### T_InitializeBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO BatchLog (BatchName, StartTime) VALUES ('table', GETDATE());
- **Description:** No description

## Data Flows

### DF_MainDataFlow
- **UID:** {ee587e85-e012-4ace-b349-ddffca0500e0}
- **Components:** 2
  - **Component:** SRC_table
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_table
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

