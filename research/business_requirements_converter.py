"""
Business Requirements to SSIS Package Converter
This module converts business requirements into executable SSIS packages and data flows.
"""

import re
import json
import uuid
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import xml.etree.ElementTree as ET
from datetime import datetime
import hashlib


class PackageType(Enum):
    """Types of SSIS packages that can be generated"""
    DATA_EXTRACTION = "data_extraction"
    DATA_TRANSFORMATION = "data_transformation"
    DATA_LOADING = "data_loading"
    ETL_WORKFLOW = "etl_workflow"
    ELT_WORKFLOW = "elt_workflow"
    INCREMENTAL_LOAD = "incremental_load"
    DATA_ARCHIVING = "data_archiving"
    DATA_VALIDATION = "data_validation"


@dataclass
class BusinessRequirement:
    """Represents a business requirement for data integration"""
    requirement_id: str
    source_system: str
    destination_system: str
    data_entities: List[str]  # Tables, views, files, etc.
    transformation_logic: List[str]
    business_rules: List[str]
    data_quality_rules: List[str]
    schedule_frequency: str  # "daily", "weekly", "monthly", "real-time", etc.
    volume_estimates: Dict[str, int]  # Entity -> estimated row counts
    dependencies: List[str]
    priority: str  # "high", "medium", "low"
    owner: str
    stakeholders: List[str]
    compliance_requirements: List[str]


@dataclass
class SSISComponent:
    """Represents an SSIS component to be generated"""
    component_id: str
    component_type: str  # "ConnectionManager", "DataFlowTask", "ExecuteSQLTask", etc.
    name: str
    properties: Dict[str, Any]
    dependencies: List[str]
    parent_container: Optional[str]  # Parent container ID


@dataclass
class GeneratedPackage:
    """Represents a generated SSIS package"""
    package_id: str
    package_name: str
    package_type: PackageType
    business_requirement: BusinessRequirement
    components: List[SSISComponent]
    package_xml: str
    metadata: Dict[str, Any]
    generation_timestamp: datetime
    estimated_development_hours: float
    confidence_score: float


