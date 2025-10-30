"""
Data Source Integration for SSIS Package Generation
This module provides capabilities to connect to various data sources, inspect schemas,
and use that information in SSIS package generation.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
import pyodbc
import sqlite3
from dataclasses import dataclass
from ssis_component_generator import OLEDBSource, OLEDBDestination


@dataclass
class ColumnInfo:
    """Represents information about a column in a database table"""
    name: str
    data_type: str
    is_nullable: bool
    max_length: Optional[int] = None
    precision: Optional[int] = None
    scale: Optional[int] = None


@dataclass
class TableInfo:
    """Represents information about a database table"""
    name: str
    columns: List[ColumnInfo]
    row_count: Optional[int] = None


class DataSource(ABC):
    """Abstract base class for data sources"""
    
    @abstractmethod
    def connect(self):
        """Establish connection to the data source"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close connection to the data source"""
        pass
    
    @abstractmethod
    def get_table_info(self, table_name: str) -> TableInfo:
        """Get information about a specific table"""
        pass
    
    @abstractmethod
    def get_all_tables(self) -> List[str]:
        """Get a list of all tables in the data source"""
        pass


class SQLServerDataSource(DataSource):
    """Data source implementation for SQL Server"""
    
    def __init__(self, server: str, database: str, username: str = None, password: str = None, trusted_connection: bool = True):
        self.server = server
        self.database = database
        self.username = username
        self.password = password
        self.trusted_connection = trusted_connection
        self.connection = None
    
    def connect(self):
        """Establish connection to SQL Server"""
        try:
            if self.trusted_connection:
                conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"
            else:
                conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={self.server};DATABASE={self.database};UID={self.username};PWD={self.password}"
            
            self.connection = pyodbc.connect(conn_str)
            print(f"Connected to SQL Server: {self.server}, Database: {self.database}")
        except Exception as e:
            print(f"Failed to connect to SQL Server: {str(e)}")
            raise
    
    def disconnect(self):
        """Close connection to SQL Server"""
        if self.connection:
            self.connection.close()
            print("Disconnected from SQL Server")
    
    def get_table_info(self, table_name: str) -> TableInfo:
        """Get information about a specific table in SQL Server"""
        if not self.connection:
            raise Exception("Not connected to database")
        
        # Extract schema and table name
        if '.' in table_name:
            schema, table = table_name.split('.', 1)
        else:
            schema = 'dbo'
            table = table_name
        
        # Query to get column information
        query = """
        SELECT 
            c.COLUMN_NAME,
            c.DATA_TYPE,
            c.IS_NULLABLE,
            c.CHARACTER_MAXIMUM_LENGTH,
            c.NUMERIC_PRECISION,
            c.NUMERIC_SCALE
        FROM INFORMATION_SCHEMA.COLUMNS c
        WHERE c.TABLE_SCHEMA = ? AND c.TABLE_NAME = ?
        ORDER BY c.ORDINAL_POSITION
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query, schema, table)
        
        columns = []
        for row in cursor.fetchall():
            col_info = ColumnInfo(
                name=row.COLUMN_NAME,
                data_type=row.DATA_TYPE,
                is_nullable=row.IS_NULLABLE == 'YES',
                max_length=row.CHARACTER_MAXIMUM_LENGTH,
                precision=row.NUMERIC_PRECISION,
                scale=row.NUMERIC_SCALE
            )
            columns.append(col_info)
        
        # Get row count
        count_query = f"SELECT COUNT(*) FROM [{schema}].[{table}]"
        count_cursor = self.connection.cursor()
        count_cursor.execute(count_query)
        row_count = count_cursor.fetchone()[0]
        
        return TableInfo(name=table_name, columns=columns, row_count=row_count)
    
    def get_all_tables(self) -> List[str]:
        """Get a list of all user tables in the database"""
        if not self.connection:
            raise Exception("Not connected to database")
        
        query = """
        SELECT TABLE_SCHEMA + '.' + TABLE_NAME AS table_name
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_SCHEMA, TABLE_NAME
        """
        
        cursor = self.connection.cursor()
        cursor.execute(query)
        
        tables = [row[0] for row in cursor.fetchall()]  # Changed from row.table_name to row[0]
        return tables


class SQLiteDataSource(DataSource):
    """Data source implementation for SQLite"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        """Establish connection to SQLite database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            print(f"Connected to SQLite database: {self.db_path}")
        except Exception as e:
            print(f"Failed to connect to SQLite: {str(e)}")
            raise
    
    def disconnect(self):
        """Close connection to SQLite database"""
        if self.connection:
            self.connection.close()
            print("Disconnected from SQLite database")
    
    def get_table_info(self, table_name: str) -> TableInfo:
        """Get information about a specific table in SQLite"""
        if not self.connection:
            raise Exception("Not connected to database")
        
        # Get column information using PRAGMA
        cursor = self.connection.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        
        columns = []
        for row in cursor.fetchall():
            # SQLite doesn't have the same detailed type info, so we'll map as best we can
            col_info = ColumnInfo(
                name=row[1],  # name
                data_type=row[2],  # type
                is_nullable=not row[3],  # notnull - 0 means nullable
                max_length=None,  # SQLite doesn't enforce length
                precision=None,
                scale=None
            )
            columns.append(col_info)
        
        # Get row count
        count_query = f"SELECT COUNT(*) FROM [{table_name}]"
        count_cursor = self.connection.cursor()
        count_cursor.execute(count_query)
        row_count = count_cursor.fetchone()[0]
        
        return TableInfo(name=table_name, columns=columns, row_count=row_count)
    
    def get_all_tables(self) -> List[str]:
        """Get a list of all tables in the SQLite database"""
        if not self.connection:
            raise Exception("Not connected to database")
        
        query = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        cursor = self.connection.cursor()
        cursor.execute(query)
        
        tables = [row[0] for row in cursor.fetchall()]
        return tables


