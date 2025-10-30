"""
SSIS DTSX Format Analysis Tool
This script analyzes the structure of SSIS .dtsx files to understand their XML format
for building a KI tool that generates SSIS packages descriptively.
"""

import xml.etree.ElementTree as ET
import os
from typing import Dict, List, Any


def analyze_dtsx_structure(file_path: str) -> Dict[str, Any]:
    """
    Analyzes the structure of an SSIS .dtsx file and returns information about its components.
    
    Args:
        file_path: Path to the .dtsx file
        
    Returns:
        A dictionary containing information about the package structure
    """
    # Parse the XML file
    tree = ET.parse(file_path)
    root = tree.getroot()
    
    # Define the namespace
    namespace = {'dts': 'www.microsoft.com/SqlServer/Dts'}
    
    # Extract information about different components
    analysis = {
        'package_name': root.tag,
        'namespaces': {},
        'connection_managers': [],
        'tasks': [],
        'data_flows': [],
        'parameters': [],
        'configurations': [],
        'log_providers': [],
        'extensions': []
    }
    
    # Extract namespace information
    for elem in root.iter():
        if elem.tag.startswith('{'):
            ns_uri = elem.tag.split('}')[0][1:]
            prefix = elem.tag.split(':')[1] if ':' in elem.tag else 'default'
            analysis['namespaces'][prefix] = ns_uri
    
    # Find connection managers
    for conn_manager in root.findall('.//dts:ConnectionManager', namespace):
        conn_info = {
            'object_uid': conn_manager.get(f'{{{namespace["dts"]}}}ObjectUID'),
            'creation_name': conn_manager.get(f'{{{namespace["dts"]}}}CreationName'),
            'object_name': conn_manager.get(f'{{{namespace["dts"]}}}ObjectName')
        }
        analysis['connection_managers'].append(conn_info)
    
    # Find tasks
    for task in root.findall('.//dts:Task', namespace):
        task_info = {
            'object_name': task.get(f'{{{namespace["dts"]}}}ObjectName'),
            'task_type': task.get(f'{{{namespace["dts"]}}}TaskType'),
            'creation_name': task.get(f'{{{namespace["dts"]}}}CreationName'),
            'description': task.get(f'{{{namespace["dts"]}}}Description')
        }
        analysis['tasks'].append(task_info)
    
    # Find data flows
    for pipeline in root.findall('.//dts:Pipeline', namespace):
        pipeline_info = {
            'object_uid': pipeline.get(f'{{{namespace["dts"]}}}ObjectUID'),
            'object_name': pipeline.get(f'{{{namespace["dts"]}}}ObjectName'),
            'components': []
        }
        
        # Find components within data flows
        for component in pipeline.findall('.//dts:ComponentMetaData', namespace):
            comp_info = {
                'component_class_id': component.get(f'{{{namespace["dts"]}}}ComponentClassID'),
                'object_uid': component.get(f'{{{namespace["dts"]}}}ObjectUID'),
                'object_name': component.get(f'{{{namespace["dts"]}}}ObjectName')
            }
            pipeline_info['components'].append(comp_info)
        
        analysis['data_flows'].append(pipeline_info)
    
    # Find parameters
    for param in root.findall('.//dts:ParameterInfo', namespace):
        param_info = {
            'parameter_name': param.get(f'{{{namespace["dts"]}}}ParameterName'),
            'data_type': param.get(f'{{{namespace["dts"]}}}DataType'),
            'required': param.get(f'{{{namespace["dts"]}}}Required'),
            'read_only': param.get(f'{{{namespace["dts"]}}}ReadOnly')
        }
        analysis['parameters'].append(param_info)
    
    return analysis


def print_analysis(analysis: Dict[str, Any]) -> None:
    """
    Prints a formatted analysis of the DTSX file structure.
    
    Args:
        analysis: Dictionary containing analysis results
    """
    print("SSIS DTSX Package Analysis")
    print("="*50)
    print(f"Package Element: {analysis['package_name']}")
    print(f"Namespaces: {analysis['namespaces']}")
    print()
    
    print("Parameters:")
    for param in analysis['parameters']:
        print(f"  - {param['parameter_name']} ({param['data_type']})")
    print()
    
    print("Connection Managers:")
    for conn in analysis['connection_managers']:
        print(f"  - {conn['object_name']} ({conn['creation_name']})")
    print()
    
    print("Tasks:")
    for task in analysis['tasks']:
        print(f"  - {task['object_name']} ({task['task_type']})")
        if task['description']:
            print(f"    Description: {task['description']}")
    print()
    
    print("Data Flows:")
    for flow in analysis['data_flows']:
        print(f"  - {flow['object_name']}")
        for comp in flow['components']:
            print(f"    - Component: {comp['object_name']} ({comp['component_class_id']})")
    print()


def main():
    dtsx_file_path = "sample_package.dtsx"
    
    if not os.path.exists(dtsx_file_path):
        print(f"Sample package file not found: {dtsx_file_path}")
        return
    
    analysis = analyze_dtsx_structure(dtsx_file_path)
    print_analysis(analysis)
    
    # Save analysis to file for reference
    with open("dtsx_analysis.txt", "w") as f:
        f.write(f"SSIS DTSX Package Analysis for: {dtsx_file_path}\n")
        f.write("="*50 + "\n")
        f.write(f"Package Element: {analysis['package_name']}\n")
        f.write(f"Namespaces: {analysis['namespaces']}\n\n")
        
        f.write("Parameters:\n")
        for param in analysis['parameters']:
            f.write(f"  - {param['parameter_name']} ({param['data_type']})\n")
        f.write("\n")
        
        f.write("Connection Managers:\n")
        for conn in analysis['connection_managers']:
            f.write(f"  - {conn['object_name']} ({conn['creation_name']})\n")
        f.write("\n")
        
        f.write("Tasks:\n")
        for task in analysis['tasks']:
            f.write(f"  - {task['object_name']} ({task['task_type']})\n")
            if task['description']:
                f.write(f"    Description: {task['description']}\n")
        f.write("\n")
        
        f.write("Data Flows:\n")
        for flow in analysis['data_flows']:
            f.write(f"  - {flow['object_name']}\n")
            for comp in flow['components']:
                f.write(f"    - Component: {comp['object_name']} ({comp['component_class_id']})\n")
        f.write("\n")


if __name__ == "__main__":
    main()