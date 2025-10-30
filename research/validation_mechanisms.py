"""
Validation Mechanisms for Generated SSIS Packages
This module provides validation functionality to ensure generated SSIS packages
are syntactically correct and follow best practices.
"""

import xml.etree.ElementTree as ET
from typing import List, Dict, Tuple
from dataclasses import dataclass
from enum import Enum
import re


@dataclass
class ValidationResult:
    """Represents the result of a validation operation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    suggestions: List[str]


class ValidationType(Enum):
    """Types of validations"""
    SYNTAX = "syntax"
    STRUCTURE = "structure"
    BEST_PRACTICES = "best_practices"
    CONNECTIONS = "connections"
    DATA_FLOW = "data_flow"


class SSISValidator:
    """Validator for SSIS packages"""
    
    def __init__(self):
        self.namespace = {'dts': 'www.microsoft.com/SqlServer/Dts'}
    
    def validate_package(self, package_xml: str) -> ValidationResult:
        """
        Validate an SSIS package XML string.
        
        Args:
            package_xml: XML string of the SSIS package
            
        Returns:
            ValidationResult containing validation results
        """
        errors = []
        warnings = []
        suggestions = []
        
        try:
            # Parse the XML to check for basic syntax validity
            root = ET.fromstring(package_xml)
        except ET.ParseError as e:
            errors.append(f"XML syntax error: {str(e)}")
            return ValidationResult(False, errors, warnings, suggestions)
        
        # Perform various validation checks
        self._validate_syntax(root, errors, warnings)
        self._validate_structure(root, errors, warnings)
        self._validate_connections(root, errors, warnings)
        self._validate_data_flow(root, errors, warnings, suggestions)
        self._validate_best_practices(root, warnings, suggestions)
        
        is_valid = len(errors) == 0
        return ValidationResult(is_valid, errors, warnings, suggestions)
    
    def _validate_syntax(self, root: ET.Element, errors: List[str], warnings: List[str]):
        """Validate basic XML syntax and SSIS-specific syntax"""
        # Check for required root element
        if not root.tag.endswith('Executable') or 'DTS:' not in root.tag:
            errors.append("Root element must be DTS:Executable")
        
        # Check for proper namespace declarations
        has_dts_namespace = 'www.microsoft.com/SqlServer/Dts' in root.attrib.get('xmlns:DTS', '')
        if not has_dts_namespace:
            errors.append("Missing or incorrect DTS namespace declaration")
    
    def _validate_structure(self, root: ET.Element, errors: List[str], warnings: List[str]):
        """Validate the overall structure of the SSIS package"""
        # Check for required sections
        # Use the full namespace format for searching
        dts_namespace = self.namespace["dts"]
        ns_prefix = f"{{{dts_namespace}}}"
        
        required_sections = [f"{ns_prefix}Executables", f"{ns_prefix}PackageParameter"]
        
        for section in required_sections:
            if not root.find(f".//{section}"):
                warnings.append(f"Recommended section missing: {section.split('}')[1]}")
        
        # Validate connection managers
        connection_managers = root.findall(f".//{ns_prefix}ConnectionManager")
        for cm in connection_managers:
            object_uid = cm.get(f'{{{dts_namespace}}}ObjectUID')
            if not object_uid or not object_uid.startswith('{') or not object_uid.endswith('}'):
                obj_name_key = f'{{{dts_namespace}}}ObjectName'
                obj_name = cm.get(obj_name_key, 'Unknown')
                errors.append(f"Invalid ObjectUID format in connection manager: {obj_name}")
    
    def _validate_connections(self, root: ET.Element, errors: List[str], warnings: List[str]):
        """Validate connection-related elements"""
        dts_namespace = self.namespace["dts"]
        ns_prefix = f"{{{dts_namespace}}}"
        
        # Check for properly formatted connection strings
        connection_managers = root.findall(f".//{ns_prefix}ConnectionManager")
        for cm in connection_managers:
            connection_host = cm.find(f".//{ns_prefix}ConnectionManagerHost")
            if connection_host is not None:
                connection_string = connection_host.find(f".//{ns_prefix}ConnectionString")
                if connection_string is not None and connection_string.text:
                    conn_str = connection_string.text.strip()
                    if not conn_str:
                        obj_name_key = f'{{{dts_namespace}}}ObjectName'
                        obj_name = cm.get(obj_name_key, 'Unknown')
                        warnings.append(f"Empty connection string in: {obj_name}")
    
    def _validate_data_flow(self, root: ET.Element, errors: List[str], warnings: List[str], suggestions: List[str]):
        """Validate data flow components"""
        # Find all data flow tasks (pipelines)
        dts_namespace = self.namespace["dts"]
        ns_prefix = f"{{{dts_namespace}}}"
        
        pipelines = root.findall(f".//{ns_prefix}Pipeline")
        
        for pipeline in pipelines:
            # Check for proper component structure
            components = pipeline.findall(f".//{ns_prefix}ComponentMetaData")
            
            for component in components:
                obj_name_key = f'{{{dts_namespace}}}ObjectName'
                comp_name = component.get(obj_name_key, 'Unknown')
                comp_class_key = f'{{{dts_namespace}}}ComponentClassID'
                comp_class = component.get(comp_class_key, '')
                
                # Check for source components having output paths
                if 'source' in comp_class.lower():
                    output_paths = component.findall(f".//{ns_prefix}OutputPath")
                    if len(output_paths) == 0:
                        errors.append(f"Source component '{comp_name}' has no output paths")
                
                # Check for destination components having input paths
                elif 'destination' in comp_class.lower():
                    input_paths = component.findall(f".//{ns_prefix}InputPath")
                    if len(input_paths) == 0:
                        errors.append(f"Destination component '{comp_name}' has no input paths")
    
    def _validate_best_practices(self, root: ET.Element, warnings: List[str], suggestions: List[str]):
        """Validate adherence to SSIS best practices"""
        dts_namespace = self.namespace["dts"]
        ns_prefix = f"{{{dts_namespace}}}"
        
        # Check for existence of logging configuration
        logging_section = root.find(f".//{ns_prefix}LogProviders")
        if logging_section is not None and len(logging_section) == 0:
            suggestions.append("Consider adding logging configuration to track package execution")
        
        # Check for error handling (Event Handlers)
        event_handlers = root.findall(f".//{ns_prefix}EventHandler")
        if len(event_handlers) == 0:
            suggestions.append("Consider adding event handlers for error handling and logging")
        
        # Check for variable usage in connection strings (security)
        connection_managers = root.findall(f".//{ns_prefix}ConnectionManager")
        for cm in connection_managers:
            connection_host = cm.find(f".//{ns_prefix}ConnectionManagerHost")
            if connection_host is not None:
                connection_string = connection_host.find(f".//{ns_prefix}ConnectionString")
                if connection_string is not None and connection_string.text:
                    if 'password=' in connection_string.text.lower():
                        warnings.append("Connection string contains embedded password, consider using variables or secure storage")
    
    def validate_package_file(self, file_path: str) -> ValidationResult:
        """
        Validate an SSIS package from a file path.
        
        Args:
            file_path: Path to the SSIS package file (.dtsx)
            
        Returns:
            ValidationResult containing validation results
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                package_xml = f.read()
            return self.validate_package(package_xml)
        except FileNotFoundError:
            return ValidationResult(False, [f"File not found: {file_path}"], [], [])
        except Exception as e:
            return ValidationResult(False, [f"Error reading file: {str(e)}"], [], [])