class DataSourceInspector:
    """Inspector that can work with any data source to extract schema information"""
    
    def __init__(self, data_source: DataSource):
        self.data_source = data_source
        self.connected = False
    
    def connect(self):
        """Connect to the data source"""
        self.data_source.connect()
        self.connected = True
    
    def disconnect(self):
        """Disconnect from the data source"""
        self.data_source.disconnect()
        self.connected = False
    
    def analyze_table(self, table_name: str) -> TableInfo:
        """Analyze a table and return detailed information"""
        if not self.connected:
            raise Exception("Not connected to data source")
        
        return self.data_source.get_table_info(table_name)
    
    def get_source_component_for_table(self, table_name: str, component_name: str = None) -> OLEDBSource:
        """Generate an OLEDBSource component based on table schema"""
        if not self.connected:
            raise Exception("Not connected to data source")
        
        table_info = self.analyze_table(table_name)
        
        if not component_name:
            component_name = f"SRC_{table_name.replace('.', '_')}"
        
        source = OLEDBSource(component_name)
        
        # Map SQL data types to SSIS data types
        for col in table_info.columns:
            ssis_type = self._map_sql_to_ssistype(col.data_type, col.max_length, col.precision, col.scale)
            source.add_column(col.name, ssis_type, col.precision or 0)
        
        return source
    
    def get_source_query_for_table(self, table_name: str, columns: List[str] = None, 
                                   filter_condition: str = None) -> str:
        """Generate a SELECT query for a table"""
        if not self.connected:
            raise Exception("Not connected to data source")
        
        # Get table info to validate columns if specified
        table_info = self.analyze_table(table_name)
        
        if columns:
            # Validate columns exist in the table
            available_columns = [col.name for col in table_info.columns]
            for col in columns:
                if col not in available_columns:
                    raise ValueError(f"Column '{col}' not found in table '{table_name}'")
            
            column_list = ', '.join([f'[{col}]' for col in columns])
        else:
            column_list = '*'
        
        query = f"SELECT {column_list} FROM [{table_name}]"
        
        if filter_condition:
            query += f" WHERE {filter_condition}"
        
        return query
    
    def _map_sql_to_ssistype(self, sql_type: str, max_length: int, precision: int, scale: int) -> str:
        """Map SQL data types to SSIS data types"""
        sql_type = sql_type.upper()
        
        # Map common SQL Server data types to SSIS data types
        # In SSIS, data types are represented by numeric codes
        type_map = {
            'INT': '3',           # DT_I4
            'BIGINT': '20',       # DT_I8
            'TINYINT': '2',       # DT_UI1
            'SMALLINT': '2',      # DT_I2
            'BIT': '11',          # DT_BOOL
            'DECIMAL': '5',       # DT_R8 (in practice, DT_NUMERIC would be better but it's complex)
            'NUMERIC': '5',       # DT_R8
            'MONEY': '5',         # DT_R8
            'SMALLMONEY': '5',    # DT_R8
            'FLOAT': '5',         # DT_R8
            'REAL': '4',          # DT_R4
            'DATE': '7',          # DT_DATE
            'TIME': '7',          # DT_TIME
            'DATETIME': '7',      # DT_DBTIMESTAMP
            'DATETIME2': '7',     # DT_DBTIMESTAMP
            'DATETIMEOFFSET': '7', # DT_DBTIMESTAMPOFFSET
            'SMALLDATETIME': '7', # DT_DBTIMESTAMP
            'CHAR': '8',          # DT_STR
            'NCHAR': '12',        # DT_WSTR
            'VARCHAR': '8',       # DT_STR
            'NVARCHAR': '12',     # DT_WSTR
            'TEXT': '8',          # DT_STR
            'NTEXT': '12',        # DT_WSTR
            'BINARY': '128',      # DT_BYTES
            'VARBINARY': '128',   # DT_BYTES
            'IMAGE': '128',       # DT_BYTES
            'UNIQUEIDENTIFIER': '9', # DT_GUID
            'XML': '13',          # DT_NTEXT
        }
        
        # Default to string type if not found in map
        return type_map.get(sql_type, '8')  # Default to DT_STR


