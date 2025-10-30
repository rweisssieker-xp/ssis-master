"""
SSIS Package Documentation Generator
This module provides functionality to read and document existing SSIS packages
"""

import xml.etree.ElementTree as ET
import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import json


@dataclass
class SSISDocumentation:
    """Represents documentation for an SSIS package"""
    package_name: str
    package_description: str
    creation_date: str
    author: str
    version: str
    connection_managers: List[Dict[str, str]]
    data_flows: List[Dict[str, str]]
    control_flows: List[Dict[str, str]]
    variables: List[Dict[str, str]]
    parameters: List[Dict[str, str]]
    configurations: List[Dict[str, str]]
    tasks: List[Dict[str, str]]
    precedence_constraints: List[Dict[str, str]]
    package_dependencies: List[str]


class SSISDocumentationGenerator:
    """Generates comprehensive documentation for existing SSIS packages"""
    
    def __init__(self):
        self.namespace = {'dts': 'www.microsoft.com/SqlServer/Dts'}
    
    def parse_package(self, package_path: str) -> ET.Element:
        """Parse an SSIS package file and return its XML root element."""
        try:
            with open(package_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Handle potential encoding issues in SSIS packages
                if content.startswith('<?xml version="1.0"?>'):
                    return ET.fromstring(content)
                else:
                    # Try to extract XML from the package
                    # SSIS packages might be binary, but if they're XML format, we can process them
                    return ET.fromstring(content)
        except ET.ParseError as e:
            print(f"Error parsing XML: {e}")
            return None
        except Exception as e:
            print(f"Error reading package file: {e}")
            return None
    
    def get_package_info(self, root: ET.Element) -> Dict[str, str]:
        """Extract basic package information."""
        info = {
            'name': 'Unknown Package',
            'version': '1.0',
            'author': 'Unknown',
            'creation_date': 'Unknown'
        }
        
        # Try to extract package name and other metadata
        executable = root.find('.//dts:Executable', self.namespace)
        if executable is not None:
            info['name'] = executable.get(f'{{{self.namespace["dts"]}}}ObjectName', info['name'])
        
        return info
    
    def extract_connection_managers(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extract connection managers from the package."""
        connection_managers = []
        
        cm_elements = root.findall('.//dts:ConnectionManager', self.namespace)
        for cm in cm_elements:
            cm_info = {
                'name': cm.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'creation_name': cm.get(f'{{{self.namespace["dts"]}}}CreationName', 'Unknown'),
                'description': cm.get(f'{{{self.namespace["dts"]}}}Description', 'No description'),
                'connection_string': 'Not shown for security',
                'uid': cm.get(f'{{{self.namespace["dts"]}}}ObjectUID', 'Unknown')
            }
            connection_managers.append(cm_info)
        
        return connection_managers
    
    def extract_variables(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extract variables from the package."""
        variables = []
        
        var_elements = root.findall('.//dts:Variable', self.namespace)
        for var in var_elements:
            var_info = {
                'name': var.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'namespace': var.get(f'{{{self.namespace["dts"]}}}Namespace', 'Unknown'),
                'data_type': var.get(f'{{{self.namespace["dts"]}}}DataType', 'Unknown'),
                'value': var.find('.//dts:VariableValue', self.namespace).text if var.find('.//dts:VariableValue', self.namespace) is not None else 'Unknown',
                'description': var.get(f'{{{self.namespace["dts"]}}}Description', 'No description')
            }
            variables.append(var_info)
        
        return variables
    
    def extract_parameters(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extract parameters from the package."""
        parameters = []
        
        param_elements = root.findall('.//dts:ParameterInfo', self.namespace)
        for param in param_elements:
            param_info = {
                'name': param.get('ParameterName', 'Unknown'),
                'data_type': param.get('DataType', 'Unknown'),
                'required': param.get(f'{{{self.namespace["dts"]}}}Required', 'Unknown'),
                'read_only': param.get(f'{{{self.namespace["dts"]}}}ReadOnly', 'Unknown'),
                'description': param.get(f'{{{self.namespace["dts"]}}}Description', 'No description')
            }
            parameters.append(param_info)
        
        return parameters
    
    def extract_tasks(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extract tasks from the package."""
        tasks = []
        
        task_elements = root.findall('.//dts:Task', self.namespace)
        for task in task_elements:
            task_info = {
                'name': task.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'task_type': task.get(f'{{{self.namespace["dts"]}}}TaskType', 'Unknown'),
                'creation_name': task.get(f'{{{self.namespace["dts"]}}}CreationName', 'Unknown'),
                'description': task.get(f'{{{self.namespace["dts"]}}}Description', 'No description')
            }
            
            # Try to extract more specific details for SQL tasks
            sql_data = task.find('.//dts:SqlTaskData', self.namespace)
            if sql_data is not None:
                sql_stmt = sql_data.find('.//dts:SqlStatementSource', self.namespace)
                if sql_stmt is not None:
                    task_info['sql_statement'] = sql_stmt.text[:100] + '...' if sql_stmt.text and len(sql_stmt.text) > 100 else sql_stmt.text
            
            tasks.append(task_info)
        
        return tasks
    
    def extract_data_flows(self, root: ET.Element) -> List[Dict[str, str]]:
        """Extract data flow tasks and their components."""
        data_flows = []
        
        # Find data flow tasks
        pipeline_elements = root.findall('.//dts:Pipeline', self.namespace)
        for pipeline in pipeline_elements:
            df_info = {
                'name': pipeline.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'uid': pipeline.get(f'{{{self.namespace["dts"]}}}ObjectUID', 'Unknown'),
                'components': []
            }
            
            # Extract components within the data flow
            components = pipeline.findall('.//dts:ComponentMetaData', self.namespace)
            for comp in components:
                comp_info = {
                    'name': comp.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                    'class_id': comp.get(f'{{{self.namespace["dts"]}}}ComponentClassID', 'Unknown'),
                    'inputs': [],
                    'outputs': []
                }
                
                # Extract input path info
                input_paths = comp.findall('.//dts:InputPath', self.namespace)
                for input_path in input_paths:
                    comp_info['inputs'].append({
                        'name': input_path.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                    })
                
                # Extract output path info
                output_paths = comp.findall('.//dts:OutputPath', self.namespace)
                for output_path in output_paths:
                    comp_info['outputs'].append({
                        'name': output_path.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                    })
                
                df_info['components'].append(comp_info)
            
            data_flows.append(df_info)
        
        return data_flows
    
    def generate_documentation(self, package_path: str) -> Optional[SSISDocumentation]:
        """Generate comprehensive documentation for an SSIS package."""
        # Parse the package
        root = self.parse_package(package_path)
        if root is None:
            return None
        
        # Extract package information
        package_info = self.get_package_info(root)
        
        # Extract various components
        connection_managers = self.extract_connection_managers(root)
        variables = self.extract_variables(root)
        parameters = self.extract_parameters(root)
        tasks = self.extract_tasks(root)
        data_flows = self.extract_data_flows(root)
        
        # Build documentation object
        doc = SSISDocumentation(
            package_name=package_info['name'],
            package_description=f"Documentation for SSIS package: {package_info['name']}",
            creation_date=package_info['creation_date'],
            author=package_info['author'],
            version=package_info['version'],
            connection_managers=connection_managers,
            data_flows=data_flows,
            control_flows=[],  # Control flow tasks are in 'tasks' currently
            variables=variables,
            parameters=parameters,
            configurations=[],  # Not implemented in this version
            tasks=tasks,
            precedence_constraints=[],  # Not implemented in this version
            package_dependencies=[]  # Not implemented in this version
        )
        
        return doc
    
    def save_documentation_to_markdown(self, documentation: SSISDocumentation, output_path: str):
        """Save documentation to a Markdown file."""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# SSIS Package Documentation: {documentation.package_name}\n\n")
            f.write(f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Package Overview
            f.write("## Package Overview\n\n")
            f.write(f"- **Name:** {documentation.package_name}\n")
            f.write(f"- **Description:** {documentation.package_description}\n")
            f.write(f"- **Version:** {documentation.version}\n")
            f.write(f"- **Created:** {documentation.creation_date}\n")
            f.write(f"- **Author:** {documentation.author}\n\n")
            
            # Connection Managers
            if documentation.connection_managers:
                f.write("## Connection Managers\n\n")
                for cm in documentation.connection_managers:
                    f.write(f"### {cm['name']}\n")
                    f.write(f"- **Type:** {cm['creation_name']}\n")
                    f.write(f"- **Description:** {cm['description']}\n\n")
            
            # Variables
            if documentation.variables:
                f.write("## Variables\n\n")
                for var in documentation.variables:
                    f.write(f"### {var['name']}\n")
                    f.write(f"- **Namespace:** {var['namespace']}\n")
                    f.write(f"- **Data Type:** {var['data_type']}\n")
                    f.write(f"- **Value:** {var['value']}\n")
                    f.write(f"- **Description:** {var['description']}\n\n")
            
            # Parameters
            if documentation.parameters:
                f.write("## Parameters\n\n")
                for param in documentation.parameters:
                    f.write(f"### {param['name']}\n")
                    f.write(f"- **Data Type:** {param['data_type']}\n")
                    f.write(f"- **Required:** {param['required']}\n")
                    f.write(f"- **Read Only:** {param['read_only']}\n")
                    f.write(f"- **Description:** {param['description']}\n\n")
            
            # Tasks
            if documentation.tasks:
                f.write("## Tasks\n\n")
                for task in documentation.tasks:
                    f.write(f"### {task['name']}\n")
                    f.write(f"- **Type:** {task['task_type']}\n")
                    f.write(f"- **Creation Name:** {task['creation_name']}\n")
                    if 'sql_statement' in task:
                        f.write(f"- **SQL Statement:** {task['sql_statement']}\n")
                    f.write(f"- **Description:** {task['description']}\n\n")
            
            # Data Flows
            if documentation.data_flows:
                f.write("## Data Flows\n\n")
                for df in documentation.data_flows:
                    f.write(f"### {df['name']}\n")
                    f.write(f"- **UID:** {df['uid']}\n")
                    f.write(f"- **Components:** {len(df['components'])}\n")
                    
                    for comp in df['components']:
                        f.write(f"  - **Component:** {comp['name']}\n")
                        f.write(f"    - **Type:** {comp['class_id']}\n")
                        
                        if comp['inputs']:
                            f.write(f"    - **Inputs:**\n")
                            for inp in comp['inputs']:
                                f.write(f"      - {inp['name']}\n")
                        
                        if comp['outputs']:
                            f.write(f"    - **Outputs:**\n")
                            for out in comp['outputs']:
                                f.write(f"      - {out['name']}\n")
                    
                    f.write("\n")
    
    def document_package(self, package_path: str, output_path: str = None) -> bool:
        """Main method to document an SSIS package."""
        if not os.path.exists(package_path):
            print(f"Error: Package file does not exist: {package_path}")
            return False
        
        if os.path.splitext(package_path)[1].lower() != '.dtsx':
            print(f"Error: Not a valid SSIS package file: {package_path}")
            return False
        
        # Generate documentation
        print(f"Analyzing SSIS package: {package_path}")
        documentation = self.generate_documentation(package_path)
        
        if documentation is None:
            print(f"Error: Could not parse SSIS package: {package_path}")
            return False
        
        # Set output path if not provided
        if output_path is None:
            base_name = os.path.splitext(os.path.basename(package_path))[0]
            output_path = f"{base_name}_documentation.md"
        
        # Save documentation
        self.save_documentation_to_markdown(documentation, output_path)
        print(f"Documentation saved to: {output_path}")
        
        return True


def main():
    """Main function to demonstrate the SSIS documentation functionality."""
    print("KI Tool for SSIS Package Generation - Documentation Module")
    print("=" * 65)
    
    # Initialize the documentation generator
    doc_generator = SSISDocumentationGenerator()
    
    # Look for sample SSIS packages in the research directory
    sample_packages = []
    for file in os.listdir('.'):
        if file.lower().endswith('.dtsx'):
            sample_packages.append(file)
    
    if not sample_packages:
        print("No SSIS packages (.dtsx files) found in the current directory.")
        print("To use this documentation feature, place .dtsx files in the current directory.")
        print("\nExample usage:")
        print("  doc_generator.document_package('MyPackage.dtsx', 'MyPackage_doc.md')")
        return
    
    print(f"Found {len(sample_packages)} SSIS package(s) to document:")
    for pkg in sample_packages:
        print(f"  - {pkg}")
    
    # Document each package
    for pkg in sample_packages:
        try:
            output_file = f"{os.path.splitext(pkg)[0]}_documentation.md"
            success = doc_generator.document_package(pkg, output_file)
            if success:
                print(f"  OK Documented: {pkg} -> {output_file}")
            else:
                print(f"  ERROR Failed to document: {pkg}")
        except Exception as e:
            print(f"  ERROR Error documenting {pkg}: {str(e)}")
    
    print(f"\nDocumentation generation completed!")
    print(f"Check the generated .md files for detailed package documentation.")


if __name__ == "__main__":
    main()