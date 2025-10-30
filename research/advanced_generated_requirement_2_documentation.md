# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:20

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_get_all_records
- **Type:** OLEDB
- **Description:** No description

### CONN_saleshistory_in_archivedb_converting_currency_values
- **Type:** OLEDB
- **Description:** No description

## Tasks

### T_InitializeBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO BatchLog (BatchName, StartTime) VALUES ('sales', GETDATE());
- **Description:** No description

### T_CompleteBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** UPDATE BatchLog SET EndTime = GETDATE(), Status = 'Success' WHERE BatchName = 'sales' AND EndTime IS...
- **Description:** No description

## Data Flows

### DF_MainDataFlow
- **UID:** {a88172c2-4638-4e75-b927-7f6fdfa5d0da}
- **Components:** 2
  - **Component:** SRC_sales
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_saleshistory
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