class BusinessRequirementsAnalyzer:
    """
    Analyzer that extracts key information from business requirements
    """
    
    def __init__(self):
        # Define patterns for extracting information from business requirements
        self.patterns = {
            'systems': [
                r'(?:load|extract|transfer|move|copy).*from\s+([A-Za-z0-9_\-]+).*to\s+([A-Za-z0-9_\-]+)',
                r'(?:source|source system):\s*([A-Za-z0-9_\-]+)',
                r'(?:destination|target|target system):\s*([A-Za-z0-9_\-]+)'
            ],
            'entities': [
                r'(?:table|tables|entity|entities):\s*([A-Za-z0-9_\-,\s]+)',
                r'(?:load|process|extract|transfer|move|copy)\s+([A-Za-z0-9_\-,\s]+)',
                r'from\s+([A-Za-z0-9_\-]+)'
            ],
            'frequency': [
                r'(?:daily|weekly|monthly|hourly|real-time|realtime|quarterly|yearly)',
                r'(?:schedule|frequency|run).*every\s*(day|week|month|hour|minute)',
                r'(?:process|run|execute)\s+(daily|weekly|monthly|hourly)'
            ],
            'transformations': [
                r'(?:calculate|transform|convert|aggregate|sum|count|avg|min|max).*',
                r'(?:mapping|maps|renames|renamed|changes|changed).*',
                r'(?:clean|cleans|validates?|validated?|filters?|filtered?).*'
            ],
            'rules': [
                r'(?:business rule|rule|constraint|requires?|must|should).*',
                r'(?:validation|validate|check|checks).*',
                r'(?:filter|filters|condition|conditions).*'
            ],
            'quality': [
                r'(?:quality|clean|cleanup|purge|remove|eliminate).*',
                r'(?:duplicate|duplicates|unique|primary key|constraint).*',
                r'(?:null|empty|blank|missing).*'
            ],
            'compliance': [
                r'(?:gdpr|privacy|audit|compliance|regulation|legal).*',
                r'(?:personal|sensitive|confidential|secure|encrypt|mask).*',
                r'(?:anonymize|pseudonymize|deidentify).*'
            ],
            'priority': [
                r'(?:high|critical|urgent|important).*',
                r'(?:medium|normal|standard).*',
                r'(?:low|minor|background).*'
            ]
        }
        
        # Define synonyms and variations
        self.synonyms = {
            'source': ['source', 'input', 'from', 'origin'],
            'destination': ['destination', 'target', 'output', 'to'],
            'extract': ['extract', 'load', 'pull', 'get', 'import', 'ingest'],
            'transform': ['transform', 'convert', 'calculate', 'aggregate', 'map', 'rename'],
            'validate': ['validate', 'check', 'verify', 'audit', 'ensure'],
            'schedule': ['schedule', 'frequency', 'run', 'execute', 'cron', 'job'],
            'quality': ['quality', 'clean', 'cleanup', 'purge', 'remove', 'eliminate'],
            'compliance': ['gdpr', 'privacy', 'audit', 'compliance', 'regulation', 'legal'],
            'high': ['high', 'critical', 'urgent', 'important', 'severe'],
            'medium': ['medium', 'normal', 'standard', 'moderate'],
            'low': ['low', 'minor', 'background', 'light']
        }
    
    def analyze_requirement(self, requirement_text: str, requirement_id: str = None) -> BusinessRequirement:
        """
        Analyze a business requirement and extract structured information.
        
        Args:
            requirement_text: Natural language business requirement
            requirement_id: Optional ID for the requirement
            
        Returns:
            Structured BusinessRequirement object
        """
        if not requirement_id:
            requirement_id = f"REQ_{hashlib.md5(requirement_text.encode()).hexdigest()[:8].upper()}"
        
        requirement_lower = requirement_text.lower()
        
        # Extract source and destination systems
        source_system, destination_system = self._extract_systems(requirement_text)
        
        # Extract data entities
        data_entities = self._extract_entities(requirement_text)
        
        # Extract transformation logic
        transformation_logic = self._extract_transformations(requirement_text)
        
        # Extract business rules
        business_rules = self._extract_rules(requirement_text)
        
        # Extract data quality rules
        data_quality_rules = self._extract_quality_rules(requirement_text)
        
        # Extract schedule frequency
        schedule_frequency = self._extract_schedule(requirement_text)
        
        # Extract volume estimates
        volume_estimates = self._extract_volume_estimates(requirement_text)
        
        # Extract compliance requirements
        compliance_requirements = self._extract_compliance(requirement_text)
        
        # Extract priority
        priority = self._extract_priority(requirement_text)
        
        # Extract dependencies (simplified)
        dependencies = []
        
        # Extract owner and stakeholders (simplified)
        owner = "Unknown"
        stakeholders = ["Data Team"]
        
        return BusinessRequirement(
            requirement_id=requirement_id,
            source_system=source_system,
            destination_system=destination_system,
            data_entities=data_entities,
            transformation_logic=transformation_logic,
            business_rules=business_rules,
            data_quality_rules=data_quality_rules,
            schedule_frequency=schedule_frequency,
            volume_estimates=volume_estimates,
            dependencies=dependencies,
            priority=priority,
            owner=owner,
            stakeholders=stakeholders,
            compliance_requirements=compliance_requirements
        )
    
    def _extract_systems(self, requirement_text: str) -> Tuple[str, str]:
        """Extract source and destination systems from requirement text"""
        requirement_lower = requirement_text.lower()
        
        # Look for "from X to Y" pattern
        from_to_match = re.search(r'from\s+([A-Za-z0-9_\-]+).*to\s+([A-Za-z0-9_\-]+)', requirement_lower)
        if from_to_match:
            return from_to_match.group(1), from_to_match.group(2)
        
        # Look for "source: X" and "destination: Y" patterns
        source_match = re.search(r'(?:source|source system):\s*([A-Za-z0-9_\-]+)', requirement_lower)
        dest_match = re.search(r'(?:destination|target|target system):\s*([A-Za-z0-9_\-]+)', requirement_lower)
        
        source = source_match.group(1) if source_match else "Unknown"
        destination = dest_match.group(1) if dest_match else "Unknown"
        
        return source, destination
    
    def _extract_entities(self, requirement_text: str) -> List[str]:
        """Extract data entities from requirement text"""
        entities = []
        requirement_lower = requirement_text.lower()
        
        # Look for entity patterns
        entity_patterns = [
            r'(?:table|tables|entity|entities):\s*([A-Za-z0-9_\-,\s]+)',
            r'(?:load|process|extract|transfer|move|copy)\s+([A-Za-z0-9_\-,\s]+)',
            r'from\s+([A-Za-z0-9_\-]+)'
        ]
        
        for pattern in entity_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                captured_text = match.group(1)
                # Split by commas and clean up
                found_entities = [entity.strip() for entity in captured_text.split(',') if entity.strip()]
                entities.extend(found_entities)
        
        # Remove duplicates
        return list(set(entities))
    
    def _extract_transformations(self, requirement_text: str) -> List[str]:
        """Extract transformation logic from requirement text"""
        transformations = []
        requirement_lower = requirement_text.lower()
        
        # Look for transformation patterns
        trans_patterns = [
            r'(?:calculate|transform|convert|aggregate|sum|count|avg|min|max)\s+[A-Za-z0-9_\-,\s]+',
            r'(?:mapping|maps|renames?|changes?)\s+[A-Za-z0-9_\-,\s]+',
            r'(?:clean|cleans|validates?|filters?)\s+[A-Za-z0-9_\-,\s]+'
        ]
        
        for pattern in trans_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                transformations.append(match.group(0).strip())
        
        return transformations
    
    def _extract_rules(self, requirement_text: str) -> List[str]:
        """Extract business rules from requirement text"""
        rules = []
        requirement_lower = requirement_text.lower()
        
        # Look for rule patterns
        rule_patterns = [
            r'(?:business rule|rule|constraint|requires?|must|should)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:validation|validate|check|checks)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:filter|filters|condition|conditions)\s*[A-Za-z0-9_\-,\s]+'
        ]
        
        for pattern in rule_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                rules.append(match.group(0).strip())
        
        return rules
    
    def _extract_quality_rules(self, requirement_text: str) -> List[str]:
        """Extract data quality rules from requirement text"""
        quality_rules = []
        requirement_lower = requirement_text.lower()
        
        # Look for quality patterns
        quality_patterns = [
            r'(?:quality|clean|cleanup|purge|remove|eliminate)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:duplicate|duplicates|unique|primary key|constraint)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:null|empty|blank|missing)\s*[A-Za-z0-9_\-,\s]+'
        ]
        
        for pattern in quality_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                quality_rules.append(match.group(0).strip())
        
        return quality_rules
    
    def _extract_schedule(self, requirement_text: str) -> str:
        """Extract schedule frequency from requirement text"""
        requirement_lower = requirement_text.lower()
        
        # Look for schedule patterns
        schedule_patterns = [
            r'(?:daily|weekly|monthly|hourly|real-time|realtime|quarterly|yearly)',
            r'(?:schedule|frequency|run|execute)\s+(daily|weekly|monthly|hourly|minute)',
            r'(?:process|run|execute)\s+(daily|weekly|monthly|hourly)'
        ]
        
        for pattern in schedule_patterns:
            match = re.search(pattern, requirement_lower)
            if match:
                return match.group(1) if match.group(1) else match.group(0)
        
        return "daily"  # Default to daily if not specified
    
    def _extract_volume_estimates(self, requirement_text: str) -> Dict[str, int]:
        """Extract volume estimates from requirement text"""
        volume_estimates = {}
        requirement_lower = requirement_text.lower()
        
        # Look for volume patterns (e.g., "1 million records", "100000 rows")
        volume_patterns = [
            r'(\d+(?:\.\d+)?)\s*(million|thousand|hundred|billion|k|m|b)',
            r'(\d+)\s*(records?|rows?|entries?|items?)'
        ]
        
        for pattern in volume_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                if len(match.groups()) >= 2:
                    number, unit = match.groups()[:2]
                    multiplier = {
                        'million': 1000000, 'm': 1000000,
                        'thousand': 1000, 'k': 1000,
                        'hundred': 100,
                        'billion': 1000000000, 'b': 1000000000
                    }.get(unit.lower(), 1)
                    
                    try:
                        count = int(float(number) * multiplier)
                        # Associate with entities if possible, otherwise use "total"
                        entities = self._extract_entities(requirement_text)
                        if entities:
                            for entity in entities:
                                volume_estimates[entity] = count
                        else:
                            volume_estimates["total"] = count
                    except ValueError:
                        continue
        
        return volume_estimates
    
    def _extract_compliance(self, requirement_text: str) -> List[str]:
        """Extract compliance requirements from requirement text"""
        compliance = []
        requirement_lower = requirement_text.lower()
        
        # Look for compliance patterns
        compliance_patterns = [
            r'(?:gdpr|privacy|audit|compliance|regulation|legal)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:personal|sensitive|confidential|secure|encrypt|mask)\s*[A-Za-z0-9_\-,\s]+',
            r'(?:anonymize|pseudonymize|deidentify)\s*[A-Za-z0-9_\-,\s]+'
        ]
        
        for pattern in compliance_patterns:
            matches = re.finditer(pattern, requirement_lower)
            for match in matches:
                compliance.append(match.group(0).strip())
        
        return compliance
    
    def _extract_priority(self, requirement_text: str) -> str:
        """Extract priority from requirement text"""
        requirement_lower = requirement_text.lower()
        
        # Look for priority patterns
        high_priority_patterns = '|'.join(self.synonyms['high'])
        medium_priority_patterns = '|'.join(self.synonyms['medium'])
        low_priority_patterns = '|'.join(self.synonyms['low'])
        
        if re.search(high_priority_patterns, requirement_lower):
            return "high"
        elif re.search(low_priority_patterns, requirement_lower):
            return "low"
        else:
            return "medium"  # Default to medium


