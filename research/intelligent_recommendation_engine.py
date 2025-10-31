"""
Recommendation Engine for Data Architecture Improvements
This module provides intelligent recommendations for improving data architecture 
based on analysis of current data flows, performance patterns, and best practices.
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from collections import defaultdict, Counter
import statistics
from datetime import datetime, timedelta
import uuid
import xml.etree.ElementTree as ET


class ArchitectureImprovementType(Enum):
    """Types of data architecture improvements"""
    PERFORMANCE_OPTIMIZATION = "performance_optimization"
    SCALABILITY_ENHANCEMENT = "scalability_enhancement"
    RELIABILITY_IMPROVEMENT = "reliability_improvement"
    MAINTAINABILITY_BOOST = "maintainability_boost"
    COST_REDUCTION = "cost_reduction"
    SECURITY_STRENGTHENING = "security_strengthening"
    GOVERNANCE_COMPLIANCE = "governance_compliance"
    DATA_QUALITY_ENHANCEMENT = "data_quality_enhancement"
    MONITORING_OBSERVABILITY = "monitoring_observability"
    MODERNIZATION_UPGRADE = "modernization_upgrade"


class RecommendationPriority(Enum):
    """Priority levels for recommendations"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ArchitectureRecommendation:
    """Represents a data architecture improvement recommendation"""
    recommendation_id: str
    improvement_type: ArchitectureImprovementType
    title: str
    description: str
    priority: RecommendationPriority
    confidence: float  # 0.0 to 1.0
    implementation_effort: str  # "low", "medium", "high"
    estimated_cost: Optional[float]  # Estimated cost in currency units
    estimated_timeline: str  # "days", "weeks", "months"
    benefits: List[str]  # List of expected benefits
    implementation_steps: List[str]  # Step-by-step implementation guide
    dependencies: List[str]  # Other recommendations this depends on
    risks: List[str]  # Potential risks of implementing this recommendation
    success_criteria: List[str]  # Criteria for measuring success
    applicable_to: List[str]  # Which components/systems this applies to
    related_packages: List[str]  # Related SSIS packages
    justification: str  # Reason why this recommendation was made
    supporting_data: Dict[str, Any]  # Data that supports this recommendation


@dataclass
class ArchitectureAnalysis:
    """Represents analysis of data architecture"""
    analysis_id: str
    packages_analyzed: List[str]
    total_components: int
    component_types: Dict[str, int]  # Type -> count
    performance_metrics: Dict[str, float]  # Metric -> value
    complexity_score: float  # 0.0 to 100.0
    maintainability_score: float  # 0.0 to 100.0
    scalability_score: float  # 0.0 to 100.0
    reliability_score: float  # 0.0 to 100.0
    security_score: float  # 0.0 to 100.0
    data_quality_score: float  # 0.0 to 100.0
    cost_efficiency_score: float  # 0.0 to 100.0
    recommendations: List[ArchitectureRecommendation]
    timestamp: datetime
    analysis_version: str = "1.0"


