"""
Auto-Documentation Generation for SSIS Packages
This module automatically generates comprehensive documentation for 
SSIS packages based on requirements and generated components.
"""

import json
import xml.etree.ElementTree as ET
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import re


@dataclass
class DocumentationSection:
    """Represents a section of documentation"""
    title: str
    content: str
    level: int  # Heading level (1-6)


@dataclass
class BusinessRequirement:
    """Represents the business requirement that led to the SSIS package"""
    original_text: str
    extracted_entities: Dict[str, List[str]]
    purpose: str
    stakeholders: List[str]
    data_sources: List[str]
    data_destinations: List[str]
    business_rules: List[str]


@dataclass
class TechnicalSpecification:
    """Technical details of the SSIS package"""
    package_name: str
    connection_managers: List[Dict[str, str]]
    data_flow_tasks: List[Dict[str, str]]
    control_flow_tasks: List[Dict[str, str]]
    variables: List[Dict[str, str]]
    parameters: List[Dict[str, str]]
    precedence_constraints: List[Dict[str, str]]
    configurations: List[Dict[str, str]]


class DocumentationGenerator:
    """
    Generator for creating auto-documentation from SSIS packages and requirements
    """
    
    def __init__(self):
        self.namespace = {'dts': 'www.microsoft.com/SqlServer/Dts'}
    
    def generate_documentation(self, requirement_text: str, package_xml: str = None) -> str:
        """
        Generate comprehensive documentation from requirement and optional package XML.
        
        Args:
            requirement_text: Original natural language requirement
            package_xml: Optional SSIS package XML for technical details
            
        Returns:
            Complete documentation in Markdown format
        """
        # Parse the requirement to extract business information
        business_req = self._extract_business_requirement(requirement_text)
        
        # If package XML is provided, extract technical specifications
        tech_spec = None
        if package_xml:
            tech_spec = self._extract_technical_specification(package_xml)
        
        # Generate the complete documentation
        documentation = self._create_documentation(business_req, tech_spec)
        
        return documentation
    
    def _extract_business_requirement(self, requirement_text: str) -> BusinessRequirement:
        """
        Extract business-level information from the requirement text.
        """
        # Extract entities using pattern matching
        entities = {
            'tables': self._extract_entities_by_pattern(requirement_text, r'(?:from|to|source|destination)\s+([A-Za-z_][A-Za-z0-9_.]*)'),
            'columns': self._extract_entities_by_pattern(requirement_text, r'(?:columns?|fields?)\s+([A-Za-z0-9_,\s]+?)(?:\s+from|\s+to|\s+where|\s+and|\.|$)'),
            'databases': self._extract_entities_by_pattern(requirement_text, r'(?:from|to|in)\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:database|db|system)'),
            'transformations': self._extract_entities_by_pattern(requirement_text, r'(?:convert|transform|calculate|aggregate|join|clean|format)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+to|\s+from|\.|$)'),
        }
        
        # Clean up the entities
        for key, value_list in entities.items():
            entities[key] = [item.strip() for sublist in 
                            [re.split(r'[,\s]+', item) for item in value_list if item.strip()] 
                            for item in sublist if item.strip()]
        
        # Determine purpose from the requirement
        purpose = self._determine_purpose(requirement_text)
        
        # Identify stakeholders (this would come from a requirements management system in real implementation)
        stakeholders = ["Business Analyst", "Data Engineer", "Database Administrator"]
        
        # Extract data sources and destinations
        data_sources = entities.get('tables', [])[:1]  # First table as source
        data_destinations = entities.get('tables', [])[-1:] if entities.get('tables') else []  # Last table as destination
        
        # Extract business rules
        business_rules = self._extract_business_rules(requirement_text)
        
        return BusinessRequirement(
            original_text=requirement_text,
            extracted_entities=entities,
            purpose=purpose,
            stakeholders=stakeholders,
            data_sources=data_sources,
            data_destinations=data_destinations,
            business_rules=business_rules
        )
    
    def _extract_entities_by_pattern(self, text: str, pattern: str) -> List[str]:
        """Extract entities using a regex pattern."""
        matches = re.findall(pattern, text, re.IGNORECASE)
        return matches
    
    def _determine_purpose(self, text: str) -> str:
        """Determine the business purpose from the requirement text."""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['report', 'dashboard', 'analytics', 'analysis']):
            return "Reporting and analytics data transfer"
        elif any(word in text_lower for word in ['backup', 'archive', 'historical']):
            return "Data archival and backup"
        elif any(word in text_lower for word in ['sync', 'synchronize', 'replicate']):
            return "Data synchronization"
        elif any(word in text_lower for word in ['transform', 'convert', 'enrich']):
            return "Data transformation and enrichment"
        elif any(word in text_lower for word in ['consolidate', 'integrate', 'merge']):
            return "Data consolidation and integration"
        else:
            return "Data movement and processing"
    
    def _extract_business_rules(self, text: str) -> List[str]:
        """Extract business rules from the requirement text."""
        rules = []
        
        # Look for conditions and filters
        condition_matches = re.findall(r'(?:where|if|when|provided|only|except)\s+([A-Za-z0-9_=<>!\s]+?)(?:\s+and|\s+or|\.|$)', text, re.IGNORECASE)
        for match in condition_matches:
            if match.strip():
                rules.append(f"Filter condition: {match.strip()}")
        
        # Look for transformations
        transform_matches = re.findall(r'(?:calculate|compute|aggregate|sum|count|average)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+or|\.|$)', text, re.IGNORECASE)
        for match in transform_matches:
            if match.strip():
                rules.append(f"Calculation: {match.strip()}")
        
        # Look for validation rules
        validation_matches = re.findall(r'(?:validate|verify|check|ensure)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+or|\.|$)', text, re.IGNORECASE)
        for match in validation_matches:
            if match.strip():
                rules.append(f"Validation: {match.strip()}")
        
        return rules
    
    def _extract_technical_specification(self, package_xml: str) -> TechnicalSpecification:
        """
        Extract technical specifications from SSIS package XML.
        """
        try:
            root = ET.fromstring(package_xml)
        except ET.ParseError:
            # If XML is invalid, return empty spec
            return TechnicalSpecification(
                package_name="Invalid Package",
                connection_managers=[],
                data_flow_tasks=[],
                control_flow_tasks=[],
                variables=[],
                parameters=[],
                precedence_constraints=[],
                configurations=[]
            )
        
        # Extract package name
        package_name = "Generated_SSIS_Package"  # Would get from actual package property in real implementation
        
        # Extract connection managers
        connection_managers = []
        cm_elements = root.findall('.//dts:ConnectionManager', self.namespace)
        for cm in cm_elements:
            cm_info = {
                'name': cm.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'type': cm.get(f'{{{self.namespace["dts"]}}}CreationName', 'Unknown'),
                'uid': cm.get(f'{{{self.namespace["dts"]}}}ObjectUID', 'Unknown')
            }
            connection_managers.append(cm_info)
        
        # Extract data flow tasks
        data_flow_tasks = []
        df_elements = root.findall('.//dts:Pipeline', self.namespace)
        for df in df_elements:
            df_info = {
                'name': df.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'uid': df.get(f'{{{self.namespace["dts"]}}}ObjectUID', 'Unknown')
            }
            data_flow_tasks.append(df_info)
        
        # Extract control flow tasks
        control_flow_tasks = []
        task_elements = root.findall('.//dts:Task', self.namespace)
        for task in task_elements:
            task_info = {
                'name': task.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'type': task.get(f'{{{self.namespace["dts"]}}}TaskType', 'Unknown'),
                'uid': task.get(f'{{{self.namespace["dts"]}}}ObjectUID', 'Unknown')
            }
            control_flow_tasks.append(task_info)
        
        # Extract variables
        variables = []
        var_elements = root.findall('.//dts:Variable', self.namespace)
        for var in var_elements:
            var_info = {
                'name': var.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown'),
                'type': var.get(f'{{{self.namespace["dts"]}}}DataType', 'Unknown'),
                'namespace': var.get(f'{{{self.namespace["dts"]}}}Namespace', 'Unknown')
            }
            variables.append(var_info)
        
        # Extract parameters
        parameters = []
        param_elements = root.findall('.//dts:ParameterInfo', self.namespace)
        for param in param_elements:
            param_info = {
                'name': param.get('ParameterName', 'Unknown'),
                'type': param.get('DataType', 'Unknown'),
                'required': param.get(f'{{{self.namespace["dts"]}}}Required', 'Unknown'),
                'readonly': param.get(f'{{{self.namespace["dts"]}}}ReadOnly', 'Unknown')
            }
            parameters.append(param_info)
        
        return TechnicalSpecification(
            package_name=package_name,
            connection_managers=connection_managers,
            data_flow_tasks=data_flow_tasks,
            control_flow_tasks=control_flow_tasks,
            variables=variables,
            parameters=parameters,
            precedence_constraints=[],  # Would extract these in a full implementation
            configurations=[]  # Would extract these in a full implementation
        )
    
    def _create_documentation(self, business_req: BusinessRequirement, tech_spec: TechnicalSpecification = None) -> str:
        """
        Create the complete documentation in Markdown format.
        """
        doc_parts = []
        
        # Title
        doc_parts.append(f"# SSIS Package Documentation")
        doc_parts.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc_parts.append("")  # Empty line
        
        # Business Requirement Section
        doc_parts.append(f"## Business Requirement")
        doc_parts.append(f"**Original Requirement:** {business_req.original_text}")
        doc_parts.append("")
        doc_parts.append(f"**Purpose:** {business_req.purpose}")
        doc_parts.append("")
        doc_parts.append(f"**Stakeholders:** {', '.join(business_req.stakeholders)}")
        doc_parts.append("")
        
        # Data Flow
        if business_req.data_sources:
            doc_parts.append(f"**Source Systems:** {', '.join(business_req.data_sources)}")
        if business_req.data_destinations:
            doc_parts.append(f"**Target Systems:** {', '.join(business_req.data_destinations)}")
        doc_parts.append("")
        
        # Business Rules
        if business_req.business_rules:
            doc_parts.append(f"**Business Rules:**")
            for rule in business_req.business_rules:
                doc_parts.append(f"- {rule}")
            doc_parts.append("")
        
        # Extracted Entities
        doc_parts.append(f"**Identified Entities:**")
        for entity_type, entities in business_req.extracted_entities.items():
            if entities:
                doc_parts.append(f"- {entity_type.title()}: {', '.join(entities)}")
        doc_parts.append("")
        
        # Technical Specification (if available)
        if tech_spec:
            doc_parts.append(f"## Technical Specification")
            
            # Package Info
            doc_parts.append(f"**Package Name:** {tech_spec.package_name}")
            doc_parts.append("")
            
            # Connection Managers
            doc_parts.append(f"### Connection Managers")
            for cm in tech_spec.connection_managers:
                doc_parts.append(f"- **{cm['name']}**: {cm['type']} ({cm['uid']})")
            doc_parts.append("")
            
            # Data Flow Tasks
            if tech_spec.data_flow_tasks:
                doc_parts.append(f"### Data Flow Tasks")
                for df in tech_spec.data_flow_tasks:
                    doc_parts.append(f"- **{df['name']}**: {df['uid']}")
                doc_parts.append("")
            
            # Control Flow Tasks
            if tech_spec.control_flow_tasks:
                doc_parts.append(f"### Control Flow Tasks")
                for task in tech_spec.control_flow_tasks:
                    doc_parts.append(f"- **{task['name']}**: {task['type']} ({task['uid']})")
                doc_parts.append("")
            
            # Variables
            if tech_spec.variables:
                doc_parts.append(f"### Variables")
                for var in tech_spec.variables:
                    doc_parts.append(f"- **{var['name']}**: {var['type']} ({var['namespace']})")
                doc_parts.append("")
            
            # Parameters
            if tech_spec.parameters:
                doc_parts.append(f"### Parameters")
                for param in tech_spec.parameters:
                    doc_parts.append(f"- **{param['name']}**: {param['type']} (Required: {param['required']}, Read Only: {param['readonly']})")
                doc_parts.append("")
        
        # Implementation Notes
        doc_parts.append(f"## Implementation Notes")
        doc_parts.append("This SSIS package was auto-generated from natural language requirements.")
        doc_parts.append("Review all connection strings and parameters before deployment.")
        doc_parts.append("")
        
        # Maintenance
        doc_parts.append(f"## Maintenance")
        doc_parts.append("- Regular monitoring of package execution is recommended")
        doc_parts.append("- Update connection strings if database locations change")
        doc_parts.append("- Review performance if data volumes increase significantly")
        doc_parts.append("")
        
        return "\n".join(doc_parts)
    
    def generate_business_summary(self, requirement_text: str) -> str:
        """
        Generate a business-friendly summary of the SSIS package.
        """
        business_req = self._extract_business_requirement(requirement_text)
        
        summary = []
        summary.append(f"## Business Summary")
        summary.append(f"**Purpose:** {business_req.purpose}")
        summary.append("")
        summary.append(f"**What this package does:**")
        summary.append(f"This package processes and transfers data as requested in the business requirement.")
        
        if business_req.data_sources and business_req.data_destinations:
            summary.append(f"It moves data from {business_req.data_sources[0] if business_req.data_sources else 'source system'} to {business_req.data_destinations[0] if business_req.data_destinations else 'target system'}.")
        
        if business_req.business_rules:
            summary.append(f"")
            summary.append(f"**Business Rules Applied:**")
            for rule in business_req.business_rules[:3]:  # Limit to first 3 rules
                summary.append(f"- {rule}")
        
        summary.append(f"")
        summary.append(f"**Key Entities:**")
        all_entities = []
        for entity_type, entities in business_req.extracted_entities.items():
            all_entities.extend(entities)
        
        if all_entities:
            summary.append(f"The package processes the following: {', '.join(all_entities[:5])}{'...' if len(all_entities) > 5 else ''}")
        
        return "\n".join(summary)


