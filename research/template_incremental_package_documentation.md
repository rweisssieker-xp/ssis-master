# SSIS Package Documentation: Unknown Package

**Generated on:** 2025-10-29 20:50:21

## Package Overview

- **Name:** Unknown Package
- **Description:** Documentation for SSIS package: Unknown Package
- **Version:** 1.0
- **Created:** Unknown
- **Author:** Unknown

## Connection Managers

### CONN_SourceDB
- **Type:** OLEDB
- **Description:** No description

### CONN_DestDB
- **Type:** OLEDB
- **Description:** No description

## Parameters

### LastLoadTimestamp
- **Data Type:** String
- **Required:** 0
- **Read Only:** 0
- **Description:** No description

## Tasks

### T_GetMaxTimestamp
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** SELECT ISNULL(MAX(ModifiedDate), '1900-01-01') AS MaxTimestamp FROM [DimCustomers];
- **Description:** No description

### T_UpdateControlTable
- **Type:** PackageTask.DtsSqlTask
- **Creation Name:** Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91
- **SQL Statement:** UPDATE LoadControl SET LastLoadDate = GETDATE() WHERE TableName = 'DimCustomers';
- **Description:** No description

## Data Flows

### DF_IncrementalLoad
- **UID:** {0621a04d-96fc-4c61-a22a-86f2842494b7}
- **Components:** 2
  - **Component:** SRC_Customers
    - **Type:** DTSAdapter.OLEDBSource
    - **Outputs:**
      - Output
  - **Component:** DEST_DimCustomers
    - **Type:** DTSAdapter.OLEDBDestination
    - **Inputs:**
      - Input