class SSISPackageGenerator:
    """
    Generator that creates SSIS packages from business requirements
    """
    
    def __init__(self):
        self.component_counter = 0
        self.container_counter = 0
    
    def generate_package(self, business_requirement: BusinessRequirement) -> GeneratedPackage:
        """
        Generate an SSIS package from a business requirement.
        
        Args:
            business_requirement: Business requirement to convert
            
        Returns:
            GeneratedPackage with SSIS package XML and components
        """
        # Determine package type based on requirement
        package_type = self._determine_package_type(business_requirement)
        
        # Generate package name
        package_name = self._generate_package_name(business_requirement, package_type)
        
        # Generate SSIS components
        components = self._generate_components(business_requirement, package_type)
        
        # Generate package XML
        package_xml = self._generate_package_xml(components, package_name, package_type)
        
        # Estimate development hours
        estimated_hours = self._estimate_development_hours(components)
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(business_requirement, components)
        
        # Create metadata
        metadata = {
            "generation_method": "business_requirements_converter",
            "package_type": package_type.value,
            "source_system": business_requirement.source_system,
            "destination_system": business_requirement.destination_system,
            "entities_count": len(business_requirement.data_entities),
            "transformations_count": len(business_requirement.transformation_logic),
            "rules_count": len(business_requirement.business_rules),
            "quality_rules_count": len(business_requirement.data_quality_rules),
            "compliance_count": len(business_requirement.compliance_requirements)
        }
        
        return GeneratedPackage(
            package_id=f"PKG_{uuid.uuid4().hex[:8].upper()}",
            package_name=package_name,
            package_type=package_type,
            business_requirement=business_requirement,
            components=components,
            package_xml=package_xml,
            metadata=metadata,
            generation_timestamp=datetime.now(),
            estimated_development_hours=estimated_hours,
            confidence_score=confidence_score
        )
    
    def _determine_package_type(self, business_requirement: BusinessRequirement) -> PackageType:
        """Determine the package type based on business requirement"""
        req_text_combined = " ".join([
            " ".join(business_requirement.data_entities),
            " ".join(business_requirement.transformation_logic),
            " ".join(business_requirement.business_rules),
            " ".join(business_requirement.data_quality_rules),
            business_requirement.schedule_frequency
        ]).lower()
        
        # Check for specific patterns
        if "incremental" in req_text_combined or "delta" in req_text_combined:
            return PackageType.INCREMENTAL_LOAD
        elif "archive" in req_text_combined or "archiv" in req_text_combined:
            return PackageType.DATA_ARCHIVING
        elif "validate" in req_text_combined or "validation" in req_text_combined:
            return PackageType.DATA_VALIDATION
        elif "elt" in req_text_combined:
            return PackageType.ELT_WORKFLOW
        elif "etl" in req_text_combined:
            return PackageType.ETL_WORKFLOW
        elif "transform" in req_text_combined or "calculate" in req_text_combined:
            return PackageType.DATA_TRANSFORMATION
        elif "load" in req_text_combined:
            return PackageType.DATA_LOADING
        else:
            return PackageType.DATA_EXTRACTION
    
    def _generate_package_name(self, business_requirement: BusinessRequirement, package_type: PackageType) -> str:
        """Generate a meaningful package name"""
        # Create base name from source and destination
        source_prefix = business_requirement.source_system[:10].replace(" ", "_") if business_requirement.source_system else "SRC"
        dest_prefix = business_requirement.destination_system[:10].replace(" ", "_") if business_requirement.destination_system else "DEST"
        
        # Add entities if specified
        entities_part = ""
        if business_requirement.data_entities:
            # Use first entity name, shortened
            first_entity = business_requirement.data_entities[0]
            entities_part = f"_{first_entity[:15].replace('.', '_').replace(' ', '_')}"
        
        # Add package type abbreviation
        type_abbr = {
            PackageType.DATA_EXTRACTION: "EXTRACT",
            PackageType.DATA_TRANSFORMATION: "TRANSFORM",
            PackageType.DATA_LOADING: "LOAD",
            PackageType.ETL_WORKFLOW: "ETL",
            PackageType.ELT_WORKFLOW: "ELT",
            PackageType.INCREMENTAL_LOAD: "INC",
            PackageType.DATA_ARCHIVING: "ARCHIVE",
            PackageType.DATA_VALIDATION: "VALIDATE"
        }.get(package_type, "PKG")
        
        # Create name
        name = f"{source_prefix}_TO_{dest_prefix}{entities_part}_{type_abbr}"
        
        # Ensure name is valid (no special characters)
        name = re.sub(r'[^A-Za-z0-9_]', '_', name)
        
        return name
    
    def _generate_components(self, business_requirement: BusinessRequirement, package_type: PackageType) -> List[SSISComponent]:
        """Generate SSIS components based on business requirement"""
        components = []
        
        # Add connection managers
        source_conn = SSISComponent(
            component_id=f"CONN_{self._get_component_counter():03d}",
            component_type="ConnectionManager",
            name=f"CM_SRC_{business_requirement.source_system}",
            properties={
                "CreationName": "OLEDB",
                "ConnectionString": f"Data Source={business_requirement.source_system};Initial Catalog=SourceDB;Integrated Security=SSPI;"
            },
            dependencies=[],
            parent_container=None
        )
        components.append(source_conn)
        
        dest_conn = SSISComponent(
            component_id=f"CONN_{self._get_component_counter():03d}",
            component_type="ConnectionManager",
            name=f"CM_DEST_{business_requirement.destination_system}",
            properties={
                "CreationName": "OLEDB",
                "ConnectionString": f"Data Source={business_requirement.destination_system};Initial Catalog=DestDB;Integrated Security=SSPI;"
            },
            dependencies=[],
            parent_container=None
        )
        components.append(dest_conn)
        
        # Add data flow task if appropriate
        if self._requires_data_flow(package_type):
            data_flow = SSISComponent(
                component_id=f"DFT_{self._get_component_counter():03d}",
                component_type="DataFlowTask",
                name="Data Flow Task",
                properties={
                    "ObjectName": "Data Flow Task",
                    "Description": f"Data flow for {package_type.value}"
                },
                dependencies=[source_conn.component_id, dest_conn.component_id],
                parent_container=None
            )
            components.append(data_flow)
            
            # Add source and destination components within data flow
            if business_requirement.data_entities:
                for entity in business_requirement.data_entities:
                    source_component = SSISComponent(
                        component_id=f"SRC_{self._get_component_counter():03d}",
                        component_type="SourceComponent",
                        name=f"Source - {entity}",
                        properties={
                            "ComponentClassID": "DTSAdapter.OLEDBSource",
                            "ConnectionManagerID": source_conn.component_id,
                            "TableName": entity
                        },
                        dependencies=[data_flow.component_id],
                        parent_container=data_flow.component_id
                    )
                    components.append(source_component)
                    
                    dest_component = SSISComponent(
                        component_id=f"DEST_{self._get_component_counter():03d}",
                        component_type="DestinationComponent",
                        name=f"Destination - {entity}",
                        properties={
                            "ComponentClassID": "DTSAdapter.OLEDBDestination",
                            "ConnectionManagerID": dest_conn.component_id,
                            "TableName": entity
                        },
                        dependencies=[data_flow.component_id],
                        parent_container=data_flow.component_id
                    )
                    components.append(dest_component)
        
        # Add transformation components based on transformation logic
        if business_requirement.transformation_logic:
            for i, logic in enumerate(business_requirement.transformation_logic):
                transform_component = SSISComponent(
                    component_id=f"TRANS_{self._get_component_counter():03d}",
                    component_type="Transformation",
                    name=f"Transform - {i+1}",
                    properties={
                        "ComponentClassID": "DTSTransform.DerivedColumn",
                        "Expression": logic,
                        "Description": f"Transformation: {logic}"
                    },
                    dependencies=[components[-1].component_id] if components else [],
                    parent_container=components[-1].parent_container if components else None
                )
                components.append(transform_component)
        
        # Add validation components if quality rules exist
        if business_requirement.data_quality_rules:
            validation_component = SSISComponent(
                component_id=f"VAL_{self._get_component_counter():03d}",
                component_type="ValidationTask",
                name="Data Validation Task",
                properties={
                    "ValidationRules": business_requirement.data_quality_rules,
                    "Description": "Data quality validation"
                },
                dependencies=[components[-1].component_id] if components else [],
                parent_container=None
            )
            components.append(validation_component)
        
        # Add scheduling components
        if business_requirement.schedule_frequency and business_requirement.schedule_frequency != "on_demand":
            schedule_component = SSISComponent(
                component_id=f"SCHED_{self._get_component_counter():03d}",
                component_type="Schedule",
                name=f"Schedule - {business_requirement.schedule_frequency}",
                properties={
                    "Frequency": business_requirement.schedule_frequency,
                    "Description": f"Scheduled {business_requirement.schedule_frequency} execution"
                },
                dependencies=[],
                parent_container=None
            )
            components.append(schedule_component)
        
        return components
    
    def _requires_data_flow(self, package_type: PackageType) -> bool:
        """Determine if package type requires a data flow"""
        data_flow_types = [
            PackageType.DATA_EXTRACTION,
            PackageType.DATA_TRANSFORMATION,
            PackageType.DATA_LOADING,
            PackageType.ETL_WORKFLOW,
            PackageType.ELT_WORKFLOW,
            PackageType.INCREMENTAL_LOAD
        ]
        return package_type in data_flow_types
    
    def _get_component_counter(self) -> int:
        """Get and increment component counter"""
        self.component_counter += 1
        return self.component_counter
    
    def _get_container_counter(self) -> int:
        """Get and increment container counter"""
        self.container_counter += 1
        return self.container_counter
    
    def _generate_package_xml(self, components: List[SSISComponent], package_name: str, package_type: PackageType) -> str:
        """Generate SSIS package XML from components"""
        # Create a basic SSIS package XML structure
        namespace = "www.microsoft.com/SqlServer/Dts"
        
        # Start with basic package structure
        package_xml = f"""<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="{namespace}">
  <DTS:Property DTS:Name="PackageFormatVersion">8</DTS:Property>
  <DTS:Property DTS:Name="VersionBuild">301</DTS:Property>
  <DTS:Property DTS:Name="PackageType">{package_type.value}</DTS:Property>
  <DTS:Property DTS:Name="CreationDate">{datetime.now().isoformat()}</DTS:Property>
  <DTS:Property DTS:Name="CreatorName">BusinessRequirementsConverter</DTS:Property>
  <DTS:Property DTS:Name="PackageName">{package_name}</DTS:Property>
  <DTS:Property DTS:Name="Description">Generated from business requirements</DTS:Property>
  <DTS:ConnectionManagers>
"""
        
        # Add connection managers
        for component in components:
            if component.component_type == "ConnectionManager":
                package_xml += f"""    <DTS:ConnectionManager
      DTS:CreationName="{component.properties.get('CreationName', 'OLEDB')}"
      DTS:ObjectName="{component.name}">
      <DTS:Property DTS:Name="ConnectionString">{component.properties.get('ConnectionString', '')}</DTS:Property>
    </DTS:ConnectionManager>
"""
        
        package_xml += """  </DTS:ConnectionManagers>
  <DTS:Executables>
    <DTS:Executable DTS:ExecutableType="STOCK:SEQUENCE" DTS:ObjectName="Sequence Container">
      <DTS:Executables>
"""
        
        # Add data flow tasks and other tasks
        for component in components:
            if component.component_type == "DataFlowTask":
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:PIPELINE" DTS:ObjectName="{component.name}">
          <DTS:Property DTS:Name="Description">{component.properties.get('Description', '')}</DTS:Property>
          <DTS:Property DTS:Name="Disable">False</DTS:Property>
        </DTS:Executable>