class DataSourceManager:
    """Manager for various data sources"""
    
    def __init__(self):
        self.data_sources = {}
    
    def add_sql_server_source(self, name: str, server: str, database: str, 
                              username: str = None, password: str = None, 
                              trusted_connection: bool = True):
        """Add a SQL Server data source"""
        source = SQLServerDataSource(server, database, username, password, trusted_connection)
        self.data_sources[name] = source
        return source
    
    def add_sqlite_source(self, name: str, db_path: str):
        """Add a SQLite data source"""
        source = SQLiteDataSource(db_path)
        self.data_sources[name] = source
        return source
    
    def get_source(self, name: str) -> DataSource:
        """Get a data source by name"""
        return self.data_sources.get(name)
    
    def list_sources(self) -> List[str]:
        """List all registered data sources"""
        return list(self.data_sources.keys())


# Example usage and testing
if __name__ == "__main__":
    print("Data Source Integration Demo")
    print("=" * 40)
    
    # Create a data source manager
    manager = DataSourceManager()
    
    # Create a simple in-memory SQLite database for demonstration
    import tempfile
    import os
    
    # Create a temporary SQLite database with sample data
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    temp_db.close()
    
    # Connect to the temp database and create a sample table
    conn = sqlite3.connect(temp_db.name)
    
    # Create a sample table
    conn.execute('''
        CREATE TABLE Customers (
            CustomerID INTEGER PRIMARY KEY,
            CustomerName TEXT NOT NULL,
            Email TEXT,
            CreatedDate DATE
        )
    ''')
    
    # Insert sample data
    conn.execute("INSERT INTO Customers (CustomerName, Email, CreatedDate) VALUES ('John Doe', 'john@example.com', '2023-01-01')")
    conn.execute("INSERT INTO Customers (CustomerName, Email, CreatedDate) VALUES ('Jane Smith', 'jane@example.com', '2023-01-02')")
    conn.commit()
    conn.close()
    
    # Add the SQLite database as a data source
    sqlite_source = manager.add_sqlite_source("sample_db", temp_db.name)
    
    print(f"Registered data sources: {manager.list_sources()}")
    
    # Create an inspector for the SQLite source
    inspector = DataSourceInspector(sqlite_source)
    
    try:
        # Connect to the data source
        inspector.connect()
        
        # Get information about the Customers table
        table_info = inspector.analyze_table("Customers")
        
        print(f"\nTable: {table_info.name}")
        print(f"Row count: {table_info.row_count}")
        print("Columns:")
        for col in table_info.columns:
            print(f"  - {col.name}: {col.data_type} (nullable: {col.is_nullable})")
        
        # Generate a source component for the table
        source_component = inspector.get_source_component_for_table("Customers", "SRC_Customers")
        print(f"\nGenerated source component XML snippet:")
        print(source_component.generate_xml())
        
        # Generate a SELECT query
        query = inspector.get_source_query_for_table("Customers", 
                                                   columns=["CustomerID", "CustomerName"], 
                                                   filter_condition="CreatedDate > '2023-01-01'")
        print(f"\nGenerated query: {query}")
        
        # Test with all columns
        query_all = inspector.get_source_query_for_table("Customers")
        print(f"Query with all columns: {query_all}")
        
    except Exception as e:
        print(f"Error during data source operations: {str(e)}")
    finally:
        # Disconnect and clean up
        if inspector.connected:
            inspector.disconnect()
        
        # Clean up temp file
        os.unlink(temp_db.name)
    
    print(f"\nData source integration framework successfully demonstrated!")
    print("The framework can connect to various data sources, inspect schemas,")
    print("and generate appropriate SSIS components based on actual table structures.")