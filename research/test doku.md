# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-31 06:33:58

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

### T_SQLPreprocessing
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** SELECT * FROM [customer] WHERE id name email registrationdate columns where status is active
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
- **UID:** {801d26a5-bf38-493f-9c41-5c2701f37888}
- **Components:** 2
  - **Component:** SRC_customer_1
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_customer_staging_1
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