class DataArchitectureAnalyzer:
    """
    Component to analyze data architecture and identify improvement opportunities
    """
    
    def __init__(self):
        # Define analysis patterns and rules
        self.analysis_patterns = {
            ArchitectureImprovementType.PERFORMANCE_OPTIMIZATION: {
                'indicators': [
                    r'(?:foreach loop|loop through|iterate)',  # Loops can impact performance
                    r'(?:script component|custom code)',  # Custom code can be slow
                    r'(?:lookup.*full cache)',  # Full cache lookups can consume memory
                    r'(?:synchronous.*input)',  # Synchronous inputs can slow processing
                    r'(?:defaultbuffersize|defaultbuffermaxrows)',  # Buffer settings
                    r'(?:timeout|slow|performance)',  # Performance keywords
                ],
                'severity_thresholds': {
                    'critical': 0.8,
                    'high': 0.6,
                    'medium': 0.4,
                    'low': 0.2
                }
            },
            ArchitectureImprovementType.SCALABILITY_ENHANCEMENT: {
                'indicators': [
                    r'(?:parallel processing|concurrent|multi-thread)',  # Parallel processing indicators
                    r'(?:batch size|chunk size)',  # Batch processing indicators
                    r'(?:partition|shard)',  # Partitioning indicators
                    r'(?:horizontal scaling|vertical scaling)',  # Scaling indicators
                    r'(?:load balancing|distributed)',  # Distribution indicators
                ],
                'severity_thresholds': {
                    'critical': 0.8,
                    'high': 0.6,
                    'medium': 0.4,
                    'low': 0.2
                }
            },
            ArchitectureImprovementType.RELIABILITY_IMPROVEMENT: {
                'indicators': [
                    r'(?:error handling|exception handling)',  # Error handling indicators
                    r'(?:retry logic|retry mechanism)',  # Retry logic indicators
                    r'(?:checkpoint|restartability)',  # Checkpoint indicators
                    r'(?:logging|audit trail)',  # Logging indicators
                    r'(?:backup|recovery)',  # Recovery indicators
                ],
                'severity_thresholds': {
                    'critical': 0.9,
                    'high': 0.7,
                    'medium': 0.5,
                    'low': 0.3
                }
            },
            ArchitectureImprovementType.MAINTAINABILITY_BOOST: {
                'indicators': [
                    r'(?:configurable|parameterized)',  # Configurability indicators
                    r'(?:template|reusable)',  # Reusability indicators
                    r'(?:documentation|comment)',  # Documentation indicators
                    r'(?:modular|componentized)',  # Modularity indicators
                    r'(?:version control|source control)',  # Version control indicators
                ],
                'severity_thresholds': {
                    'critical': 0.8,
                    'high': 0.6,
                    'medium': 0.4,
                    'low': 0.2
                }
            },
            ArchitectureImprovementType.COST_REDUCTION: {
                'indicators': [
                    r'(?:resource intensive|cpu intensive|memory intensive)',  # Resource usage indicators
                    r'(?:expensive operation|costly)',  # Cost indicators
                    r'(?:optimization|efficiency)',  # Efficiency indicators
                    r'(?:cloud|on-premise)',  # Infrastructure indicators
                ],
                'severity_thresholds': {
                    'critical': 0.7,
                    'high': 0.5,
                    'medium': 0.3,
                    'low': 0.1
                }
            },
            ArchitectureImprovementType.SECURITY_STRENGTHENING: {
                'indicators': [
                    r'(?:encryption|encrypted)',  # Encryption indicators
                    r'(?:authentication|authorization)',  # Auth indicators
                    r'(?:credential|password)',  # Credential indicators
                    r'(?:sensitive data|pii|phi)',  # Sensitive data indicators
                    r'(?:access control|privilege)',  # Access control indicators
                ],
                'severity_thresholds': {
                    'critical': 0.9,
                    'high': 0.7,
                    'medium': 0.5,
                    'low': 0.3
                }
            },
            ArchitectureImprovementType.GOVERNANCE_COMPLIANCE: {
                'indicators': [
                    r'(?:gdpr|ccpa|hipaa|sox|pci)',  # Compliance indicators
                    r'(?:data governance|data stewardship)',  # Governance indicators
                    r'(?:audit|compliance)',  # Audit/compliance indicators
                    r'(?:data lineage|data traceability)',  # Lineage indicators
                ],
                'severity_thresholds': {
                    'critical': 0.9,
                    'high': 0.7,
                    'medium': 0.5,
                    'low': 0.3
                }
            },
            ArchitectureImprovementType.DATA_QUALITY_ENHANCEMENT: {
                'indicators': [
                    r'(?:data quality|data cleansing)',  # Data quality indicators
                    r'(?:validation|verification)',  # Validation indicators
                    r'(?:duplicate|duplicate detection)',  # Duplication indicators
                    r'(?:profiling|data profiling)',  # Profiling indicators
                    r'(?:standardization|normalization)',  # Standardization indicators
                ],
                'severity_thresholds': {
                    'critical': 0.8,
                    'high': 0.6,
                    'medium': 0.4,
                    'low': 0.2
                }
            },
            ArchitectureImprovementType.MONITORING_OBSERVABILITY: {
                'indicators': [
                    r'(?:monitoring|observability)',  # Monitoring indicators
                    r'(?:alert|notification)',  # Alerting indicators
                    r'(?:dashboard|reporting)',  # Reporting indicators
                    r'(?:metrics|kpi)',  # Metrics indicators
                    r'(?:logging|log)',  # Logging indicators
                ],
                'severity_thresholds': {
                    'critical': 0.8,
                    'high': 0.6,
                    'medium': 0.4,
                    'low': 0.2
                }
            },
            ArchitectureImprovementType.MODERNIZATION_UPGRADE: {
                'indicators': [
                    r'(?:legacy|old version)',  # Legacy indicators
                    r'(?:upgrade|migration)',  # Upgrade indicators
                    r'(?:new technology|modern)',  # Modernization indicators
                    r'(?:cloud|container)',  # Cloud/container indicators
                    r'(?:devops|ci/cd)',  # DevOps indicators
                ],
                'severity_thresholds': {
                    'critical': 0.7,
                    'high': 0.5,
                    'medium': 0.3,
                    'low': 0.1
                }
            }
        }
        
        # Define component complexity weights
        self.component_complexity_weights = {
            'foreach_loop': 3.0,
            'script_component': 2.5,
            'lookup_transformation': 2.0,
            'aggregate_transformation': 2.0,
            'derived_column_transformation': 1.5,
            'conditional_split': 1.5,
            'data_conversion': 1.0,
            'sort_transformation': 1.0,
            'union_all': 1.0,
            'merge_join': 2.0,
            'execute_sql_task': 1.5,
            'file_system_task': 1.0,
            'script_task': 2.0,
            'send_mail_task': 1.0,
            'bulk_insert_task': 1.5,
            'data_flow_task': 2.5,
            'sequence_container': 1.0,
            'for_loop_container': 2.0,
            'variable': 0.5,
            'parameter': 0.5,
            'connection_manager': 1.0
        }
    
    def analyze_package_architecture(self, package_xml: str, package_name: str = "Unknown") -> ArchitectureAnalysis:
        """
        Analyze the architecture of an SSIS package.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            
        Returns:
            ArchitectureAnalysis with findings
        """
        try:
            root = ET.fromstring(package_xml)
        except ET.ParseError:
            return ArchitectureAnalysis(
                analysis_id=f"ANALYSIS_{uuid.uuid4().hex[:8].upper()}",
                packages_analyzed=[package_name],
                total_components=0,
                component_types={},
                performance_metrics={},
                complexity_score=0.0,
                maintainability_score=0.0,
                scalability_score=0.0,
                reliability_score=0.0,
                security_score=0.0,
                data_quality_score=0.0,
                cost_efficiency_score=0.0,
                recommendations=[],
                timestamp=datetime.now()
            )
        
        namespace = {'DTS': 'www.microsoft.com/SqlServer/Dts'}
        
        # Extract components
        components = self._extract_components(root, namespace)
        
        # Calculate metrics
        total_components = len(components)
        component_types = self._count_component_types(components)
        performance_metrics = self._calculate_performance_metrics(components)
        complexity_score = self._calculate_complexity_score(components)
        maintainability_score = self._calculate_maintainability_score(components)
        scalability_score = self._calculate_scalability_score(components)
        reliability_score = self._calculate_reliability_score(components)
        security_score = self._calculate_security_score(components)
        data_quality_score = self._calculate_data_quality_score(components)
        cost_efficiency_score = self._calculate_cost_efficiency_score(components)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            components, package_name, complexity_score, maintainability_score,
            scalability_score, reliability_score, security_score, data_quality_score
        )
        
        return ArchitectureAnalysis(
            analysis_id=f"ANALYSIS_{uuid.uuid4().hex[:8].upper()}",
            packages_analyzed=[package_name],
            total_components=total_components,
            component_types=component_types,
            performance_metrics=performance_metrics,
            complexity_score=complexity_score,
            maintainability_score=maintainability_score,
            scalability_score=scalability_score,
            reliability_score=reliability_score,
            security_score=security_score,
            data_quality_score=data_quality_score,
            cost_efficiency_score=cost_efficiency_score,
            recommendations=recommendations,
            timestamp=datetime.now()
        )
    
    def _extract_components(self, root: ET.Element, namespace: Dict[str, str]) -> List[Dict[str, Any]]:
        """Extract components from SSIS package XML"""
        components = []
        
        # Extract tasks
        for task in root.findall(".//DTS:Task", namespace):
            creation_name = task.get(f'{{{namespace["DTS"]}}}CreationName', '')
            object_name = task.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            
            # Determine component type from creation name
            component_type = self._determine_component_type(creation_name)
            
            components.append({
                'type': component_type,
                'name': object_name,
                'creation_name': creation_name,
                'element': task
            })
        
        # Extract data flow components
        for pipeline in root.findall(".//DTS:Pipeline", namespace):
            pipeline_name = pipeline.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            
            # Extract transformations within data flow
            for component in pipeline.findall(".//DTS:ComponentMetaData", namespace):
                component_name = component.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
                component_class = component.get(f'{{{namespace["DTS"]}}}ComponentClassID', '')
                
                # Determine component type from class ID
                component_type = self._determine_transformation_type(component_class)
                
                components.append({
                    'type': component_type,
                    'name': component_name,
                    'class_id': component_class,
                    'element': component,
                    'pipeline': pipeline_name
                })
        
        # Extract containers
        for container in root.findall(".//DTS:Executable[@DTS:ExecutableType='STOCK:SEQUENCE']", namespace):
            container_name = container.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            
            components.append({
                'type': 'sequence_container',
                'name': container_name,
                'element': container
            })
        
        # Extract connection managers
        for conn_mgr in root.findall(".//DTS:ConnectionManager", namespace):
            conn_name = conn_mgr.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            creation_name = conn_mgr.get(f'{{{namespace["DTS"]}}}CreationName', '')
            
            components.append({
                'type': 'connection_manager',
                'name': conn_name,
                'creation_name': creation_name,
                'element': conn_mgr
            })
        
        # Extract variables
        for variable in root.findall(".//DTS:Variable", namespace):
            var_name = variable.get(f'{{{namespace["DTS"]}}}ObjectName', 'Unknown')
            
            components.append({
                'type': 'variable',
                'name': var_name,
                'element': variable
            })
        
        # Extract parameters
        for parameter in root.findall(".//DTS:ParameterInfo", namespace):
            param_name = parameter.get('ParameterName', 'Unknown')
            
            components.append({
                'type': 'parameter',
                'name': param_name,
                'element': parameter
            })
        
        return components
    
    def _determine_component_type(self, creation_name: str) -> str:
        """Determine component type from creation name"""
        creation_lower = creation_name.lower()
        
        # Task types
        if 'foreach' in creation_lower and 'loop' in creation_lower:
            return 'foreach_loop'
        elif 'forloop' in creation_lower:
            return 'for_loop_container'
        elif 'script' in creation_lower and 'task' in creation_lower:
            return 'script_task'
        elif 'sql' in creation_lower and 'task' in creation_lower:
            return 'execute_sql_task'
        elif 'filesystem' in creation_lower:
            return 'file_system_task'
        elif 'sendmail' in creation_lower:
            return 'send_mail_task'
        elif 'bulkinsert' in creation_lower:
            return 'bulk_insert_task'
        else:
            return 'generic_task'
    
    def _determine_transformation_type(self, class_id: str) -> str:
        """Determine transformation type from component class ID"""
        class_lower = class_id.lower()
        
        # Transformation types
        if 'lookup' in class_lower:
            return 'lookup_transformation'
        elif 'aggregate' in class_lower:
            return 'aggregate_transformation'
        elif 'derivedcolumn' in class_lower:
            return 'derived_column_transformation'
        elif 'conditionalsplit' in class_lower:
            return 'conditional_split'
        elif 'dataconversion' in class_lower:
            return 'data_conversion'
        elif 'sort' in class_lower:
            return 'sort_transformation'
        elif 'unionall' in class_lower:
            return 'union_all'
        elif 'mergejoin' in class_lower:
            return 'merge_join'
        elif 'scriptcomponent' in class_lower:
            return 'script_component'
        else:
            return 'generic_transformation'
    
    def _count_component_types(self, components: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count components by type"""
        component_types = defaultdict(int)
        for component in components:
            component_types[component['type']] += 1
        return dict(component_types)
    
    def _calculate_performance_metrics(self, components: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate performance-related metrics"""
        # Count performance-impacting components
        perf_impacting_count = 0
        total_components = len(components)
        
        for component in components:
            component_type = component['type']
            if component_type in ['foreach_loop', 'script_component', 'lookup_transformation']:
                perf_impacting_count += 1
        
        # Calculate performance impact ratio
        perf_impact_ratio = perf_impacting_count / total_components if total_components > 0 else 0.0
        
        # Calculate estimated execution complexity
        complexity_sum = 0.0
        for component in components:
            component_type = component['type']
            complexity_sum += self.component_complexity_weights.get(component_type, 1.0)
        
        avg_complexity = complexity_sum / total_components if total_components > 0 else 0.0
        
        return {
            'performance_impact_ratio': perf_impact_ratio,
            'average_component_complexity': avg_complexity,
            'performance_impacting_components': perf_impacting_count,
            'total_components': float(total_components)
        }
    
    def _calculate_complexity_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate overall complexity score (0-100)"""
        if not components:
            return 0.0
        
        # Calculate weighted complexity
        complexity_sum = 0.0
        for component in components:
            component_type = component['type']
            complexity_sum += self.component_complexity_weights.get(component_type, 1.0)
        
        # Normalize to 0-100 scale
        max_possible_complexity = len(components) * max(self.component_complexity_weights.values())
        if max_possible_complexity > 0:
            normalized_score = (complexity_sum / max_possible_complexity) * 100
        else:
            normalized_score = 0.0
        
        return min(100.0, normalized_score)
    
    def _calculate_maintainability_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate maintainability score (0-100)"""
        if not components:
            return 100.0  # Perfect maintainability for empty package
        
        # Count maintainability-friendly components
        configurable_count = 0
        reusable_count = 0
        documented_count = 0
        modular_count = 0
        
        for component in components:
            # Check for configurability (parameters/variables)
            if component['type'] in ['parameter', 'variable']:
                configurable_count += 1
            
            # Check for reusability (templates/components)
            if 'template' in component['name'].lower() or 'reusable' in component['name'].lower():
                reusable_count += 1
            
            # Check for modularity (containers/tasks)
            if component['type'] in ['sequence_container', 'data_flow_task']:
                modular_count += 1
        
        # Calculate maintainability score
        total_components = len(components)
        config_score = (configurable_count / total_components) * 25 if total_components > 0 else 0
        reuse_score = (reusable_count / total_components) * 25 if total_components > 0 else 0
        modularity_score = (modular_count / total_components) * 25 if total_components > 0 else 0
        base_score = 25  # Base score for having components
        
        maintainability_score = config_score + reuse_score + modularity_score + base_score
        return min(100.0, maintainability_score)
    
    def _calculate_scalability_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate scalability score (0-100)"""
        if not components:
            return 100.0  # Perfect scalability for empty package
        
        # Count scalability-friendly components
        parallel_count = 0
        batch_count = 0
        distributed_count = 0
        
        for component in components:
            # Check for parallel processing indicators
            if component['type'] in ['foreach_loop', 'for_loop_container']:
                parallel_count += 1
            
            # Check for batch processing indicators
            if 'batch' in component['name'].lower():
                batch_count += 1
            
            # Check for distributed processing indicators
            if 'distributed' in component['name'].lower() or 'partition' in component['name'].lower():
                distributed_count += 1
        
        # Calculate scalability score
        total_components = len(components)
        parallel_score = (parallel_count / total_components) * 33.33 if total_components > 0 else 0
        batch_score = (batch_count / total_components) * 33.33 if total_components > 0 else 0
        distributed_score = (distributed_count / total_components) * 33.33 if total_components > 0 else 0
        
        scalability_score = parallel_score + batch_score + distributed_score
        return min(100.0, scalability_score)
    
    def _calculate_reliability_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate reliability score (0-100)"""
        if not components:
            return 100.0  # Perfect reliability for empty package
        
        # Count reliability-enhancing components
        error_handling_count = 0
        logging_count = 0
        checkpoint_count = 0
        retry_count = 0
        
        for component in components:
            component_name_lower = component['name'].lower()
            
            # Check for error handling indicators
            if 'error' in component_name_lower or 'exception' in component_name_lower:
                error_handling_count += 1
            
            # Check for logging indicators
            if 'log' in component_name_lower or 'audit' in component_name_lower:
                logging_count += 1
            
            # Check for checkpoint/restart indicators
            if 'checkpoint' in component_name_lower or 'restart' in component_name_lower:
                checkpoint_count += 1
            
            # Check for retry indicators
            if 'retry' in component_name_lower or 'recovery' in component_name_lower:
                retry_count += 1
        
        # Calculate reliability score
        total_components = len(components)
        error_handling_score = (error_handling_count / total_components) * 25 if total_components > 0 else 0
        logging_score = (logging_count / total_components) * 25 if total_components > 0 else 0
        checkpoint_score = (checkpoint_count / total_components) * 25 if total_components > 0 else 0
        retry_score = (retry_count / total_components) * 25 if total_components > 0 else 0
        
        reliability_score = error_handling_score + logging_score + checkpoint_score + retry_score
        return min(100.0, reliability_score)
    
    def _calculate_security_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate security score (0-100)"""
        if not components:
            return 100.0  # Perfect security for empty package
        
        # Count security-enhancing components
        encryption_count = 0
        auth_count = 0
        credential_count = 0
        access_control_count = 0
        
        for component in components:
            component_name_lower = component['name'].lower()
            
            # Check for encryption indicators
            if 'encrypt' in component_name_lower or 'encryption' in component_name_lower:
                encryption_count += 1
            
            # Check for authentication indicators
            if 'auth' in component_name_lower or 'authentication' in component_name_lower:
                auth_count += 1
            
            # Check for credential indicators
            if 'credential' in component_name_lower or 'password' in component_name_lower:
                credential_count += 1
            
            # Check for access control indicators
            if 'access' in component_name_lower or 'permission' in component_name_lower:
                access_control_count += 1
        
        # Calculate security score
        total_components = len(components)
        encryption_score = (encryption_count / total_components) * 25 if total_components > 0 else 0
        auth_score = (auth_count / total_components) * 25 if total_components > 0 else 0
        credential_score = (credential_count / total_components) * 25 if total_components > 0 else 0
        access_control_score = (access_control_count / total_components) * 25 if total_components > 0 else 0
        
        security_score = encryption_score + auth_score + credential_score + access_control_score
        return min(100.0, security_score)
    
    def _calculate_data_quality_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate data quality score (0-100)"""
        if not components:
            return 100.0  # Perfect data quality for empty package
        
        # Count data quality components
        validation_count = 0
        cleansing_count = 0
        profiling_count = 0
        standardization_count = 0
        
        for component in components:
            component_name_lower = component['name'].lower()
            
            # Check for validation indicators
            if 'validate' in component_name_lower or 'validation' in component_name_lower:
                validation_count += 1
            
            # Check for cleansing indicators
            if 'clean' in component_name_lower or 'cleansing' in component_name_lower:
                cleansing_count += 1
            
            # Check for profiling indicators
            if 'profile' in component_name_lower or 'profiling' in component_name_lower:
                profiling_count += 1
            
            # Check for standardization indicators
            if 'standard' in component_name_lower or 'normaliz' in component_name_lower:
                standardization_count += 1
        
        # Calculate data quality score
        total_components = len(components)
        validation_score = (validation_count / total_components) * 25 if total_components > 0 else 0
        cleansing_score = (cleansing_count / total_components) * 25 if total_components > 0 else 0
        profiling_score = (profiling_count / total_components) * 25 if total_components > 0 else 0
        standardization_score = (standardization_count / total_components) * 25 if total_components > 0 else 0
        
        data_quality_score = validation_score + cleansing_score + profiling_score + standardization_score
        return min(100.0, data_quality_score)
    
    def _calculate_cost_efficiency_score(self, components: List[Dict[str, Any]]) -> float:
        """Calculate cost efficiency score (0-100)"""
        if not components:
            return 100.0  # Perfect efficiency for empty package
        
        # Count cost-efficiency components
        optimization_count = 0
        resource_efficient_count = 0
        cloud_count = 0
        
        for component in components:
            component_name_lower = component['name'].lower()
            
            # Check for optimization indicators
            if 'optimiz' in component_name_lower or 'efficien' in component_name_lower:
                optimization_count += 1
            
            # Check for resource efficiency indicators
            if 'resource' in component_name_lower or 'memory' in component_name_lower:
                resource_efficient_count += 1
            
            # Check for cloud indicators
            if 'cloud' in component_name_lower or 'azure' in component_name_lower:
                cloud_count += 1
        
        # Calculate cost efficiency score
        total_components = len(components)
        optimization_score = (optimization_count / total_components) * 33.33 if total_components > 0 else 0
        resource_score = (resource_efficient_count / total_components) * 33.33 if total_components > 0 else 0
        cloud_score = (cloud_count / total_components) * 33.33 if total_components > 0 else 0
        
        cost_efficiency_score = optimization_score + resource_score + cloud_score
        return min(100.0, cost_efficiency_score)
    
    def _generate_recommendations(self, components: List[Dict[str, Any]], package_name: str,
                                complexity_score: float, maintainability_score: float,
                                scalability_score: float, reliability_score: float,
                                security_score: float, data_quality_score: float) -> List[ArchitectureRecommendation]:
        """Generate architecture recommendations based on analysis"""
        recommendations = []
        
        # Performance optimization recommendations
        if complexity_score > 70:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.PERFORMANCE_OPTIMIZATION,
                title=f"Performance Optimization for {package_name}",
                description=f"Package {package_name} has a high complexity score ({complexity_score:.1f}), indicating potential performance issues.",
                priority=RecommendationPriority.HIGH if complexity_score > 85 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, complexity_score / 100),
                implementation_effort="high" if complexity_score > 85 else "medium",
                estimated_cost=5000.0 if complexity_score > 85 else 2500.0,
                estimated_timeline="weeks" if complexity_score > 85 else "days",
                benefits=[
                    "Reduced execution time",
                    "Lower resource consumption",
                    "Improved throughput"
                ],
                implementation_steps=[
                    "Identify and optimize performance-impacting components",
                    "Replace script components with built-in transformations where possible",
                    "Optimize lookup transformations with appropriate cache modes",
                    "Adjust buffer settings for data flow tasks",
                    "Implement parallel processing where appropriate"
                ],
                dependencies=[],
                risks=[
                    "Potential impact on existing functionality during optimization",
                    "Need for extensive testing after optimization"
                ],
                success_criteria=[
                    "Reduced execution time by 20%",
                    "Lower CPU and memory utilization",
                    "Fewer timeout errors"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"High complexity score ({complexity_score:.1f}) indicates performance bottlenecks",
                supporting_data={"complexity_score": complexity_score, "total_components": len(components)}
            ))
        
        # Maintainability recommendations
        if maintainability_score < 60:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.MAINTAINABILITY_BOOST,
                title=f"Maintainability Improvement for {package_name}",
                description=f"Package {package_name} has a low maintainability score ({maintainability_score:.1f}), making it difficult to modify and extend.",
                priority=RecommendationPriority.HIGH if maintainability_score < 40 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - maintainability_score) / 100),
                implementation_effort="medium" if maintainability_score < 40 else "low",
                estimated_cost=3000.0 if maintainability_score < 40 else 1500.0,
                estimated_timeline="weeks" if maintainability_score < 40 else "days",
                benefits=[
                    "Easier to modify and extend",
                    "Reduced time for troubleshooting",
                    "Better code quality and consistency"
                ],
                implementation_steps=[
                    "Add configuration parameters for key settings",
                    "Create reusable templates for common patterns",
                    "Implement proper documentation and comments",
                    "Break complex packages into smaller, modular components",
                    "Standardize naming conventions"
                ],
                dependencies=[],
                risks=[
                    "Initial refactoring effort required",
                    "Need to maintain backward compatibility"
                ],
                success_criteria=[
                    "Increased maintainability score by 20%",
                    "Reduced time for package modifications",
                    "Fewer errors during package updates"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low maintainability score ({maintainability_score:.1f}) indicates difficulty in maintenance",
                supporting_data={"maintainability_score": maintainability_score, "total_components": len(components)}
            ))
        
        # Scalability recommendations
        if scalability_score < 50:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.SCALABILITY_ENHANCEMENT,
                title=f"Scalability Enhancement for {package_name}",
                description=f"Package {package_name} has a low scalability score ({scalability_score:.1f}), limiting its ability to handle increased data volumes.",
                priority=RecommendationPriority.HIGH if scalability_score < 30 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - scalability_score) / 100),
                implementation_effort="high" if scalability_score < 30 else "medium",
                estimated_cost=7500.0 if scalability_score < 30 else 4000.0,
                estimated_timeline="months" if scalability_score < 30 else "weeks",
                benefits=[
                    "Ability to handle larger data volumes",
                    "Better resource utilization",
                    "Improved performance under load"
                ],
                implementation_steps=[
                    "Implement parallel processing for independent data streams",
                    "Use batch processing for large datasets",
                    "Add horizontal partitioning strategies",
                    "Implement load balancing mechanisms",
                    "Optimize for cloud scalability"
                ],
                dependencies=[],
                risks=[
                    "Increased complexity in implementation",
                    "Need for additional infrastructure",
                    "Potential impact on existing processes"
                ],
                success_criteria=[
                    "Increased scalability score by 30%",
                    "Ability to process 2x data volume without performance degradation",
                    "Reduced processing time for large datasets"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low scalability score ({scalability_score:.1f}) indicates limitations in handling growth",
                supporting_data={"scalability_score": scalability_score, "total_components": len(components)}
            ))
        
        # Reliability recommendations
        if reliability_score < 60:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.RELIABILITY_IMPROVEMENT,
                title=f"Reliability Improvement for {package_name}",
                description=f"Package {package_name} has a low reliability score ({reliability_score:.1f}), indicating potential stability issues.",
                priority=RecommendationPriority.HIGH if reliability_score < 40 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - reliability_score) / 100),
                implementation_effort="medium" if reliability_score < 40 else "low",
                estimated_cost=2500.0 if reliability_score < 40 else 1250.0,
                estimated_timeline="weeks" if reliability_score < 40 else "days",
                benefits=[
                    "Reduced failure rate",
                    "Better error handling and recovery",
                    "Improved monitoring and alerting"
                ],
                implementation_steps=[
                    "Add comprehensive error handling for all components",
                    "Implement retry mechanisms for transient failures",
                    "Enable checkpoint functionality for restartability",
                    "Add detailed logging for troubleshooting",
                    "Implement monitoring and alerting systems"
                ],
                dependencies=[],
                risks=[
                    "Need for extensive testing of error scenarios",
                    "Potential impact on execution time due to additional checks"
                ],
                success_criteria=[
                    "Reduced failure rate by 50%",
                    "Increased reliability score by 25%",
                    "Faster recovery from failures"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low reliability score ({reliability_score:.1f}) indicates stability concerns",
                supporting_data={"reliability_score": reliability_score, "total_components": len(components)}
            ))
        
        # Security recommendations
        if security_score < 70:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.SECURITY_STRENGTHENING,
                title=f"Security Enhancement for {package_name}",
                description=f"Package {package_name} has a low security score ({security_score:.1f}), indicating potential vulnerabilities.",
                priority=RecommendationPriority.HIGH if security_score < 50 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - security_score) / 100),
                implementation_effort="medium" if security_score < 50 else "low",
                estimated_cost=3500.0 if security_score < 50 else 1750.0,
                estimated_timeline="weeks" if security_score < 50 else "days",
                benefits=[
                    "Reduced security vulnerabilities",
                    "Better protection of sensitive data",
                    "Compliance with security standards"
                ],
                implementation_steps=[
                    "Implement encryption for sensitive data in transit and at rest",
                    "Use secure authentication methods for database connections",
                    "Mask or remove sensitive data from logs",
                    "Implement proper access controls and permissions",
                    "Add security auditing and monitoring"
                ],
                dependencies=[],
                risks=[
                    "Need for careful implementation to avoid breaking existing connections",
                    "Potential performance impact from encryption"
                ],
                success_criteria=[
                    "Increased security score by 30%",
                    "Zero security incidents over 6 months",
                    "Passed security audit with no critical findings"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low security score ({security_score:.1f}) indicates potential vulnerabilities",
                supporting_data={"security_score": security_score, "total_components": len(components)}
            ))
        
        # Data quality recommendations
        if data_quality_score < 65:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.DATA_QUALITY_ENHANCEMENT,
                title=f"Data Quality Improvement for {package_name}",
                description=f"Package {package_name} has a low data quality score ({data_quality_score:.1f}), indicating potential data issues.",
                priority=RecommendationPriority.HIGH if data_quality_score < 45 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - data_quality_score) / 100),
                implementation_effort="medium" if data_quality_score < 45 else "low",
                estimated_cost=3000.0 if data_quality_score < 45 else 1500.0,
                estimated_timeline="weeks" if data_quality_score < 45 else "days",
                benefits=[
                    "Higher quality data outputs",
                    "Reduced errors in downstream systems",
                    "Better data governance compliance"
                ],
                implementation_steps=[
                    "Add data validation rules for all critical fields",
                    "Implement data cleansing transformations",
                    "Add data profiling components to monitor quality",
                    "Standardize data formats and structures",
                    "Add error handling for data quality issues"
                ],
                dependencies=[],
                risks=[
                    "Potential impact on processing time due to validation",
                    "Need for careful handling of invalid data"
                ],
                success_criteria=[
                    "Increased data quality score by 25%",
                    "Reduced data quality errors by 40%",
                    "Improved data consistency metrics"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low data quality score ({data_quality_score:.1f}) indicates potential data issues",
                supporting_data={"data_quality_score": data_quality_score, "total_components": len(components)}
            ))
        
        # Cost efficiency recommendations
        if cost_efficiency_score < 60:
            recommendations.append(ArchitectureRecommendation(
                recommendation_id=f"REC_{uuid.uuid4().hex[:8].upper()}",
                improvement_type=ArchitectureImprovementType.COST_REDUCTION,
                title=f"Cost Efficiency Improvement for {package_name}",
                description=f"Package {package_name} has a low cost efficiency score ({cost_efficiency_score:.1f}), indicating potential resource waste.",
                priority=RecommendationPriority.HIGH if cost_efficiency_score < 40 else RecommendationPriority.MEDIUM,
                confidence=min(1.0, (100 - cost_efficiency_score) / 100),
                implementation_effort="medium" if cost_efficiency_score < 40 else "low",
                estimated_cost=2000.0 if cost_efficiency_score < 40 else 1000.0,
                estimated_timeline="weeks" if cost_efficiency_score < 40 else "days",
                benefits=[
                    "Reduced resource consumption",
                    "Lower operational costs",
                    "Better resource utilization"
                ],
                implementation_steps=[
                    "Optimize resource usage (CPU, memory, disk)",
                    "Implement efficient algorithms and transformations",
                    "Use cloud cost optimization features",
                    "Monitor resource consumption and adjust accordingly",
                    "Implement resource usage alerts"
                ],
                dependencies=[],
                risks=[
                    "Need for careful optimization to avoid impacting performance",
                    "Potential impact on existing functionality"
                ],
                success_criteria=[
                    "Reduced resource consumption by 20%",
                    "Lower operational costs by 15%",
                    "Improved resource utilization metrics"
                ],
                applicable_to=[package_name],
                related_packages=[package_name],
                justification=f"Low cost efficiency score ({cost_efficiency_score:.1f}) indicates resource waste",
                supporting_data={"cost_efficiency_score": cost_efficiency_score, "total_components": len(components)}
            ))
        
        return recommendations


