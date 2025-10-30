# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:20

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_daily_extract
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

### T_SQLPreprocessing
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** SELECT * FROM [customer] WHERE status is active.
- **Description:** No description

### T_InitializeBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** INSERT INTO BatchLog (BatchName, StartTime) VALUES ('customer', GETDATE());
- **Description:** No description

### T_CompleteBatch
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** UPDATE BatchLog SET EndTime = GETDATE(), Status = 'Success' WHERE BatchName = 'customer' AND EndTime...
- **Description:** No description

## Data Flows

### DF_MainDataFlow
- **UID:** {32983435-b88c-4653-ad86-0d94bbd1e0e9}
- **Components:** 2
  - **Component:** SRC_customer
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_customer_staging
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

