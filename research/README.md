# KI Tool for SSIS Package Generation

The KI (Künstliche Intelligenz) Tool for SSIS Package Generation is an innovative solution that enables users to create SQL Server Integration Services (SSIS) packages through natural language descriptions of their data integration requirements.

## Features

- **Natural Language Processing**: Describe your ETL requirements in plain English
- **Template-Based Generation**: Pre-built packages for common patterns (ELT, Incremental Load, Data Warehouse, etc.)
- **Data Source Integration**: Connect to various databases and inspect schemas
- **Validation Framework**: Ensures generated packages follow SSIS standards
- **Command-Line Interface**: Easy automation and integration

## Installation

1. Ensure you have Python 3.7+ installed
2. Install required dependencies:
   ```bash
   pip install pyodbc
   ```
3. Clone or download this repository

## Usage

### GUI Interface (Recommended)

```bash
# Install dependencies first
pip install -r requirements.txt

# Run the GUI application
python gui_interface.py
```

### CLI Interface

#### Generate Package from Natural Language Requirement

```bash
python cli_interface.py generate "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive" -o output_package.dtsx --validate
```

#### Generate Package from Template

```bash
python cli_interface.py template elt -p "{\"source_db\": \"SalesDB\", \"dest_db\": \"ReportingDB\", \"source_table\": \"Orders\", \"dest_table\": \"FactOrders\"}" -o elt_package.dtsx --validate
```

#### Validate Existing Package

```bash
python cli_interface.py validate my_package.dtsx -r validation_report.txt
```

#### List Available Templates

```bash
python cli_interface.py list-templates
```

### GUI Features

The GUI application provides a user-friendly interface with the following features:

- **Package Generation**: Create SSIS packages from natural language requirements
- **Template Generation**: Generate packages from pre-built templates
- **Package Validation**: Validate existing SSIS packages
- **Documentation Generation**: Create comprehensive documentation for SSIS packages
- **Settings Management**: Configure output directories and other preferences

## Supported Natural Language Patterns

The tool recognizes various patterns in your requirements:

- **Basic extraction**: "Extract [columns] from [source_table] to [dest_table]"
- **With filters**: "...where [condition]"
- **With scheduling**: "Daily extract..." or "Weekly transfer..."
- **With transformations**: "...converting [transformation details]"

## Available Templates

- `elt`: Extract, Load, Transform pattern
- `incremental`: Incremental data loading with change tracking
- `datawarehouse`: Dimensional model loading
- `fileprocessing`: Flat file processing

## Example Requirements

1. "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive"
2. "Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active"
3. "Transfer Product from Source to Target converting prices and filtering for active items"

## Architecture

The tool consists of:
1. **NLP Interpreter**: Parses natural language requirements
2. **Core Engine**: Integrates all components
3. **SSIS Generator**: Creates SSIS package XML
4. **Template System**: Pre-built patterns for common scenarios
5. **Validation Framework**: Ensures package quality
6. **Data Source Integration**: Schema inspection capabilities
7. **CLI Interface**: Command-line user interface

## Validation

Each generated package is validated for:
- XML syntax correctness
- SSIS structural requirements
- Best practice adherence
- Security considerations

Validation reports include errors, warnings, and suggestions for improvement.

## Troubleshooting

- If you encounter encoding issues, ensure files are saved with UTF-8 encoding
- For database connection issues, verify ODBC drivers are properly installed
- Check that required database access permissions are in place

## Contributing

This project is in active development. Contributions are welcome through pull requests or by reporting issues.

## License

This project is open source and available under the MIT License.