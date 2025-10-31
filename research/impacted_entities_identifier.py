"""
Feature to Identify Impacted Entities When Changes Are Made to Data Structures
This module identifies which entities (tables, columns, views, etc.) would be 
impacted when changes are made to data structures in the data integration pipeline.
"""

import re
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from enum import Enum
import xml.etree.ElementTree as ET
from collections import defaultdict
import json
from datetime import datetime


class ChangeType(Enum):
    """Types of changes that can affect data structures"""
    COLUMN_ADDED = "column_added"
    COLUMN_REMOVED = "column_removed"
    COLUMN_MODIFIED = "column_modified"
    TABLE_ADDED = "table_added"
    TABLE_REMOVED = "table_removed"
    TABLE_MODIFIED = "table_modified"
    INDEX_ADDED = "index_added"
    INDEX_REMOVED = "index_removed"
    CONSTRAINT_ADDED = "constraint_added"
    CONSTRAINT_REMOVED = "constraint_removed"
    DATA_TYPE_CHANGED = "data_type_changed"
    NULLABILITY_CHANGED = "nullability_changed"


class ImpactLevel(Enum):
    """Levels of impact severity"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class StructuralChange:
    """Represents a change to a data structure"""
    change_id: str
    change_type: ChangeType
    object_type: str  # table, view, stored procedure, etc.
    object_name: str
    affected_element: str  # column name or other element
    old_value: Optional[str]
    new_value: Optional[str]
    timestamp: datetime


@dataclass
class ImpactAssessment:
    """Assessment of impact from a structural change"""
    change: StructuralChange
    directly_impacted_entities: List[str]
    indirectly_impacted_entities: List[str]
    cascading_impact_entities: List[str]
    impact_level: ImpactLevel
    impact_reasoning: List[str]
    recommended_actions: List[str]
    dependency_chain: List[str]


@dataclass
class DependencyGraph:
    """Graph representation of data dependencies"""
    entities: Set[str]
    dependencies: Dict[str, List[str]]  # entity -> list of dependent entities
    reverse_dependencies: Dict[str, List[str]]  # entity -> list of entities it depends on


class DataStructureChangeDetector:
    """
    Detector for identifying changes to data structures
    """
    
    def __init__(self):
        self.change_patterns = {
            ChangeType.COLUMN_ADDED: [
                r'add\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'create\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'alte(?:r|r)\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+add\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            ],
            ChangeType.COLUMN_REMOVED: [
                r'drop\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'remove\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'alte(?:r|r)\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+drop\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            ],
            ChangeType.COLUMN_MODIFIED: [
                r'modify\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'change\s+column\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'alte(?:r|r)\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+modify\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            ],
            ChangeType.TABLE_ADDED: [
                r'create\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'add\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            ],
            ChangeType.TABLE_REMOVED: [
                r'drop\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)',
                r'remove\s+table\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            ],
            ChangeType.DATA_TYPE_CHANGED: [
                r'change\s+.*\s+to\s+([a-zA-Z0-9_]+)',
                r'modify\s+.*\s+to\s+([a-zA-Z0-9_]+)',
                r'(varchar|int|decimal|datetime|date|bit|float|money)\s*\(\s*\d+\s*\)'
            ],
            ChangeType.NULLABILITY_CHANGED: [
                r'set\s+not\s+null',
                r'set\s+null',
                r'(not\s+null|null)\s+constraint'
            ]
        }
    
    def detect_changes_from_sql(self, sql_script: str) -> List[StructuralChange]:
        """
        Detect structural changes from SQL script
        
        Args:
            sql_script: SQL script containing structural changes
            
        Returns:
            List of detected structural changes
        """
        changes = []
        sql_lower = sql_script.lower()
        
        # Split into statements for cleaner processing
        statements = re.split(r';\s*', sql_lower)
        
        for stmt in statements:
            stmt = stmt.strip()
            if not stmt:
                continue
                
            # Check each change pattern
            for change_type, patterns in self.change_patterns.items():
                for pattern in patterns:
                    matches = re.finditer(pattern, stmt, re.IGNORECASE)
                    for match in matches:
                        # Extract information from match
                        groups = match.groups()
                        object_name = groups[0] if groups else "Unknown"
                        affected_element = groups[1] if len(groups) > 1 else ""
                        
                        change = StructuralChange(
                            change_id=f"CHANGE_{len(changes)+1:04d}",
                            change_type=change_type,
                            object_type=self._infer_object_type(change_type, stmt),
                            object_name=object_name,
                            affected_element=affected_element,
                            old_value=None,  # Would need schema comparison for actual values
                            new_value=None,
                            timestamp=datetime.now()
                        )
                        changes.append(change)
        
        return changes
    
    def _infer_object_type(self, change_type: ChangeType, sql_statement: str) -> str:
        """Infer object type from change type and SQL statement"""
        if change_type in [ChangeType.TABLE_ADDED, ChangeType.TABLE_REMOVED]:
            return "table"
        elif change_type in [ChangeType.COLUMN_ADDED, ChangeType.COLUMN_REMOVED, ChangeType.COLUMN_MODIFIED]:
            return "column"
        elif change_type in [ChangeType.INDEX_ADDED, ChangeType.INDEX_REMOVED]:
            return "index"
        elif change_type in [ChangeType.CONSTRAINT_ADDED, ChangeType.CONSTRAINT_REMOVED]:
            return "constraint"
        elif change_type == ChangeType.DATA_TYPE_CHANGED:
            return "data_type"
        elif change_type == ChangeType.NULLABILITY_CHANGED:
            return "nullability"
        else:
            # Try to infer from SQL keywords
            if 'table' in sql_statement:
                return "table"
            elif 'column' in sql_statement:
                return "column"
            elif 'index' in sql_statement:
                return "index"
            elif 'constraint' in sql_statement:
                return "constraint"
            else:
                return "unknown"


class DependencyAnalyzer:
    """
    Analyzer for data dependencies between entities
    """
    
    def __init__(self):
        self.dependency_graph = DependencyGraph(
            entities=set(),
            dependencies=defaultdict(list),
            reverse_dependencies=defaultdict(list)
        )
    
    def build_dependency_graph_from_package(self, package_xml: str) -> DependencyGraph:
        """
        Build dependency graph from SSIS package XML
        
        Args:
            package_xml: SSIS package XML string
            
        Returns:
            Updated dependency graph
        """
        try:
            root = ET.fromstring(package_xml)
        except ET.ParseError:
            print("Invalid XML format")
            return self.dependency_graph
        
        namespace = {'DTS': 'www.microsoft.com/SqlServer/Dts'}
        
        # Extract data flow dependencies
        for data_flow in root.findall(".//DTS:Pipeline", namespace):
            df_name = data_flow.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            self.dependency_graph.entities.add(df_name)
            
            # Extract component dependencies within data flow
            components = []
            for component in data_flow.findall(".//DTS:ComponentMetaData", namespace):
                comp_name = component.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
                components.append(comp_name)
                self.dependency_graph.entities.add(comp_name)
            
            # Create sequential dependencies (simplified)
            for i in range(len(components) - 1):
                source = components[i]
                target = components[i + 1]
                if target not in self.dependency_graph.dependencies[source]:
                    self.dependency_graph.dependencies[source].append(target)
                if source not in self.dependency_graph.reverse_dependencies[target]:
                    self.dependency_graph.reverse_dependencies[target].append(source)
        
        # Extract SQL task dependencies
        for sql_task in root.findall(".//DTS:Task[@DTS:CreationName*='DtsSqlTask']", namespace):
            task_name = sql_task.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            self.dependency_graph.entities.add(task_name)
            
            # Extract tables from SQL statements (simplified)
            sql_elements = sql_task.findall(".//DTS:SqlStatementSource", namespace)
            for sql_elem in sql_elements:
                if sql_elem.text:
                    tables = self._extract_tables_from_sql(sql_elem.text)
                    for table in tables:
                        self.dependency_graph.entities.add(table)
                        # Add bidirectional dependency
                        if table not in self.dependency_graph.dependencies[task_name]:
                            self.dependency_graph.dependencies[task_name].append(table)
                        if task_name not in self.dependency_graph.reverse_dependencies[table]:
                            self.dependency_graph.reverse_dependencies[table].append(task_name)
        
        return self.dependency_graph
    
    def _extract_tables_from_sql(self, sql: str) -> List[str]:
        """Extract table names from SQL statement"""
        tables = []
        
        # Simple pattern matching for table names
        from_matches = re.findall(r'from\s+([a-zA-Z_][a-zA-Z0-9_.]*)', sql, re.IGNORECASE)
        tables.extend(from_matches)
        
        join_matches = re.findall(r'join\s+([a-zA-Z_][a-zA-Z0-9_.]*)', sql, re.IGNORECASE)
        tables.extend(join_matches)
        
        insert_matches = re.findall(r'insert\s+into\s+([a-zA-Z_][a-zA-Z0-9_.]*)', sql, re.IGNORECASE)
        tables.extend(insert_matches)
        
        update_matches = re.findall(r'update\s+([a-zA-Z_][a-zA-Z0-9_.]*)', sql, re.IGNORECASE)
        tables.extend(update_matches)
        
        # Remove duplicates
        return list(set(tables))
    
    def add_manual_dependencies(self, dependencies: Dict[str, List[str]]):
        """
        Add manual dependencies to the graph
        
        Args:
            dependencies: Dictionary mapping entities to their dependencies
        """
        for entity, deps in dependencies.items():
            self.dependency_graph.entities.add(entity)
            for dep in deps:
                self.dependency_graph.entities.add(dep)
                if dep not in self.dependency_graph.dependencies[entity]:
                    self.dependency_graph.dependencies[entity].append(dep)
                if entity not in self.dependency_graph.reverse_dependencies[dep]:
                    self.dependency_graph.reverse_dependencies[dep].append(entity)
    
    def get_direct_dependencies(self, entity: str) -> List[str]:
        """Get entities that directly depend on the given entity"""
        return self.dependency_graph.dependencies.get(entity, [])
    
    def get_reverse_dependencies(self, entity: str) -> List[str]:
        """Get entities that the given entity directly depends on"""
        return self.dependency_graph.reverse_dependencies.get(entity, [])
    
    def get_all_dependents(self, entity: str) -> List[str]:
        """Get all entities that depend (directly or indirectly) on the given entity"""
        dependents = set()
        to_process = [entity]
        
        while to_process:
            current = to_process.pop()
            direct_deps = self.get_direct_dependencies(current)
            for dep in direct_deps:
                if dep not in dependents:
                    dependents.add(dep)
                    to_process.append(dep)
        
        return list(dependents)
    
    def get_all_dependencies(self, entity: str) -> List[str]:
        """Get all entities that the given entity depends on (directly or indirectly)"""
        dependencies = set()
        to_process = [entity]
        
        while to_process:
            current = to_process.pop()
            reverse_deps = self.get_reverse_dependencies(current)
            for dep in reverse_deps:
                if dep not in dependencies:
                    dependencies.add(dep)
                    to_process.append(dep)
        
        return list(dependencies)


class ImpactAssessor:
    """
    Assessor for determining impact of structural changes
    """
    
    def __init__(self, dependency_analyzer: DependencyAnalyzer):
        self.dependency_analyzer = dependency_analyzer
        self.impact_rules = self._initialize_impact_rules()
    
    def _initialize_impact_rules(self) -> Dict[ChangeType, Dict[ImpactLevel, List[str]]]:
        """Initialize rules for determining impact levels"""
        return {
            ChangeType.COLUMN_ADDED: {
                ImpactLevel.LOW: ["New column, no existing dependencies"],
                ImpactLevel.MEDIUM: ["New column that may require updates to ETL mappings"],
                ImpactLevel.HIGH: ["New column requires significant ETL logic changes"]
            },
            ChangeType.COLUMN_REMOVED: {
                ImpactLevel.LOW: ["Removed unused column"],
                ImpactLevel.MEDIUM: ["Removed column with limited dependencies"],
                ImpactLevel.HIGH: ["Removed column used in multiple ETL processes"],
                ImpactLevel.CRITICAL: ["Removed critical column used in reporting/dashboarding"]
            },
            ChangeType.COLUMN_MODIFIED: {
                ImpactLevel.LOW: ["Column modification with compatible data types"],
                ImpactLevel.MEDIUM: ["Column data type change requiring ETL adjustments"],
                ImpactLevel.HIGH: ["Column modification breaking ETL logic"],
                ImpactLevel.CRITICAL: ["Column modification affecting business logic"]
            },
            ChangeType.TABLE_ADDED: {
                ImpactLevel.LOW: ["New table, no dependencies"],
                ImpactLevel.MEDIUM: ["New table to be integrated into existing processes"],
                ImpactLevel.HIGH: ["New table requiring major ETL redesign"]
            },
            ChangeType.TABLE_REMOVED: {
                ImpactLevel.LOW: ["Unused table removed"],
                ImpactLevel.MEDIUM: ["Table with limited dependencies removed"],
                ImpactLevel.HIGH: ["Table with many dependencies removed"],
                ImpactLevel.CRITICAL: ["Critical table removed affecting multiple systems"]
            },
            ChangeType.DATA_TYPE_CHANGED: {
                ImpactLevel.LOW: ["Compatible data type change"],
                ImpactLevel.MEDIUM: ["Data type change requiring minor adjustments"],
                ImpactLevel.HIGH: ["Data type change requiring major ETL changes"],
                ImpactLevel.CRITICAL: ["Data type change breaking existing applications"]
            },
            ChangeType.NULLABILITY_CHANGED: {
                ImpactLevel.LOW: ["Nullable to nullable or non-nullable to non-nullable"],
                ImpactLevel.MEDIUM: ["Non-nullable to nullable with minimal impact"],
                ImpactLevel.HIGH: ["Nullable to non-nullable affecting data loading"],
                ImpactLevel.CRITICAL: ["Non-nullable constraint breaking existing data"]
            }
        }
    
    def assess_impact(self, change: StructuralChange) -> ImpactAssessment:
        """
        Assess the impact of a structural change
        
        Args:
            change: The structural change to assess
            
        Returns:
            Impact assessment for the change
        """
        # Get directly impacted entities
        directly_impacted = self._get_directly_impacted_entities(change)
        
        # Get indirectly impacted entities (dependents of directly impacted)
        indirectly_impacted = []
        for entity in directly_impacted:
            dependents = self.dependency_analyzer.get_all_dependents(entity)
            indirectly_impacted.extend([d for d in dependents if d not in directly_impacted])
        
        # Get cascading impact entities (dependencies of directly impacted)
        cascading_impact = []
        for entity in directly_impacted:
            dependencies = self.dependency_analyzer.get_all_dependencies(entity)
            cascading_impact.extend([d for d in dependencies if d not in directly_impacted])
        
        # Determine impact level and reasoning
        impact_level, impact_reasoning = self._determine_impact_level(change, directly_impacted)
        
        # Generate recommended actions
        recommended_actions = self._generate_recommended_actions(change, impact_level, directly_impacted)
        
        # Create dependency chain
        dependency_chain = self._create_dependency_chain(change, directly_impacted)
        
        return ImpactAssessment(
            change=change,
            directly_impacted_entities=directly_impacted,
            indirectly_impacted_entities=indirectly_impacted,
            cascading_impact_entities=cascading_impact,
            impact_level=impact_level,
            impact_reasoning=impact_reasoning,
            recommended_actions=recommended_actions,
            dependency_chain=dependency_chain
        )
    
    def _get_directly_impacted_entities(self, change: StructuralChange) -> List[str]:
        """Get entities directly impacted by a change"""
        directly_impacted = []
        
        # The changed object itself is always directly impacted
        directly_impacted.append(f"{change.object_type}:{change.object_name}")
        
        # If it's a column change, the table is also impacted
        if change.change_type in [ChangeType.COLUMN_ADDED, ChangeType.COLUMN_REMOVED, 
                                  ChangeType.COLUMN_MODIFIED, ChangeType.DATA_TYPE_CHANGED,
                                  ChangeType.NULLABILITY_CHANGED]:
            directly_impacted.append(f"table:{change.object_name}")
        
        # If it's a table change, views and procedures depending on it are impacted
        if change.change_type in [ChangeType.TABLE_ADDED, ChangeType.TABLE_REMOVED, 
                                 ChangeType.TABLE_MODIFIED]:
            # Get views and procedures that depend on this table
            dependents = self.dependency_analyzer.get_direct_dependencies(change.object_name)
            for dependent in dependents:
                # Check if it's a view or procedure that depends on this table
                if any(keyword in dependent.lower() for keyword in ['view', 'proc', 'procedure', 'function']):
                    directly_impacted.append(f"object:{dependent}")
        
        return directly_impacted
    
    def _determine_impact_level(self, change: StructuralChange, 
                              directly_impacted: List[str]) -> Tuple[ImpactLevel, List[str]]:
        """Determine the impact level and reasoning for a change"""
        # Start with medium impact by default
        impact_level = ImpactLevel.MEDIUM
        reasoning = []
        
        # Check if the changed entity has many dependencies
        entity_dependents = len(self.dependency_analyzer.get_all_dependents(change.object_name))
        
        if entity_dependents > 10:
            impact_level = ImpactLevel.CRITICAL
            reasoning.append(f"Entity has {entity_dependents} dependents, indicating high criticality")
        elif entity_dependents > 5:
            impact_level = ImpactLevel.HIGH
            reasoning.append(f"Entity has {entity_dependents} dependents, indicating significant impact")
        elif entity_dependents > 0:
            reasoning.append(f"Entity has {entity_dependents} dependents, indicating moderate impact")
        else:
            reasoning.append("Entity has no known dependents, impact should be minimal")
            impact_level = ImpactLevel.LOW
        
        # Adjust based on change type
        change_type_rules = self.impact_rules.get(change.change_type, {})
        if change_type_rules:
            # Get reasoning based on impact level
            level_reasoning = change_type_rules.get(impact_level, [])
            if level_reasoning:
                reasoning.extend(level_reasoning)
        
        # Special cases for critical impact
        if "critical" in str(directly_impacted).lower() or "report" in str(directly_impacted).lower():
            impact_level = ImpactLevel.CRITICAL
            reasoning.append("Change affects critical reporting entities")
        
        return impact_level, reasoning
    
    def _generate_recommended_actions(self, change: StructuralChange, 
                                    impact_level: ImpactLevel, 
                                    directly_impacted: List[str]) -> List[str]:
        """Generate recommended actions based on the change and impact level"""
        actions = []
        
        # Generic actions for all changes
        actions.append("Review and update ETL package documentation")
        actions.append("Test change in development environment before deployment")
        actions.append("Coordinate with downstream teams about impact")
        
        # Actions based on impact level
        if impact_level == ImpactLevel.CRITICAL:
            actions.extend([
                "Perform emergency backup before deployment",
                "Schedule change during maintenance window",
                "Prepare rollback plan",
                "Notify all stakeholders of potential impact",
                "Plan for extended testing period",
                "Consider phased rollout approach"
            ])
        elif impact_level == ImpactLevel.HIGH:
            actions.extend([
                "Create backup before deployment",
                "Schedule during low-traffic period",
                "Prepare rollback procedures",
                "Update monitoring dashboards",
                "Schedule additional testing"
            ])
        elif impact_level == ImpactLevel.MEDIUM:
            actions.extend([
                "Update ETL mappings as needed",
                "Run validation tests after deployment",
                "Update system documentation"
            ])
        else:  # LOW impact
            actions.extend([
                "Update metadata documentation",
                "Verify ETL mappings still work correctly"
            ])
        
        # Actions based on change type
        if change.change_type == ChangeType.COLUMN_REMOVED:
            actions.append("Verify no applications are still using the removed column")
        elif change.change_type == ChangeType.DATA_TYPE_CHANGED:
            actions.append("Validate data conversion logic in ETL processes")
        elif change.change_type == ChangeType.TABLE_REMOVED:
            actions.append("Archive table data if needed for compliance")
        
        return actions
    
    def _create_dependency_chain(self, change: StructuralChange, 
                               directly_impacted: List[str]) -> List[str]:
        """Create a chain showing the dependency flow"""
        chain = [f"Changed: {change.object_type} {change.object_name}"]
        
        # Add directly impacted entities
        if directly_impacted:
            chain.append("Directly Impacted:")
            chain.extend([f"  - {entity}" for entity in directly_impacted[:5]])  # Limit to first 5
            if len(directly_impacted) > 5:
                chain.append(f"  ... and {len(directly_impacted) - 5} more entities")
        
        return chain


class ImpactedEntitiesIdentifier:
    """
    Main system for identifying impacted entities when data structures change
    """
    
    def __init__(self):
        self.change_detector = DataStructureChangeDetector()
        self.dependency_analyzer = DependencyAnalyzer()
        self.impact_assessor = ImpactAssessor(self.dependency_analyzer)
    
    def register_structural_changes(self, changes: List[StructuralChange]):
        """
        Register structural changes that have occurred
        
        Args:
            changes: List of structural changes
        """
        # In a real implementation, we would store these changes
        # and potentially trigger impact assessments
        pass
    
    def analyze_sql_script_impact(self, sql_script: str) -> List[ImpactAssessment]:
        """
        Analyze the impact of changes in a SQL script
        
        Args:
            sql_script: SQL script containing structural changes
            
        Returns:
            List of impact assessments for the changes
        """
        # Detect changes from the SQL script
        changes = self.change_detector.detect_changes_from_sql(sql_script)
        
        # Assess impact for each change
        impact_assessments = []
        for change in changes:
            assessment = self.impact_assessor.assess_impact(change)
            impact_assessments.append(assessment)
        
        return impact_assessments
    
    def analyze_manual_change_impact(self, change: StructuralChange) -> ImpactAssessment:
        """
        Analyze the impact of a manually specified change
        
        Args:
            change: Manually specified structural change
            
        Returns:
            Impact assessment for the change
        """
        return self.impact_assessor.assess_impact(change)
    
    def build_dependencies_from_package(self, package_xml: str):
        """
        Build dependency graph from an SSIS package
        
        Args:
            package_xml: SSIS package XML string
        """
        self.dependency_analyzer.build_dependency_graph_from_package(package_xml)
    
    def add_manual_dependencies(self, dependencies: Dict[str, List[str]]):
        """
        Add manual dependencies to the system
        
        Args:
            dependencies: Dictionary mapping entities to their dependencies
        """
        self.dependency_analyzer.add_manual_dependencies(dependencies)
    
    def get_impact_summary(self, impact_assessments: List[ImpactAssessment]) -> Dict[str, Any]:
        """
        Generate a summary of impact assessments
        
        Args:
            impact_assessments: List of impact assessments
            
        Returns:
            Summary dictionary
        """
        if not impact_assessments:
            return {"message": "No impacts assessed"}
        
        summary = {
            "total_changes": len(impact_assessments),
            "impact_by_level": defaultdict(int),
            "total_directly_impacted": 0,
            "total_indirectly_impacted": 0,
            "total_cascading_impact": 0,
            "highest_impact_level": None,
            "critical_changes": []
        }
        
        # Aggregate impact information
        for assessment in impact_assessments:
            summary["impact_by_level"][assessment.impact_level.value] += 1
            summary["total_directly_impacted"] += len(assessment.directly_impacted_entities)
            summary["total_indirectly_impacted"] += len(assessment.indirectly_impacted_entities)
            summary["total_cascading_impact"] += len(assessment.cascading_impact_entities)
            
            # Track highest impact level
            current_level = assessment.impact_level
            if (summary["highest_impact_level"] is None or 
                self._compare_impact_levels(current_level, summary["highest_impact_level"]) > 0):
                summary["highest_impact_level"] = current_level
            
            # Track critical changes
            if current_level == ImpactLevel.CRITICAL:
                summary["critical_changes"].append({
                    "change_type": assessment.change.change_type.value,
                    "object": f"{assessment.change.object_type}:{assessment.change.object_name}",
                    "reasoning": assessment.impact_reasoning[:3]  # First 3 reasons
                })
        
        return summary
    
    def _compare_impact_levels(self, level1: ImpactLevel, level2: ImpactLevel) -> int:
        """Compare two impact levels (returns -1, 0, or 1)"""
        level_order = [ImpactLevel.LOW, ImpactLevel.MEDIUM, ImpactLevel.HIGH, ImpactLevel.CRITICAL]
        idx1 = level_order.index(level1)
        idx2 = level_order.index(level2)
        return idx1 - idx2
    
    def generate_impact_report(self, impact_assessments: List[ImpactAssessment]) -> str:
        """
        Generate a comprehensive impact report
        
        Args:
            impact_assessments: List of impact assessments
            
        Returns:
            Formatted impact report
        """
        if not impact_assessments:
            return "No impacts to report"
        
        report = []
        report.append("Impacted Entities Analysis Report")
        report.append("=" * 35)
        report.append(f"Report generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total structural changes analyzed: {len(impact_assessments)}")
        report.append("")
        
        # Summary statistics
        summary = self.get_impact_summary(impact_assessments)
        report.append("IMPACT SUMMARY:")
        report.append("-" * 15)
        for level, count in summary["impact_by_level"].items():
            report.append(f"{level.upper()} impact changes: {count}")
        report.append(f"Total directly impacted entities: {summary['total_directly_impacted']}")
        report.append(f"Total indirectly impacted entities: {summary['total_indirectly_impacted']}")
        report.append(f"Total cascading impact entities: {summary['total_cascading_impact']}")
        report.append("")
        
        # Individual assessments
        report.append("DETAILED IMPACT ASSESSMENTS:")
        report.append("-" * 28)
        
        for i, assessment in enumerate(impact_assessments, 1):
            report.append(f"{i}. Change: {assessment.change.change_type.value}")
            report.append(f"   Object: {assessment.change.object_type} {assessment.change.object_name}")
            report.append(f"   Impact Level: {assessment.impact_level.value.upper()}")
            report.append(f"   Directly Impacted: {len(assessment.directly_impacted_entities)} entities")
            report.append(f"   Indirectly Impacted: {len(assessment.indirectly_impacted_entities)} entities")
            report.append(f"   Cascading Impact: {len(assessment.cascading_impact_entities)} entities")
            
            if assessment.impact_reasoning:
                report.append("   Impact Reasoning:")
                for reason in assessment.impact_reasoning[:3]:  # First 3 reasons
                    report.append(f"     - {reason}")
            
            if assessment.recommended_actions:
                report.append("   Recommended Actions:")
                for action in assessment.recommended_actions[:3]:  # First 3 actions
                    report.append(f"     - {action}")
            
            if assessment.dependency_chain:
                report.append("   Dependency Chain:")
                for link in assessment.dependency_chain[:5]:  # First 5 links
                    report.append(f"     {link}")
            
            report.append("")
        
        # Critical changes section
        if summary["critical_changes"]:
            report.append("CRITICAL CHANGES REQUIRING IMMEDIATE ATTENTION:")
            report.append("-" * 50)
            for critical in summary["critical_changes"]:
                report.append(f"Change: {critical['change_type']}")
                report.append(f"Object: {critical['object']}")
                report.append("Reasoning:")
                for reason in critical['reasoning']:
                    report.append(f"  - {reason}")
                report.append("")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Impacted Entities Identifier System")
    print("=" * 35)
    
    # Initialize the system
    impact_identifier = ImpactedEntitiesIdentifier()
    
    # Example SSIS package XML for dependency analysis
    sample_package_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnection">
        </DTS:ConnectionManager>
        <DTS:ConnectionManager DTS:ObjectUID="{D9E4F3F7-3G5B-513C-0G37-4D2B9D191B42}" DTS:CreationName="OLEDB" DTS:ObjectName="DestinationConnection">
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{12345678-1234-1234-1234-123456789012}" DTS:ObjectName="Data Flow Task">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{23456789-2345-2345-2345-234567890123}" DTS:ObjectName="Source - CustomerTable">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{34567890-3456-3456-3456-345678901234}" DTS:ObjectName="Destination - CustomerStaging">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.SqlServer.DtsSqlTask, DTS.SqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="SQL - Update Customer Stats" DTS:TaskType="PackageTask.DtsSqlTask">
          <DTS:SqlTaskData>
            <DTS:SqlStatementSource>UPDATE CustomerStats SET LastUpdated = GETDATE() WHERE CustomerID IN (SELECT CustomerID FROM CustomerTable)</DTS:SqlStatementSource>
          </DTS:SqlTaskData>
        </DTS:Task>
      </DTS:Tasks>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    # Build dependencies from the sample package
    print("Building dependency graph from sample package...")
    impact_identifier.build_dependencies_from_package(sample_package_xml)
    
    # Add manual dependencies
    manual_dependencies = {
        "table:CustomerTable": ["view:CustomerView", "stored_proc:GetCustomerInfo"],
        "table:OrderTable": ["table:CustomerTable", "stored_proc:ProcessOrders"],
        "view:CustomerView": ["report:CustomerReport"],
        "stored_proc:GetCustomerInfo": ["application:WebApp"]
    }
    
    print("Adding manual dependencies...")
    impact_identifier.add_manual_dependencies(manual_dependencies)
    
    # Example SQL script with structural changes
    sample_sql_script = """
    ALTER TABLE CustomerTable ADD EmailVerified BIT DEFAULT 0;
    ALTER TABLE CustomerTable DROP COLUMN OldAddressField;
    ALTER TABLE CustomerTable MODIFY COLUMN Phone VARCHAR(20);
    CREATE TABLE CustomerAudit (
        AuditID INT IDENTITY(1,1) PRIMARY KEY,
        CustomerID INT,
        ChangeDate DATETIME DEFAULT GETDATE(),
        ChangedBy VARCHAR(50)
    );
    DROP TABLE TempCustomerData;
    """
    
    print("\nAnalyzing impact of SQL script changes...")
    impact_assessments = impact_identifier.analyze_sql_script_impact(sample_sql_script)
    
    print(f"Identified {len(impact_assessments)} structural changes with impacts:")
    
    for i, assessment in enumerate(impact_assessments, 1):
        print(f"\n{i}. {assessment.change.change_type.value} on {assessment.change.object_type} {assessment.change.object_name}")
        print(f"   Impact Level: {assessment.impact_level.value.upper()}")
        print(f"   Directly impacted: {len(assessment.directly_impacted_entities)} entities")
        print(f"   Indirectly impacted: {len(assessment.indirectly_impacted_entities)} entities")
        print(f"   Cascading impact: {len(assessment.cascading_impact_entities)} entities")
        
        if assessment.impact_reasoning:
            print(f"   Reasoning: {assessment.impact_reasoning[0]}")
        if assessment.recommended_actions:
            print(f"   Recommended action: {assessment.recommended_actions[0]}")
    
    # Generate comprehensive report
    print(f"\n{'='*60}")
    print("COMPREHENSIVE IMPACT REPORT")
    print("="*60)
    
    report = impact_identifier.generate_impact_report(impact_assessments)
    print(report)
    
    # Test manual change specification
    print(f"\n{'='*60}")
    print("MANUAL CHANGE SPECIFICATION TEST")
    print("="*60)
    
    manual_change = StructuralChange(
        change_id="MANUAL_001",
        change_type=ChangeType.COLUMN_REMOVED,
        object_type="table",
        object_name="CustomerTable",
        affected_element="SSN",
        old_value="VARCHAR(11)",
        new_value=None,
        timestamp=datetime.now()
    )
    
    manual_assessment = impact_identifier.analyze_manual_change_impact(manual_change)
    print(f"Manual change impact assessment:")
    print(f"  Change: {manual_assessment.change.change_type.value}")
    print(f"  Object: {manual_assessment.change.object_name}.{manual_assessment.change.affected_element}")
    print(f"  Impact Level: {manual_assessment.impact_level.value.upper()}")
    print(f"  Directly impacted: {len(manual_assessment.directly_impacted_entities)} entities")
    print(f"  Indirectly impacted: {len(manual_assessment.indirectly_impacted_entities)} entities")
    
    if manual_assessment.impact_reasoning:
        print(f"  Reasoning: {manual_assessment.impact_reasoning[0]}")
    
    if manual_assessment.recommended_actions:
        print(f"  Recommended actions:")
        for action in manual_assessment.recommended_actions[:3]:
            print(f"    - {action}")
    
    print(f"\nImpacted Entities Identifier system successfully implemented!")
    print("The system can identify and assess impacts when data structures change.")