class ValidationReporter:
    """Generates reports based on validation results"""
    
    def generate_report(self, result: ValidationResult, package_name: str = "Unknown") -> str:
        """
        Generate a validation report as a formatted string.
        
        Args:
            result: ValidationResult object
            package_name: Name of the package being validated
            
        Returns:
            Formatted validation report
        """
        report = []
        report.append(f"SSIS Package Validation Report for: {package_name}")
        report.append("=" * 50)
        
        status = "PASS" if result.is_valid else "FAIL"
        report.append(f"Overall Status: {status}")
        report.append("")
        
        # Errors
        report.append(f"Errors ({len(result.errors)}):")
        if result.errors:
            for i, error in enumerate(result.errors, 1):
                report.append(f"  {i}. {error}")
        else:
            report.append("  None")
        report.append("")
        
        # Warnings
        report.append(f"Warnings ({len(result.warnings)}):")
        if result.warnings:
            for i, warning in enumerate(result.warnings, 1):
                report.append(f"  {i}. {warning}")
        else:
            report.append("  None")
        report.append("")
        
        # Suggestions
        report.append(f"Suggestions ({len(result.suggestions)}):")
        if result.suggestions:
            for i, suggestion in enumerate(result.suggestions, 1):
                report.append(f"  {i}. {suggestion}")
        else:
            report.append("  None")
        report.append("")
        
        # Summary
        report.append("Summary:")
        report.append(f"  Total Issues: {len(result.errors)} errors, {len(result.warnings)} warnings")
        report.append(f"  Recommendations: {len(result.suggestions)} suggestions for improvement")
        
        return "\n".join(report)
    
    def save_report(self, result: ValidationResult, file_path: str, package_name: str = "Unknown"):
        """
        Save the validation report to a file.
        
        Args:
            result: ValidationResult object
            file_path: Path to save the report
            package_name: Name of the package being validated
        """
        report = self.generate_report(result, package_name)
        with open(file_path, 'w', encoding='utf-8', errors='replace') as f:
            f.write(report)