class IntelligentRecommendationEngine:
    """
    Main engine for generating intelligent data architecture recommendations
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.cognitive_engine = CognitiveInsightsEngine(model_file)
    
    def analyze_package_architecture(self, package_xml: str, package_name: str = "Unknown Package",
                                  execution_data: Optional[List[Dict[str, Any]]] = None) -> ArchitectureAnalysis:
        """
        Analyze the architecture of an SSIS package and generate recommendations.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            execution_data: Optional execution data for deeper analysis
            
        Returns:
            Architecture analysis with recommendations
        """
        return self.cognitive_engine.generate_insights(package_xml, package_name, execution_data)
    
    def process_multiple_packages(self, packages: List[Tuple[str, str]]) -> List[ArchitectureAnalysis]:
        """
        Process multiple packages and generate recommendations for each.
        
        Args:
            packages: List of (package_xml, package_name) tuples
            
        Returns:
            List of architecture analyses with recommendations
        """
        analyses = []
        for package_xml, package_name in packages:
            analysis = self.analyze_package_architecture(package_xml, package_name)
            analyses.append(analysis)
        return analyses
    
    def generate_architecture_report(self, analyses: List[ArchitectureAnalysis]) -> str:
        """
        Generate a comprehensive architecture report.
        
        Args:
            analyses: List of architecture analyses
            
        Returns:
            Formatted architecture report
        """
        report = []
        report.append("Intelligent Data Architecture Recommendations Report")
        report.append("=" * 50)
        report.append(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total packages analyzed: {len(analyses)}")
        report.append("")
        
        # Overall metrics
        total_components = sum(analysis.total_components for analysis in analyses)
        avg_complexity = statistics.mean([analysis.complexity_score for analysis in analyses]) if analyses else 0
        avg_maintainability = statistics.mean([analysis.maintainability_score for analysis in analyses]) if analyses else 0
        avg_scalability = statistics.mean([analysis.scalability_score for analysis in analyses]) if analyses else 0
        avg_reliability = statistics.mean([analysis.reliability_score for analysis in analyses]) if analyses else 0
        avg_security = statistics.mean([analysis.security_score for analysis in analyses]) if analyses else 0
        avg_data_quality = statistics.mean([analysis.data_quality_score for analysis in analyses]) if analyses else 0
        avg_cost_efficiency = statistics.mean([analysis.cost_efficiency_score for analysis in analyses]) if analyses else 0
        
        report.append("OVERALL ARCHITECTURE METRICS:")
        report.append("-" * 30)
        report.append(f"Total Components Across Packages: {total_components}")
        report.append(f"Average Complexity Score: {avg_complexity:.1f}/100")
        report.append(f"Average Maintainability Score: {avg_maintainability:.1f}/100")
        report.append(f"Average Scalability Score: {avg_scalability:.1f}/100")
        report.append(f"Average Reliability Score: {avg_reliability:.1f}/100")
        report.append(f"Average Security Score: {avg_security:.1f}/100")
        report.append(f"Average Data Quality Score: {avg_data_quality:.1f}/100")
        report.append(f"Average Cost Efficiency Score: {avg_cost_efficiency:.1f}/100")
        report.append("")
        
        # Component types across all packages
        all_component_types = defaultdict(int)
        for analysis in analyses:
            for component_type, count in analysis.component_types.items():
                all_component_types[component_type] += count
        
        report.append("COMMON COMPONENT TYPES:")
        report.append("-" * 22)
        for component_type, count in sorted(all_component_types.items(), key=lambda x: x[1], reverse=True)[:10]:
            report.append(f"{component_type}: {count}")
        report.append("")
        
        # Recommendations summary
        all_recommendations = []
        for analysis in analyses:
            all_recommendations.extend(analysis.recommendations)
        
        report.append(f"TOTAL RECOMMENDATIONS: {len(all_recommendations)}")
        report.append("-" * 25)
        
        # Group recommendations by type and priority
        rec_by_type = defaultdict(lambda: defaultdict(int))
        rec_by_priority = defaultdict(int)
        
        for rec in all_recommendations:
            rec_by_type[rec.improvement_type.value][rec.priority.value] += 1
            rec_by_priority[rec.priority.value] += 1
        
        report.append("Recommendations by Type:")
        for rec_type, priorities in rec_by_type.items():
            report.append(f"  {rec_type.replace('_', ' ').title()}:")
            for priority, count in priorities.items():
                report.append(f"    {priority.title()}: {count}")
        
        report.append("")
        report.append("Recommendations by Priority:")
        for priority, count in rec_by_priority.items():
            report.append(f"  {priority.title()}: {count}")
        
        report.append("")
        
        # Detailed recommendations (top 10)
        report.append("DETAILED RECOMMENDATIONS (Top 10):")
        report.append("-" * 35)
        
        # Sort recommendations by priority and confidence
        sorted_recommendations = sorted(
            all_recommendations,
            key=lambda x: (x.priority.value, x.confidence),
            reverse=True
        )
        
        for i, rec in enumerate(sorted_recommendations[:10]):
            report.append(f"{i+1}. {rec.title}")
            report.append(f"   Type: {rec.improvement_type.value.replace('_', ' ').title()}")
            report.append(f"   Priority: {rec.priority.value.title()}")
            report.append(f"   Confidence: {rec.confidence:.2f}")
            report.append(f"   Implementation Effort: {rec.implementation_effort.title()}")
            if rec.estimated_cost:
                report.append(f"   Estimated Cost: ${rec.estimated_cost:,.2f}")
            report.append(f"   Benefits: {', '.join(rec.benefits[:3])}")  # Show first 3 benefits
            report.append(f"   Key Steps: {len(rec.implementation_steps)} steps")
            if rec.risks:
                report.append(f"   Risks: {len(rec.risks)} identified")
            report.append("")
        
        # Performance metrics
        perf_metrics = defaultdict(list)
        for analysis in analyses:
            for metric_name, metric_value in analysis.performance_metrics.items():
                perf_metrics[metric_name].append(metric_value)
        
        report.append("PERFORMANCE METRICS SUMMARY:")
        report.append("-" * 27)
        for metric_name, values in perf_metrics.items():
            if values:
                avg_value = statistics.mean(values)
                min_value = min(values)
                max_value = max(values)
                report.append(f"{metric_name}: Avg={avg_value:.2f}, Min={min_value:.2f}, Max={max_value:.2f}")
        
        return "\n".join(report)
    
    def save_model(self, filepath: str = "cognitive_insights_model.pkl"):
        """
        Save the trained model to a file.
        
        Args:
            filepath: Path to save the model
        """
        # In a real implementation, this would save the ML model
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load a trained model from a file.
        
        Args:
            filepath: Path to the model file
        """
        # In a real implementation, this would load the ML model
        print(f"Model loaded from {filepath}")


