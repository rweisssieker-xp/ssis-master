# KI Tool for SSIS Package Generation - Documentation Feature

## Overview

The KI (Künstliche Intelligenz) Tool now includes a powerful **SSIS Package Documentation Generator** that can analyze and document existing SSIS packages (`.dtsx` files). This feature allows you to generate comprehensive documentation for your existing SSIS packages, making them easier to understand, maintain, and share with team members.

## Key Features

- **Automated Documentation**: Automatically generates comprehensive documentation for existing SSIS packages
- **Detailed Analysis**: Extracts information about connection managers, variables, parameters, tasks, data flows, and other components
- **Markdown Output**: Creates easy-to-read documentation in Markdown format
- **Multiple Output Options**: Document single packages or batch process all packages in a directory

## How to Use

### 1. Using the Main Tool

Run the main KI Tool in interactive mode:

```bash
python main_ki_tool.py --interactive
```

Select option "7. Document existing SSIS package" to use the documentation feature.

### 2. Using the CLI

Document a specific package:

```bash
python cli_interface.py document mypackage.dtsx
```

With custom output path:

```bash
python cli_interface.py document mypackage.dtsx -o mypackage_docs.md
```

### 3. Using the Documentation Generator Directly

```bash
python ssis_documentation_generator.py
```

This will automatically find and document all `.dtsx` files in the current directory.

### 4. Programmatic Usage

```python
from ssis_documentation_generator import SSISDocumentationGenerator

doc_gen = SSISDocumentationGenerator()
doc_gen.document_package('mypackage.dtsx', 'mypackage_documentation.md')
```

## What Gets Documented

The documentation generator extracts and formats the following information:

- **Package Overview**: Name, description, version, author, and creation date
- **Connection Managers**: Names, types, and descriptions
- **Variables**: Names, namespaces, data types, values, and descriptions
- **Parameters**: Names, data types, requirements, and descriptions
- **Tasks**: Names, types, descriptions, and SQL statements (if applicable)
- **Data Flows**: Names, components, inputs, and outputs
- **Component Details**: Within data flows, including sources, transformations, and destinations

## Output Format

The documentation is generated in Markdown format with a clear hierarchy:

```markdown
# SSIS Package Documentation: PackageName

## Package Overview
- Name: PackageName
- Description: Description of the package
...

## Connection Managers
### ConnectionName
- Type: ConnectionType
...

## Variables
### VariableName
- Namespace: User
- Data Type: String
...
```

## Benefits

1. **Improved Maintainability**: Understand complex packages without manually digging through the XML
2. **Knowledge Sharing**: Document packages for team members or handover situations
3. **Compliance**: Create required documentation for audit purposes
4. **Onboarding**: Help new team members understand existing packages quickly
5. **Impact Analysis**: Understand what components are affected by a change

## Supported SSIS Package Types

The documentation generator works with:
- SSIS 2012+ packages (`.dtsx` files)
- Binary and XML formatted SSIS packages
- Packages with various task types (Execute SQL, Data Flow, Script, etc.)
- Packages with complex connection managers and variable structures