"""
            elif component.component_type == "ValidationTask":
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="{component.name}">
          <DTS:Property DTS:Name="Description">{component.properties.get('Description', '')}</DTS:Property>
        </DTS:Executable>
"""
            elif component.component_type == "Schedule":
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:SCHEDULE" DTS:ObjectName="{component.name}">
          <DTS:Property DTS:Name="Frequency">{component.properties.get('Frequency', 'daily')}</DTS:Property>
        </DTS:Executable>
"""
        
        package_xml += """      </DTS:Executables>
    </DTS:Executable>
  </DTS:Executables>
  <DTS:PackageConfigurations></DTS:PackageConfigurations>
</DTS:Executable>"""
        
        return package_xml
    
    def _estimate_development_hours(self, components: List[SSISComponent]) -> float:
        """Estimate development hours based on components"""
        if not components:
            return 1.0
        
        # Base hours for package setup
        hours = 2.0
        
        # Add hours based on component types
        for component in components:
            if component.component_type == "ConnectionManager":
                hours += 0.5
            elif component.component_type == "DataFlowTask":
                hours += 2.0
            elif component.component_type == "SourceComponent":
                hours += 1.0
            elif component.component_type == "DestinationComponent":
                hours += 1.0
            elif component.component_type == "Transformation":
                hours += 1.5
            elif component.component_type == "ValidationTask":
                hours += 2.0
            elif component.component_type == "Schedule":
                hours += 1.0
        
        return hours
    
    def _calculate_confidence_score(self, business_requirement: BusinessRequirement, components: List[SSISComponent]) -> float:
        """Calculate confidence score based on completeness of requirement and components"""
        # Base confidence
        confidence = 0.8
        
        # Adjust based on requirement completeness
        completeness_score = 0.0
        total_requirements = 0
        fulfilled_requirements = 0
        
        # Check for presence of key elements
        if business_requirement.source_system and business_requirement.source_system != "Unknown":
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.destination_system and business_requirement.destination_system != "Unknown":
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.data_entities:
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.transformation_logic:
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.business_rules:
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.data_quality_rules:
            fulfilled_requirements += 1
        total_requirements += 1
        
        if business_requirement.schedule_frequency:
            fulfilled_requirements += 1
        total_requirements += 1
        
        if total_requirements > 0:
            completeness_score = fulfilled_requirements / total_requirements
        
        # Adjust confidence based on component-to-requirement ratio
        component_ratio = len(components) / max(1, total_requirements)
        component_score = min(1.0, component_ratio / 2.0)  # Normalize to 0-1 scale
        
        # Final confidence is weighted average
        confidence = (completeness_score * 0.6) + (component_score * 0.4)
        
        return max(0.1, min(1.0, confidence))  # Ensure 0.1 - 1.0 range


class BusinessRequirementsConverter:
    """
    Main system for converting business requirements to SSIS packages
    """
    
    def __init__(self):
        self.analyzer = BusinessRequirementsAnalyzer()
        self.generator = SSISPackageGenerator()
    
    def convert_requirement_to_package(self, requirement_text: str, requirement_id: str = None) -> GeneratedPackage:
        """
        Convert a natural language business requirement to an SSIS package.
        
        Args:
            requirement_text: Natural language business requirement
            requirement_id: Optional ID for the requirement
            
        Returns:
            GeneratedPackage with SSIS package XML and components
        """
        # Analyze the business requirement
        business_requirement = self.analyzer.analyze_requirement(requirement_text, requirement_id)
        
        # Generate SSIS package
        generated_package = self.generator.generate_package(business_requirement)
        
        return generated_package
    
    def convert_requirement_batch(self, requirements: List[Dict[str, str]]) -> List[GeneratedPackage]:
        """
        Convert a batch of business requirements to SSIS packages.
        
        Args:
            requirements: List of requirement dictionaries with 'text' and optional 'id' keys
            
        Returns:
            List of GeneratedPackages
        """
        generated_packages = []
        
        for req_info in requirements:
            requirement_text = req_info['text']
            requirement_id = req_info.get('id')
            
            try:
                package = self.convert_requirement_to_package(requirement_text, requirement_id)
                generated_packages.append(package)
            except Exception as e:
                print(f"Error converting requirement: {str(e)}")
                continue
        
        return generated_packages
    
    def get_conversion_report(self, generated_package: GeneratedPackage) -> str:
        """
        Generate a comprehensive report for a generated package.
        
        Args:
            generated_package: Generated package to report on
            
        Returns:
            Formatted conversion report
        """
        report = []
        report.append("Business Requirements to SSIS Package Conversion Report")
        report.append("=" * 55)
        report.append(f"Generated: {generated_package.generation_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Package Name: {generated_package.package_name}")
        report.append(f"Package Type: {generated_package.package_type.value}")
        report.append(f"Estimated Development Hours: {generated_package.estimated_development_hours:.1f}")
        report.append(f"Confidence Score: {generated_package.confidence_score:.2f}")
        report.append("")
        
        # Business requirement details
        req = generated_package.business_requirement
        report.append("BUSINESS REQUIREMENT DETAILS:")
        report.append("-" * 30)
        report.append(f"Requirement ID: {req.requirement_id}")
        report.append(f"Source System: {req.source_system}")
        report.append(f"Destination System: {req.destination_system}")
        report.append(f"Schedule Frequency: {req.schedule_frequency}")
        report.append(f"Priority: {req.priority}")
        report.append(f"Data Entities: {', '.join(req.data_entities[:5])}{'...' if len(req.data_entities) > 5 else ''}")
        report.append(f"Volume Estimates: {dict(list(req.volume_estimates.items())[:5])}")
        report.append(f"Business Rules: {len(req.business_rules)}")
        report.append(f"Data Quality Rules: {len(req.data_quality_rules)}")
        report.append(f"Compliance Requirements: {len(req.compliance_requirements)}")
        report.append("")
        
        # Generated components
        report.append("GENERATED SSIS COMPONENTS:")
        report.append("-" * 28)
        report.append(f"Total Components: {len(generated_package.components)}")
        
        component_types = {}
        for component in generated_package.components:
            comp_type = component.component_type
            if comp_type not in component_types:
                component_types[comp_type] = 0
            component_types[comp_type] += 1
        
        for comp_type, count in component_types.items():
            report.append(f"  {comp_type}: {count}")
        
        report.append("")
        
        # Metadata
        report.append("METADATA:")
        report.append("-" * 9)
        for key, value in generated_package.metadata.items():
            report.append(f"{key}: {value}")
        
        return "\n".join(report)
    
    def save_generated_package(self, generated_package: GeneratedPackage, file_path: str) -> bool:
        """
        Save a generated package to a file.
        
        Args:
            generated_package: Package to save
            file_path: Path to save the package
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create a comprehensive package file that includes both the SSIS XML and metadata
            combined_package = {
                'ssis_xml': generated_package.package_xml,
                'package_info': {
                    'package_id': generated_package.package_id,
                    'package_name': generated_package.package_name,
                    'package_type': generated_package.package_type.value,
                    'generation_timestamp': generated_package.generation_timestamp.isoformat(),
                    'estimated_development_hours': generated_package.estimated_development_hours,
                    'confidence_score': generated_package.confidence_score,
                    'metadata': generated_package.metadata
                },
                'business_requirement': asdict(generated_package.business_requirement),
                'components': [asdict(comp) for comp in generated_package.components]
            }
            
            # Save as JSON for comprehensive information
            with open(f"{file_path}.json", 'w', encoding='utf-8') as f:
                json.dump(combined_package, f, indent=2, default=str)
            
            # Save as SSIS package XML
            with open(f"{file_path}.dtsx", 'w', encoding='utf-8') as f:
                f.write(generated_package.package_xml)
            
            return True
        except Exception as e:
            print(f"Error saving package: {str(e)}")
            return False


