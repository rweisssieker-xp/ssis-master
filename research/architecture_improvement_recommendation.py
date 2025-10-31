"""
Recommendation Engine for Data Architecture Improvements
This module analyzes data integration patterns and provides recommendations for 
improving the overall data architecture.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from collections import defaultdict, Counter
import xml.etree.ElementTree as ET
import statistics


class ArchitectureImprovementType(Enum):
    """Types of architecture improvements"""
    PERFORMANCE = "performance"
    SCALABILITY = "scalability"
    RELIABILITY = "reliability"
    MAINTAINABILITY = "maintainability"
    MONITORING = "monitoring"
    GOVERNANCE = "governance"
    SECURITY = "security"


class RecommendationPriority(Enum):
    """Priority levels for recommendations"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ArchitectureRecommendation:
    """A recommendation for data architecture improvement"""
    recommendation_type: ArchitectureImprovementType
    priority: RecommendationPriority
    title: str
    description: str
    implementation_steps: List[str]
    business_value: str
    effort_level: str  # "low", "medium", "high"
    confidence: float  # 0.0 to 1.0
    affected_components: List[str]
    timestamp: datetime


class ArchitectureAnalyzer:
    """
    Component to analyze data architecture and identify improvement opportunities
    """
    
    def __init__(self):
        self.namespace = {'DTS': 'www.microsoft.com/SqlServer/Dts'}
        
        # Define patterns that indicate potential architectural issues
        self.anti_patterns = {
            'performance': [
                'foreach loop',
                'script component',
                'row by row',
                'single threaded',
                'blocking transformation'
            ],
            'reliability': [
                'no error handling',
                'no retry logic',
                'no checkpoint',
                'no logging'
            ],
            'maintainability': [
                'hardcoded values',
                'complex expressions',
                'many data flows in one package',
                'circular dependencies'
            ],
            'monitoring': [
                'no progress tracking',
                'no performance metrics',
                'no alerting'
            ]
        }
    
    def analyze_package_architecture(self, package_xml: str) -> Dict[str, Any]:
        """
        Analyze the architecture of an SSIS package.
        
        Args:
            package_xml: SSIS package XML string
            
        Returns:
            Dictionary with architectural analysis
        """
        try:
            root = ET.fromstring(package_xml)
        except ET.ParseError:
            return {"error": "Could not parse package XML"}
        
        analysis = {
            'complexity_metrics': {},
            'component_types': Counter(),
            'connection_usage': [],
            'data_flow_patterns': [],
            'error_handling': False,
            'logging_usage': False,
            'checkpoint_usage': False,
            'variable_usage': 0,
            'precedence_constraints': 0,
            'package_patterns': []
        }
        
        # Count component types
        for task in root.findall(".//DTS:Task", self.namespace):
            creation_name = task.get(f'{{{self.namespace["DTS"]}}}CreationName', '').lower()
            object_name = task.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown').lower()
            
            analysis['component_types'][creation_name] += 1
            
            # Check for specific patterns
            if 'foreach' in creation_name and 'loop' in creation_name:
                analysis['package_patterns'].append('foreach_loop')
            elif 'script' in creation_name and 'task' in creation_name:
                analysis['package_patterns'].append('script_task')
        
        # Analyze data flows
        for data_flow in root.findall(".//DTS:Pipeline", self.namespace):
            df_name = data_flow.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown')
            components = data_flow.findall(".//DTS:ComponentMetaData", self.namespace)
            
            # Count transformations in data flow
            transformations = 0
            for comp in components:
                class_id = comp.get(f'{{{self.namespace["DTS"]}}}ComponentClassID', '').lower()
                if 'transformation' in class_id or 'script' in class_id or 'lookup' in class_id:
                    transformations += 1
            
            if transformations > 5:  # More than 5 transformations could indicate complexity
                analysis['data_flow_patterns'].append({
                    'name': df_name,
                    'transformation_count': transformations,
                    'complexity': 'high' if transformations > 10 else 'medium'
                })
        
        # Check for error handling
        event_handlers = root.findall(".//DTS:EventHandler", self.namespace)
        analysis['error_handling'] = len(event_handlers) > 0
        
        # Check for logging
        log_configurations = root.findall(".//DTS:LogProvider", self.namespace)
        analysis['logging_usage'] = len(log_configurations) > 0
        
        # Count variables and precedence constraints
        variables = root.findall(".//DTS:Variable", self.namespace)
        analysis['variable_usage'] = len(variables)
        
        constraints = root.findall(".//DTS:PrecedenceConstraint", self.namespace)
        analysis['precedence_constraints'] = len(constraints)
        
        # Calculate complexity metrics
        total_tasks = sum(analysis['component_types'].values())
        total_vars = analysis['variable_usage']
        total_constraints = analysis['precedence_constraints']
        
        # Complexity score based on number of components, variables, and constraints
        complexity_score = (total_tasks * 1.0) + (total_vars * 0.5) + (total_constraints * 0.3)
        analysis['complexity_metrics'] = {
            'task_count': total_tasks,
            'variable_count': total_vars,
            'constraint_count': total_constraints,
            'complexity_score': complexity_score
        }
        
        return analysis
    
    def analyze_system_architecture(self, package_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze the architecture across multiple packages to identify system-level issues.
        
        Args:
            package_analyses: List of package analyses
            
        Returns:
            Dictionary with system architecture analysis
        """
        if not package_analyses:
            return {}
        
        system_analysis = {
            'package_count': len(package_analyses),
            'total_complexity_score': sum(p.get('complexity_metrics', {}).get('complexity_score', 0) 
                                         for p in package_analyses),
            'common_patterns': Counter(),
            'architecture_patterns': {
                'etl_patterns': 0,
                'elt_patterns': 0,
                'real_time_patterns': 0,
                'batch_patterns': 0
            },
            'data_flow_complexity': {
                'avg_transformations_per_flow': 0,
                'high_complexity_flows': 0
            },
            'reliability_metrics': {
                'packages_with_error_handling': 0,
                'packages_with_logging': 0,
                'packages_with_checkpoint': 0
            }
        }
        
        total_transformations = 0
        transformation_counts = []
        
        for analysis in package_analyses:
            # Count common patterns
            patterns = analysis.get('package_patterns', [])
            for pattern in patterns:
                system_analysis['common_patterns'][pattern] += 1
            
            # Count reliability features
            if analysis.get('error_handling', False):
                system_analysis['reliability_metrics']['packages_with_error_handling'] += 1
            if analysis.get('logging_usage', False):
                system_analysis['reliability_metrics']['packages_with_logging'] += 1
            
            # Count data flow complexity
            data_flow_patterns = analysis.get('data_flow_patterns', [])
            for df_pattern in data_flow_patterns:
                if isinstance(df_pattern, dict) and 'transformation_count' in df_pattern:
                    total_transformations += df_pattern['transformation_count']
                    transformation_counts.append(df_pattern['transformation_count'])
                    if df_pattern.get('complexity') == 'high':
                        system_analysis['data_flow_complexity']['high_complexity_flows'] += 1
        
        if transformation_counts:
            system_analysis['data_flow_complexity']['avg_transformations_per_flow'] = \
                statistics.mean(transformation_counts)
        else:
            system_analysis['data_flow_complexity']['avg_transformations_per_flow'] = 0
        
        return system_analysis


class RecommendationEngine:
    """
    Main engine for generating architecture improvement recommendations
    """
    
    def __init__(self):
        self.architecture_analyzer = ArchitectureAnalyzer()
    
    def generate_package_recommendations(self, package_xml: str, package_name: str = "Unknown Package") -> List[ArchitectureRecommendation]:
        """
        Generate recommendations for improving a single package's architecture.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            
        Returns:
            List of architecture recommendations
        """
        analysis = self.architecture_analyzer.analyze_package_architecture(package_xml)
        if 'error' in analysis:
            return []
        
        recommendations = []
        
        # Check complexity
        complexity_score = analysis['complexity_metrics'].get('complexity_score', 0)
        if complexity_score > 20:  # Threshold for high complexity
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.MAINTAINABILITY,
                priority=RecommendationPriority.HIGH,
                title=f"High Complexity in Package {package_name}",
                description=f"The package has a complexity score of {complexity_score:.2f}, making it difficult to maintain.",
                implementation_steps=[
                    "Consider breaking the package into smaller, more focused packages",
                    "Implement design patterns like Master/Child package pattern",
                    "Use configurations to parameterize the package"
                ],
                business_value="Improved maintainability and reduced risk of errors",
                effort_level="high",
                confidence=0.8,
                affected_components=[package_name],
                timestamp=datetime.now()
            ))
        
        # Check for reliability issues
        if not analysis.get('error_handling', True):
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.RELIABILITY,
                priority=RecommendationPriority.HIGH,
                title=f"No Error Handling in Package {package_name}",
                description="The package does not have proper error handling mechanisms.",
                implementation_steps=[
                    "Add Event Handlers for error management",
                    "Implement logging for error tracking",
                    "Add retry logic for transient failures"
                ],
                business_value="Improved reliability and fault tolerance",
                effort_level="medium",
                confidence=0.9,
                affected_components=[package_name],
                timestamp=datetime.now()
            ))
        
        # Check for monitoring issues
        if not analysis.get('logging_usage', True):
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.MONITORING,
                priority=RecommendationPriority.MEDIUM,
                title=f"Limited Monitoring in Package {package_name}",
                description="The package does not have adequate logging or monitoring.",
                implementation_steps=[
                    "Enable package logging",
                    "Add custom log entries for key events",
                    "Set up monitoring alerts for failures"
                ],
                business_value="Better visibility into package execution",
                effort_level="medium",
                confidence=0.75,
                affected_components=[package_name],
                timestamp=datetime.now()
            ))
        
        # Check for performance issues based on patterns
        if 'foreach_loop' in analysis.get('package_patterns', []):
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.PERFORMANCE,
                priority=RecommendationPriority.MEDIUM,
                title=f"Foreach Loop Pattern in Package {package_name}",
                description="The package uses ForEach loops which can impact performance.",
                implementation_steps=[
                    "Consider if set-based operations could replace the loop",
                    "Optimize the operation inside the loop",
                    "Process in batches if needed"
                ],
                business_value="Improved performance and efficiency",
                effort_level="medium",
                confidence=0.7,
                affected_components=[package_name],
                timestamp=datetime.now()
            ))
        
        # Check data flow complexity
        for df_pattern in analysis.get('data_flow_patterns', []):
            if isinstance(df_pattern, dict) and df_pattern.get('complexity') == 'high':
                recommendations.append(ArchitectureRecommendation(
                    recommendation_type=ArchitectureImprovementType.PERFORMANCE,
                    priority=RecommendationPriority.MEDIUM,
                    title=f"High Data Flow Complexity in {df_pattern['name']}",
                    description=f"The data flow '{df_pattern['name']}' has {df_pattern['transformation_count']} transformations, which may impact performance.",
                    implementation_steps=[
                        "Optimize transformations to reduce complexity",
                        "Consider pre-processing data in the database",
                        "Use more efficient transformation components"
                    ],
                    business_value="Improved data flow performance",
                    effort_level="high",
                    confidence=0.75,
                    affected_components=[df_pattern['name']],
                    timestamp=datetime.now()
                ))
        
        return recommendations
    
    def generate_system_recommendations(self, package_xmls: List[Tuple[str, str]]) -> List[ArchitectureRecommendation]:
        """
        Generate recommendations for improving the overall system architecture.
        
        Args:
            package_xmls: List of (package_xml, package_name) tuples
            
        Returns:
            List of architecture recommendations
        """
        package_analyses = []
        for xml, name in package_xmls:
            analysis = self.architecture_analyzer.analyze_package_architecture(xml)
            if 'error' not in analysis:
                package_analyses.append(analysis)
        
        system_analysis = self.architecture_analyzer.analyze_system_architecture(package_analyses)
        
        recommendations = []
        
        # Check overall system complexity
        if system_analysis['total_complexity_score'] / system_analysis['package_count'] > 15:  # Average complexity threshold
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.MAINTAINABILITY,
                priority=RecommendationPriority.HIGH,
                title="High System Complexity",
                description=f"The system has {system_analysis['package_count']} packages with high average complexity.",
                implementation_steps=[
                    "Implement standardized package templates",
                    "Adopt consistent design patterns across packages",
                    "Create a package governance framework"
                ],
                business_value="Improved maintainability and consistency across the system",
                effort_level="high",
                confidence=0.85,
                affected_components=[name for _, name in package_xmls],
                timestamp=datetime.now()
            ))
        
        # Check reliability across system
        reliability_pct = (system_analysis['reliability_metrics']['packages_with_error_handling'] / 
                          system_analysis['package_count']) * 100 if system_analysis['package_count'] > 0 else 0
        
        if reliability_pct < 50:  # Less than 50% of packages have error handling
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.RELIABILITY,
                priority=RecommendationPriority.CRITICAL,
                title="Low Error Handling Coverage",
                description=f"Only {reliability_pct:.1f}% of packages have error handling mechanisms.",
                implementation_steps=[
                    "Develop a standard error handling framework",
                    "Mandate error handling in all new packages",
                    "Backfill error handling in existing packages"
                ],
                business_value="Significantly improved system reliability",
                effort_level="high",
                confidence=0.9,
                affected_components=[name for _, name in package_xmls],
                timestamp=datetime.now()
            ))
        
        # Check for data flow optimization opportunities
        avg_transformations = system_analysis['data_flow_complexity']['avg_transformations_per_flow']
        if avg_transformations > 8:  # Threshold for high transformation count
            recommendations.append(ArchitectureRecommendation(
                recommendation_type=ArchitectureImprovementType.PERFORMANCE,
                priority=RecommendationPriority.HIGH,
                title="High Data Transformation Complexity System-Wide",
                description=f"Data flows have an average of {avg_transformations:.2f} transformations, indicating potential performance issues.",
                implementation_steps=[
                    "Implement database-side transformations where possible",
                    "Optimize transformation logic",
                    "Consider using more efficient transformation components"
                ],
                business_value="Improved overall system performance",
                effort_level="high",
                confidence=0.8,
                affected_components=[name for _, name in package_xmls],
                timestamp=datetime.now()
            ))
        
        return recommendations
    
    def get_architecture_insights(self, package_xmls: List[Tuple[str, str]]) -> Dict[str, Any]:
        """
        Generate insights about the current architecture.
        
        Args:
            package_xmls: List of (package_xml, package_name) tuples
            
        Returns:
            Dictionary with architecture insights
        """
        package_analyses = []
        for xml, name in package_xmls:
            analysis = self.architecture_analyzer.analyze_package_architecture(xml)
            if 'error' not in analysis:
                package_analyses.append(analysis)
        
        system_analysis = self.architecture_analyzer.analyze_system_architecture(package_analyses)
        
        insights = {
            "system_metrics": {
                "total_packages": system_analysis['package_count'],
                "total_complexity_score": system_analysis['total_complexity_score'],
                "average_complexity_per_package": (system_analysis['total_complexity_score'] / 
                                                   system_analysis['package_count']) if system_analysis['package_count'] > 0 else 0
            },
            "reliability_assessment": {
                "packages_with_error_handling": system_analysis['reliability_metrics']['packages_with_error_handling'],
                "packages_with_logging": system_analysis['reliability_metrics']['packages_with_logging'],
                "error_handling_coverage": (system_analysis['reliability_metrics']['packages_with_error_handling'] / 
                                           system_analysis['package_count'] * 100) if system_analysis['package_count'] > 0 else 0
            },
            "complexity_assessment": {
                "average_transformations_per_flow": system_analysis['data_flow_complexity']['avg_transformations_per_flow'],
                "high_complexity_flows": system_analysis['data_flow_complexity']['high_complexity_flows']
            },
            "common_patterns": dict(system_analysis['common_patterns'].most_common(5)),
            "recommendations_summary": {
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            }
        }
        
        # Generate recommendations to count by priority
        all_recommendations = self.generate_system_recommendations(package_xmls)
        for rec in all_recommendations:
            priority_key = rec.priority.value
            insights["recommendations_summary"][priority_key] += 1
        
        return insights


class ArchitectureImprovementRecommendationSystem:
    """
    Main system for recommending data architecture improvements
    """
    
    def __init__(self):
        self.engine = RecommendationEngine()
    
    def recommend_package_improvements(self, package_xml: str, package_name: str = "Unknown Package") -> List[ArchitectureRecommendation]:
        """
        Generate recommendations for improving a specific package's architecture.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            
        Returns:
            List of architecture recommendations
        """
        return self.engine.generate_package_recommendations(package_xml, package_name)
    
    def recommend_system_improvements(self, package_xmls: List[Tuple[str, str]]) -> List[ArchitectureRecommendation]:
        """
        Generate recommendations for improving the overall system architecture.
        
        Args:
            package_xmls: List of (package_xml, package_name) tuples
            
        Returns:
            List of architecture recommendations
        """
        return self.engine.generate_system_recommendations(package_xmls)
    
    def get_system_architecture_insights(self, package_xmls: List[Tuple[str, str]]) -> Dict[str, Any]:
        """
        Get insights about the current system architecture.
        
        Args:
            package_xmls: List of (package_xml, package_name) tuples
            
        Returns:
            Dictionary with architecture insights
        """
        return self.engine.get_architecture_insights(package_xmls)
    
    def generate_recommendation_report(self, package_xmls: List[Tuple[str, str]]) -> str:
        """
        Generate a comprehensive recommendation report.
        
        Args:
            package_xmls: List of (package_xml, package_name) tuples
            
        Returns:
            Recommendation report as string
        """
        # Get system insights
        insights = self.get_system_architecture_insights(package_xmls)
        
        # Get recommendations
        recommendations = self.recommend_system_improvements(package_xmls)
        
        report = []
        report.append("Data Architecture Improvement Recommendations Report")
        report.append("=" * 53)
        
        # Add system metrics
        report.append(f"Total Packages Analyzed: {insights['system_metrics']['total_packages']}")
        report.append(f"Total System Complexity: {insights['system_metrics']['total_complexity_score']:.2f}")
        report.append(f"Average Package Complexity: {insights['system_metrics']['average_complexity_per_package']:.2f}")
        report.append("")
        
        # Add reliability assessment
        report.append("RELIABILITY ASSESSMENT:")
        report.append("-" * 20)
        report.append(f"Error Handling Coverage: {insights['reliability_assessment']['error_handling_coverage']:.1f}%")
        report.append(f"Packages with Logging: {insights['reliability_assessment']['packages_with_logging']}")
        report.append("")
        
        # Add complexity assessment
        report.append("COMPLEXITY ASSESSMENT:")
        report.append("-" * 20)
        report.append(f"Average Transformations per Flow: {insights['complexity_assessment']['average_transformations_per_flow']:.2f}")
        report.append(f"High Complexity Flows: {insights['complexity_assessment']['high_complexity_flows']}")
        report.append("")
        
        # Add common patterns
        report.append("COMMON PATTERNS IDENTIFIED:")
        report.append("-" * 25)
        for pattern, count in insights['common_patterns'].items():
            report.append(f"  {pattern}: {count} occurrences")
        report.append("")
        
        # Add recommendations by priority
        report.append("RECOMMENDATIONS BY PRIORITY:")
        report.append("-" * 28)
        for priority, count in insights['recommendations_summary'].items():
            report.append(f"  {priority.upper()}: {count} recommendations")
        report.append("")
        
        # Add detailed recommendations
        if recommendations:
            report.append("DETAILED RECOMMENDATIONS:")
            report.append("-" * 28)
            
            # Group recommendations by type
            by_type = defaultdict(list)
            for rec in recommendations:
                by_type[rec.recommendation_type.value].append(rec)
            
            for rec_type, recs in by_type.items():
                report.append(f"{rec_type.upper()}:")
                for rec in recs:
                    report.append(f"  • {rec.title}")
                    report.append(f"    Priority: {rec.priority.value}")
                    report.append(f"    Confidence: {rec.confidence:.2f}")
                    report.append(f"    Effort: {rec.effort_level}")
                    report.append(f"    Value: {rec.business_value}")
                    report.append("")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Recommendation Engine for Data Architecture Improvements")
    print("=" * 53)
    
    # Initialize the system
    recommendation_system = ArchitectureImprovementRecommendationSystem()
    
    # Example SSIS package XMLs for testing
    sample_package1_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnection">
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{12345678-1234-1234-1234-123456789012}" DTS:ObjectName="Data Flow Task">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{23456789-2345-2345-2345-234567890123}" DTS:ObjectName="Source - CustomerTable">
          </DTS:ComponentMetaData>
          <!-- Multiple transformations to simulate complexity -->
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.DerivedColumn" DTS:ObjectUID="{34567890-3456-3456-3456-345678901234}" DTS:ObjectName="Derived Column - Transform1">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.Lookup" DTS:ObjectUID="{45678901-4567-4567-4567-456789012345}" DTS:ObjectName="Lookup - Transform2">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.Aggregate" DTS:ObjectUID="{56789012-5678-5678-5678-567890123456}" DTS:ObjectName="Aggregate - Transform3">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.DataConversion" DTS:ObjectUID="{67890123-6789-6789-6789-678901234567}" DTS:ObjectName="Data Conversion - Transform4">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.Duplicate" DTS:ObjectUID="{78901234-7890-7890-7890-789012345678}" DTS:ObjectName="Duplicate - Transform5">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="SSIS.Transformation.ScriptComponent" DTS:ObjectUID="{89012345-8901-8901-8901-890123456789}" DTS:ObjectName="Script Component - Transform6">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.DerivedColumn" DTS:ObjectUID="{90123456-9012-9012-9012-901234567890}" DTS:ObjectName="Derived Column - Transform7">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSTransform.Lookup" DTS:ObjectUID="{01234567-0123-0123-0123-012345678901}" DTS:ObjectName="Lookup - Transform8">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.ForEach.ForEachLoop, ForEachLoop, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="ForEach Loop Container" DTS:TaskType="ForeachLoop.ForEachEnumerator">
        </DTS:Task>
      </DTS:Tasks>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    sample_package2_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnection">
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{12345678-1234-1234-1234-123456789012}" DTS:ObjectName="Simple Data Flow">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{23456789-2345-2345-2345-234567890123}" DTS:ObjectName="Source - OrderTable">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{34567890-3456-3456-3456-345678901234}" DTS:ObjectName="Destination - OrderStaging">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    # Create list of package XMLs with names
    packages = [
        (sample_package1_xml, "ComplexCustomerPackage"),
        (sample_package2_xml, "SimpleOrderPackage")
    ]
    
    print(f"Analyzing architecture of {len(packages)} packages...")
    
    # Get system insights
    insights = recommendation_system.get_system_architecture_insights(packages)
    print(f"System metrics: {insights['system_metrics']}")
    print(f"Reliability assessment: {insights['reliability_assessment']['error_handling_coverage']:.1f}% error handling coverage")
    
    # Get recommendations for the system
    system_recommendations = recommendation_system.recommend_system_improvements(packages)
    print(f"\nGenerated {len(system_recommendations)} system-level recommendations:")
    
    for i, rec in enumerate(system_recommendations, 1):
        print(f"  {i}. {rec.title} - {rec.priority.value} priority")
        print(f"     Type: {rec.recommendation_type.value}")
        print(f"     Confidence: {rec.confidence:.2f}")
    
    # Get recommendations for individual packages
    print(f"\nAnalyzing individual packages...")
    for xml, name in packages:
        pkg_recommendations = recommendation_system.recommend_package_improvements(xml, name)
        print(f"  {name}: {len(pkg_recommendations)} recommendations")
    
    # Generate comprehensive report
    print(f"\nGenerating comprehensive recommendation report...")
    report = recommendation_system.generate_recommendation_report(packages)
    print(report)
    
    print(f"\nArchitecture Improvement Recommendation system successfully implemented!")
    print("The system can analyze packages and recommend architectural improvements.")