# Example usage and testing
if __name__ == "__main__":
    print("Auto-Documentation Generation for SSIS Packages")
    print("=" * 48)
    
    # Initialize the documentation generator
    doc_generator = DocumentationGenerator()
    
    # Sample requirement
    sample_requirement = "Extract customer data from the Customer table in ProductionDB to the Customer_Staging table in ReportingDB, including ID, Name, Email columns, where status is active. Transform email addresses to lowercase and validate format."
    
    # Sample SSIS package XML (simplified)
    sample_package_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:PackageParameter>
    <DTS:ParameterInfo ParameterName="BatchID" DataType="String" DTS:Required="0" DTS:ReadOnly="0">
      <DTS:ParameterValue>
      </DTS:ParameterValue>
    </DTS:ParameterInfo>
  </DTS:PackageParameter>
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnectionOLEDB">
          <DTS:ConnectionManagerHost>
            <DTS:ConnectionString>Data Source=localhost;Initial Catalog=ProductionDB;</DTS:ConnectionString>
          </DTS:ConnectionManagerHost>
        </DTS:ConnectionManager>
        <DTS:ConnectionManager DTS:ObjectUID="{73C59A2A-98CA-450C-B7DE-7ACDC828C224}" DTS:CreationName="OLEDB" DTS:ObjectName="DestinationConnectionOLEDB">
          <DTS:ConnectionManagerHost>
            <DTS:ConnectionString>Data Source=localhost;Initial Catalog=ReportingDB;</DTS:ConnectionString>
          </DTS:ConnectionManagerHost>
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{2C5D46D7-25CD-4A6A-B642-326D8220692D}" DTS:ObjectName="Data Flow Task">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{A5D24B8E-1C9A-4C5C-8B9E-6C6D7E8F9A0B}" DTS:ObjectName="Source - Customer">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{B6E35C9F-2D0B-5D6D-9C0F-7D7E8F9A0B1C}" DTS:ObjectName="Destination - Customer_Staging">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.DataTransformationServices.Wrap.SqlServer.DtsSqlTask, Microsoft.SqlServer.DtsSqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="SQL Task 1" DTS:TaskType="PackageTask.DtsSqlTask">
          <DTS:SqlTaskData>
            <DTS:SqlStatementSource>
              SELECT * FROM [Customer] WHERE [status] = 'active'
            </DTS:SqlStatementSource>
          </DTS:SqlTaskData>
        </DTS:Task>
      </DTS:Tasks>
      <DTS:Variables>
        <DTS:Variable DTS:Namespace="User" DTS:DataType="String" DTS:ObjectName="CurrentDate">
          <DTS:VariableValue>
          </DTS:VariableValue>
        </DTS:Variable>
      </DTS:Variables>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    print("\nStep 1: Generating comprehensive documentation...")
    
    # Generate full documentation
    full_doc = doc_generator.generate_documentation(sample_requirement, sample_package_xml)
    print("Full documentation generated successfully!")
    
    # Save to file
    with open("ssis_package_documentation.md", "w", encoding="utf-8") as f:
        f.write(full_doc)
    print("Documentation saved to 'ssis_package_documentation.md'")
    
    print("\nStep 2: Generating business summary...")
    
    # Generate business summary
    business_summary = doc_generator.generate_business_summary(sample_requirement)
    print("Business summary generated successfully!")
    
    # Combine with full documentation
    combined_doc = full_doc + "\n" + business_summary
    
    print("\nStep 3: Complete documentation preview...")
    print("=" * 50)
    print("\n".join(full_doc.split("\n")[:20]))  # First 20 lines as preview
    print("... (truncated for preview)")
    
    print(f"\nAuto-documentation generation system successfully implemented!")
    print("The system creates both technical and business-readable documentation for SSIS packages.")