def main():
    """Main function to demonstrate validation functionality"""
    print("SSIS Package Validation Framework Demo")
    print("=" * 50)
    
    # Initialize the validator and reporter
    validator = SSISValidator()
    reporter = ValidationReporter()
    
    # Example SSIS package XML (simplified)
    sample_package_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:PackageParameter>
  </DTS:PackageParameter>
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnectionOLEDB">
          <DTS:ConnectionManagerHost>
            <DTS:ConnectionString>Data Source=localhost;Initial Catalog=TestDB;Provider=SQLNCLI11.1;Integrated Security=SSPI;</DTS:ConnectionString>
          </DTS:ConnectionManagerHost>
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{2C5D46D7-25CD-4A6A-B642-326D8220692D}" DTS:ObjectName="Data Flow Task">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{A5D24B8E-1C9A-4C5C-8B9E-6C6D7E8F9A0B}" DTS:ObjectName="Source - Table1">
            <DTS:OutputPathCollection>
              <DTS:OutputPath DTS:InputPathID="{B6E35C9F-2D0B-5D6D-9C0F-7D7E8F9A0B1C}" DTS:ObjectUID="{B6E35C9F-2D0B-5D6D-9C0F-7D7E8F9A0B1C}" DTS:ObjectName="Output">
                <DTS:OutputColumn>
                  <DTS:Name>Column1</DTS:Name>
                  <DTS:DataType>8</DTS:DataType>
                </DTS:OutputColumn>
              </DTS:OutputPath>
            </DTS:OutputPathCollection>
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{B6E35C9F-2D0B-5D6D-9C0F-7D7E8F9A0B1C}" DTS:ObjectName="Destination - Table2">
            <DTS:InputPathCollection>
              <DTS:InputPath DTS:ObjectUID="{A5D24B8E-1C9A-4C5C-8B9E-6C6D7E8F9A0B}" DTS:ObjectName="Input">
              </DTS:InputPath>
            </DTS:InputPathCollection>
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="SQL Task 1" DTS:TaskType="PackageTask.DtsSqlTask">
          <DTS:SqlTaskData>
            <DTS:SqlStatementSource>
              SELECT * FROM [SourceTable]
            </DTS:SqlStatementSource>
          </DTS:SqlTaskData>
        </DTS:Task>
      </DTS:Tasks>
      <DTS:LogProviders>
      </DTS:LogProviders>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    # Validate the sample package
    result = validator.validate_package(sample_package_xml)
    
    # Generate and display the report
    report = reporter.generate_report(result, "SamplePackage")
    print(report)
    
    # Save the report to a file
    reporter.save_report(result, "validation_report.txt", "SamplePackage")
    print("Validation report saved as 'validation_report.txt'")
    
    print(f"\nValidation framework successfully demonstrated!")
    print("The framework can validate SSIS packages for syntax, structure,")
    print("and best practice compliance.")


if __name__ == "__main__":
    main()