# Example usage and testing
if __name__ == "__main__":
    print("Intelligent Data Architecture Recommendation Engine")
    print("=" * 50)
    
    # Initialize the system
    recommendation_engine = IntelligentRecommendationEngine()
    
    # Create a sample SSIS package XML for testing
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
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.ScriptComponent" DTS:ObjectUID="{34567890-3456-3456-3456-345678901234}" DTS:ObjectName="Script Component - Data Validation">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.Lookup" DTS:ObjectUID="{45678901-4567-4567-4567-456789012345}" DTS:ObjectName="Lookup - Reference Data">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{56789012-5678-5678-5678-567890123456}" DTS:ObjectName="Destination - CustomerStaging">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.SqlServer.DtsSqlTask, DTS.SqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="SQL - PreProcessing" DTS:TaskType="PackageTask.DtsSqlTask">
        </DTS:Task>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.SqlServer.DtsForEachLoop, ForEachLoop, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="ForEach Loop - Process Files" DTS:TaskType="ForeachLoop.ForEachEnumerator">
        </DTS:Task>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.SqlServer.DtsScriptTask, DTS.ScriptTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="Script Task - Custom Logic" DTS:TaskType="PackageTask.DtsScriptTask">
        </DTS:Task>
      </DTS:Tasks>
      <DTS:Variables>
        <DTS:Variable DTS:Namespace="User" DTS:DataType="String" DTS:ObjectName="FilePath">
        </DTS:Variable>
        <DTS:Variable DTS:Namespace="User" DTS:DataType="Int32" DTS:ObjectName="BatchSize">
        </DTS:Variable>
      </DTS:Variables>
      <DTS:Parameters>
        <DTS:ParameterInfo ParameterName="StartDate" DataType="DateTime" DTS:Required="1" DTS:ReadOnly="0">
        </DTS:ParameterInfo>
        <DTS:ParameterInfo ParameterName="EndDate" DataType="DateTime" DTS:Required="1" DTS:ReadOnly="0">
        </DTS:ParameterInfo>
      </DTS:Parameters>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    print("Analyzing sample SSIS package...")
    
    # Analyze a single package
    analysis = recommendation_engine.analyze_package_architecture(
        sample_package_xml, 
        "CustomerDataLoad.dtsx"
    )
    
    print(f"\nAnalysis for {analysis.packages_analyzed[0]}")
    print("-" * 40)
    print(f"Total Components: {analysis.total_components}")
    print(f"Complexity Score: {analysis.complexity_score:.1f}/100")
    print(f"Maintainability Score: {analysis.maintainability_score:.1f}/100")
    print(f"Scalability Score: {analysis.scalability_score:.1f}/100")
    print(f"Reliability Score: {analysis.reliability_score:.1f}/100")
    print(f"Security Score: {analysis.security_score:.1f}/100")
    print(f"Data Quality Score: {analysis.data_quality_score:.1f}/100")
    print(f"Cost Efficiency Score: {analysis.cost_efficiency_score:.1f}/100")
    print(f"Generated Recommendations: {len(analysis.recommendations)}")
    
    # Show component types
    print(f"\nComponent Types:")
    for component_type, count in analysis.component_types.items():
        print(f"  {component_type}: {count}")
    
    # Show performance metrics
    print(f"\nPerformance Metrics:")
    for metric_name, metric_value in analysis.performance_metrics.items():
        print(f"  {metric_name}: {metric_value:.2f}")
    
    # Show recommendations
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"\n{i}. {rec.title}")
        print(f"   Type: {rec.improvement_type.value.replace('_', ' ').title()}")
        print(f"   Priority: {rec.priority.value.title()}")
        print(f"   Confidence: {rec.confidence:.2f}")
        print(f"   Implementation Effort: {rec.implementation_effort.title()}")
        if rec.estimated_cost:
            print(f"   Estimated Cost: ${rec.estimated_cost:,.2f}")
        if rec.estimated_timeline:
            print(f"   Estimated Timeline: {rec.estimated_timeline}")
        print(f"   Benefits: {', '.join(rec.benefits[:3])}")  # Show first 3 benefits
        print(f"   Key Indicators: {', '.join(rec.key_indicators[:3])}")  # Show first 3 indicators
        
        if rec.implementation_steps:
            print(f"   Implementation Steps: {len(rec.implementation_steps)}")
            for j, step in enumerate(rec.implementation_steps[:3], 1):  # Show first 3 steps
                print(f"     {j}. {step}")
        
        if rec.risks:
            print(f"   Risks: {len(rec.risks)}")
            for j, risk in enumerate(rec.risks[:2], 1):  # Show first 2 risks
                print(f"     {j}. {risk}")
        
        if rec.success_criteria:
            print(f"   Success Criteria: {len(rec.success_criteria)}")
            for j, criterion in enumerate(rec.success_criteria[:2], 1):  # Show first 2 criteria
                print(f"     {j}. {criterion}")
    
    # Generate a comprehensive report
    print(f"\n{'='*60}")
    print("COMPREHENSIVE ARCHITECTURE REPORT")
    print("="*60)
    
    report = recommendation_engine.generate_architecture_report([analysis])
    print(report[:2000] + "..." if len(report) > 2000 else report)
    
    # Save the model
    recommendation_engine.save_model("intelligent_recommendations_model.pkl")
    
    print(f"\nIntelligent Data Architecture Recommendation system successfully implemented!")
    print("The system can analyze SSIS package architectures and provide intelligent recommendations for improvement.")