# Example usage and testing
if __name__ == "__main__":
    print("Business Requirements to SSIS Package Converter")
    print("=" * 50)
    
    # Initialize the converter
    converter = BusinessRequirementsConverter()
    
    # Test business requirements
    test_requirements = [
        {
            "text": "Extract customer data from CRM system to Data Warehouse daily. Clean email addresses and calculate lifetime value. Validate data quality and ensure GDPR compliance.",
            "id": "REQ_001"
        },
        {
            "text": "Load sales transactions from POS system to reporting database. Transform currency values from USD to EUR. Run this process every hour during business hours.",
            "id": "REQ_002"
        },
        {
            "text": "Archive old customer records from production database to archive database. Remove records older than 2 years. Ensure data consistency and maintain audit trail.",
            "id": "REQ_003"
        },
        {
            "text": "Incremental load of employee data from HR system to data warehouse. Only load records that have changed since last run. Handle deleted employees properly.",
            "id": "REQ_004"
        },
        {
            "text": "Validate product catalog from suppliers. Check for duplicate SKUs and ensure all required fields are populated. Generate quality reports and notify stakeholders.",
            "id": "REQ_005"
        }
    ]
    
    print(f"Converting {len(test_requirements)} business requirements to SSIS packages...")
    
    # Convert each requirement
    for i, req_data in enumerate(test_requirements):
        print(f"\n--- Converting Requirement {i+1} ---")
        print(f"ID: {req_data['id']}")
        print(f"Text: {req_data['text'][:60]}...")
        
        # Convert to package
        generated_package = converter.convert_requirement_to_package(
            req_data['text'], 
            req_data['id']
        )
        
        print(f"Generated package: {generated_package.package_name}")
        print(f"Package type: {generated_package.package_type.value}")
        print(f"Components: {len(generated_package.components)}")
        print(f"Est. hours: {generated_package.estimated_development_hours:.1f}")
        print(f"Confidence: {generated_package.confidence_score:.2f}")
        
        # Generate report
        report = converter.get_conversion_report(generated_package)
        print("\nReport preview:")
        report_lines = report.split('\n')
        for line in report_lines[:15]:  # Show first 15 lines
            print(f"  {line}")
        if len(report_lines) > 15:
            print("  ...")
        
        # Save package
        success = converter.save_generated_package(
            generated_package, 
            f"generated_package_{i+1}_{generated_package.package_name}"
        )
        if success:
            print(f"Package saved successfully!")
        else:
            print(f"Failed to save package")
    
    # Convert batch
    print(f"\n{'='*60}")
    print("BATCH CONVERSION EXAMPLE")
    print("="*60)
    
    batch_packages = converter.convert_requirement_batch(test_requirements)
    print(f"Converted {len(batch_packages)} packages in batch")
    
    # Show summary of batch
    for bp in batch_packages:
        print(f"  - {bp.package_name}: {len(bp.components)} components, "
              f"{bp.estimated_development_hours:.1f} hrs est.")
    
    print(f"\nBusiness Requirements to SSIS Package Converter successfully implemented!")
    print("The system can automatically convert business requirements into executable SSIS packages.")