"""
Cognitive Insights System for SSIS Packages
This module provides automated generation of insights and summaries of data 
integration processes, using pattern recognition and cognitive computing techniques.
"""

import re
import statistics
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
import json


class InsightType(Enum):
    """Types of insights that can be generated"""
    PERFORMANCE = "performance"
    DATA_QUALITY = "data_quality"
    OPERATIONAL = "operational"
    PATTERN_RECOGNITION = "pattern_recognition"
    OPTIMIZATION = "optimization"
    RISK_ASSESSMENT = "risk_assessment"


class InsightSeverity(Enum):
    """Severity levels for insights"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Insight:
    """Represents a cognitive insight"""
    insight_type: InsightType
    severity: InsightSeverity
    title: str
    description: str
    recommendations: List[str]
    confidence: float  # 0.0 to 1.0
    supporting_data: Dict[str, Any]
    timestamp: datetime


class PackageInspector:
    """
    Component to inspect SSIS packages and extract relevant information
    """
    
    def __init__(self):
        self.namespace = {'DTS': 'www.microsoft.com/SqlServer/Dts'}
    
    def analyze_package_structure(self, package_xml: str) -> Dict[str, Any]:
        """
        Analyze the structure of an SSIS package.
        
        Args:
            package_xml: SSIS package XML string
            
        Returns:
            Dictionary with structural information
        """
        try:
            root = ET.fromstring(package_xml)
        except ET.ParseError:
            return {"error": "Could not parse package XML"}
        
        analysis = {
            'tasks': [],
            'data_flows': [],
            'connections': [],
            'variables': [],
            'configurations': [],
            'precedence_constraints': []
        }
        
        # Extract tasks
        for task in root.findall(".//DTS:Task", self.namespace):
            task_info = {
                'name': task.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown'),
                'type': task.get(f'{{{self.namespace["DTS"]}}}TaskType', 'Unknown'),
                'creation_name': task.get(f'{{{self.namespace["DTS"]}}}CreationName', 'Unknown')
            }
            analysis['tasks'].append(task_info)
        
        # Extract data flows
        for data_flow in root.findall(".//DTS:Pipeline", self.namespace):
            df_info = {
                'name': data_flow.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown'),
                'components': []
            }
            
            # Extract components within data flow
            for component in data_flow.findall(".//DTS:ComponentMetaData", self.namespace):
                comp_info = {
                    'name': component.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown'),
                    'class_id': component.get(f'{{{self.namespace["DTS"]}}}ComponentClassID', 'Unknown')
                }
                df_info['components'].append(comp_info)
            
            analysis['data_flows'].append(df_info)
        
        # Extract connection managers
        for conn in root.findall(".//DTS:ConnectionManager", self.namespace):
            conn_info = {
                'name': conn.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown'),
                'type': conn.get(f'{{{self.namespace["DTS"]}}}CreationName', 'Unknown')
            }
            analysis['connections'].append(conn_info)
        
        # Extract variables
        for var in root.findall(".//DTS:Variable", self.namespace):
            var_info = {
                'name': var.get(f'{{{self.namespace["DTS"]}}}ObjectName', 'Unknown'),
                'namespace': var.get(f'{{{self.namespace["DTS"]}}}Namespace', 'Unknown'),
                'data_type': var.get(f'{{{self.namespace["DTS"]}}}DataType', 'Unknown')
            }
            analysis['variables'].append(var_info)
        
        return analysis


class PatternRecognizer:
    """
    Component to identify patterns in packages and execution data
    """
    
    def __init__(self):
        self.known_patterns = {
            'slow_data_flow': {
                'indicators': ['script_component', 'lookup_full_cache', 'foreach_loop'],
                'description': 'Patterns that often cause performance issues'
            },
            'high_risk': {
                'indicators': ['disable_validation', 'always_on_top_in_error', 'fail_package_on_premature_termination'],
                'description': 'Configurations that pose higher risk'
            },
            'optimization_opportunity': {
                'indicators': ['row_by_row_processing', 'single_threaded', 'sequential_execution'],
                'description': 'Areas with optimization potential'
            }
        }
    
    def recognize_patterns(self, package_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Recognize patterns in the package analysis.
        
        Args:
            package_analysis: Analysis of the SSIS package
            
        Returns:
            List of recognized patterns
        """
        patterns_found = []
        
        # Check for slow data flow patterns
        for data_flow in package_analysis.get('data_flows', []):
            for component in data_flow.get('components', []):
                comp_lower = component['class_id'].lower()
                if any(indicator in comp_lower for indicator in self.known_patterns['slow_data_flow']['indicators']):
                    patterns_found.append({
                        'pattern_type': 'slow_data_flow',
                        'component': component['name'],
                        'data_flow': data_flow['name'],
                        'description': self.known_patterns['slow_data_flow']['description']
                    })
        
        # Check for other patterns
        for task in package_analysis.get('tasks', []):
            task_lower = task['creation_name'].lower()
            if any(indicator in task_lower for indicator in self.known_patterns['high_risk']['indicators']):
                patterns_found.append({
                    'pattern_type': 'high_risk',
                    'task': task['name'],
                    'description': self.known_patterns['high_risk']['description']
                })
        
        return patterns_found


class PerformanceAnalyzer:
    """
    Component to analyze performance aspects of packages
    """
    
    def __init__(self):
        self.metrics = {}
    
    def analyze_performance_indicators(self, package_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the package for performance indicators.
        
        Args:
            package_analysis: Analysis of the SSIS package
            
        Returns:
            Dictionary with performance analysis
        """
        performance_indicators = {
            'complexity_score': 0,
            'bottleneck_indicators': [],
            'resource_usage_estimation': {},
            'estimated_execution_time_range': (0, 0)
        }
        
        # Calculate complexity based on number of tasks and data flows
        num_tasks = len(package_analysis.get('tasks', []))
        num_data_flows = len(package_analysis.get('data_flows', []))
        num_connections = len(package_analysis.get('connections', []))
        
        # Complexity score: weighted combination of components
        complexity_score = (num_tasks * 1.0) + (num_data_flows * 2.0) + (num_connections * 0.5)
        performance_indicators['complexity_score'] = complexity_score
        
        # Identify potential bottlenecks
        for data_flow in package_analysis.get('data_flows', []):
            for component in data_flow.get('components', []):
                comp_class = component['class_id'].lower()
                
                # Identify components that might cause bottlenecks
                if 'script' in comp_class or 'scriptcomponent' in comp_class:
                    performance_indicators['bottleneck_indicators'].append({
                        'type': 'script_component',
                        'component': component['name'],
                        'data_flow': data_flow['name'],
                        'severity': 'high'
                    })
                elif 'lookup' in comp_class and 'cache' in comp_class:
                    performance_indicators['bottleneck_indicators'].append({
                        'type': 'lookup_cache',
                        'component': component['name'],
                        'data_flow': data_flow['name'],
                        'severity': 'medium'
                    })
        
        # Estimate execution time based on complexity (simplified)
        min_time = complexity_score * 0.5  # seconds
        max_time = complexity_score * 2.0  # seconds
        performance_indicators['estimated_execution_time_range'] = (min_time, max_time)
        
        return performance_indicators


class CognitiveInsightsEngine:
    """
    Main engine for generating cognitive insights
    """
    
    def __init__(self):
        self.package_inspector = PackageInspector()
        self.pattern_recognizer = PatternRecognizer()
        self.performance_analyzer = PerformanceAnalyzer()
        
        # Historical data for learning and pattern recognition
        self.execution_history = defaultdict(list)
        self.insight_history = []
    
    def generate_insights(self, package_xml: str, package_name: str = "Unknown Package",
                         execution_data: Optional[List[Dict[str, Any]]] = None) -> List[Insight]:
        """
        Generate cognitive insights for an SSIS package.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            execution_data: Optional execution history data
            
        Returns:
            List of generated insights
        """
        insights = []
        
        # Analyze the package structure
        package_analysis = self.package_inspector.analyze_package_structure(package_xml)
        if 'error' in package_analysis:
            return insights
        
        # Recognize patterns in the package
        patterns_found = self.pattern_recognizer.recognize_patterns(package_analysis)
        
        # Analyze performance indicators
        performance_analysis = self.performance_analyzer.analyze_performance_indicators(package_analysis)
        
        # Generate insights based on analysis
        insights.extend(self._generate_performance_insights(performance_analysis, package_name))
        insights.extend(self._generate_pattern_insights(patterns_found, package_name))
        insights.extend(self._generate_data_quality_insights(package_analysis, package_name))
        
        # If execution history is provided, add insights based on that
        if execution_data:
            insights.extend(self._generate_operational_insights(execution_data, package_name))
        
        return insights
    
    def _generate_performance_insights(self, perf_analysis: Dict[str, Any], package_name: str) -> List[Insight]:
        """Generate performance-related insights."""
        insights = []
        
        complexity_score = perf_analysis.get('complexity_score', 0)
        
        if complexity_score > 10:  # Adjust threshold as needed
            severity = InsightSeverity.HIGH if complexity_score > 20 else InsightSeverity.MEDIUM
            insights.append(Insight(
                insight_type=InsightType.PERFORMANCE,
                severity=severity,
                title=f"High Complexity Detected in {package_name}",
                description=f"The package has a complexity score of {complexity_score:.2f}, which may impact performance.",
                recommendations=[
                    "Consider breaking the package into smaller, more manageable components",
                    "Review and optimize data flow transformations",
                    "Implement parallel processing where possible"
                ],
                confidence=0.8,
                supporting_data=perf_analysis,
                timestamp=datetime.now()
            ))
        
        # Add insights based on bottleneck indicators
        bottleneck_indicators = perf_analysis.get('bottleneck_indicators', [])
        for indicator in bottleneck_indicators:
            severity = InsightSeverity(indicator['severity'])
            insights.append(Insight(
                insight_type=InsightType.PERFORMANCE,
                severity=severity,
                title=f"Potential Bottleneck: {indicator['type']} in {package_name}",
                description=f"A potential performance bottleneck was detected: {indicator['type']} in {indicator.get('component', 'Unknown')}",
                recommendations=[
                    "Optimize the indicated component",
                    "Consider alternative implementations",
                    "Monitor performance of this component specifically"
                ],
                confidence=0.7,
                supporting_data=indicator,
                timestamp=datetime.now()
            ))
        
        return insights
    
    def _generate_pattern_insights(self, patterns_found: List[Dict[str, Any]], package_name: str) -> List[Insight]:
        """Generate insights based on recognized patterns."""
        insights = []
        
        for pattern in patterns_found:
            if pattern['pattern_type'] == 'slow_data_flow':
                insights.append(Insight(
                    insight_type=InsightType.OPTIMIZATION,
                    severity=InsightSeverity.MEDIUM,
                    title=f"Performance Pattern Identified in {package_name}",
                    description=f"A pattern known to cause performance issues was found: {pattern['component']} in {pattern.get('data_flow', 'Unknown')}",
                    recommendations=[
                        "Consider using alternative components",
                        "Optimize data flow buffering",
                        "Review transformation logic"
                    ],
                    confidence=0.75,
                    supporting_data=pattern,
                    timestamp=datetime.now()
                ))
            elif pattern['pattern_type'] == 'high_risk':
                insights.append(Insight(
                    insight_type=InsightType.RISK_ASSESSMENT,
                    severity=InsightSeverity.HIGH,
                    title=f"High Risk Configuration in {package_name}",
                    description=f"A configuration known to pose higher risk was found: {pattern['task']}",
                    recommendations=[
                        "Review the configuration for necessity",
                        "Implement additional error handling",
                        "Consider safer alternatives"
                    ],
                    confidence=0.8,
                    supporting_data=pattern,
                    timestamp=datetime.now()
                ))
        
        return insights
    
    def _generate_data_quality_insights(self, package_analysis: Dict[str, Any], package_name: str) -> List[Insight]:
        """Generate data quality-related insights."""
        insights = []
        
        # Check for data validation components (or lack thereof)
        has_validation = False
        for data_flow in package_analysis.get('data_flows', []):
            for component in data_flow.get('components', []):
                if 'validation' in component['class_id'].lower() or 'check' in component['class_id'].lower():
                    has_validation = True
                    break
        
        if not has_validation:
            insights.append(Insight(
                insight_type=InsightType.DATA_QUALITY,
                severity=InsightSeverity.MEDIUM,
                title=f"Potential Data Quality Issue in {package_name}",
                description="The package does not appear to have explicit data validation components.",
                recommendations=[
                    "Consider adding data validation transformations",
                    "Implement row count verification",
                    "Add data type and range checks"
                ],
                confidence=0.6,
                supporting_data={'validation_components_found': False},
                timestamp=datetime.now()
            ))
        
        # Check for error handling
        has_error_handling = any(
            'eventhandler' in str(task).lower() or 'error' in str(task).lower()
            for task in package_analysis.get('tasks', [])
        )
        
        if not has_error_handling:
            insights.append(Insight(
                insight_type=InsightType.DATA_QUALITY,
                severity=InsightSeverity.MEDIUM,
                title=f"Limited Error Handling in {package_name}",
                description="The package may not have comprehensive error handling.",
                recommendations=[
                    "Add event handlers for error management",
                    "Implement error logging",
                    "Plan for error recovery"
                ],
                confidence=0.65,
                supporting_data={'error_handling_found': False},
                timestamp=datetime.now()
            ))
        
        return insights
    
    def _generate_operational_insights(self, execution_data: List[Dict[str, Any]], package_name: str) -> List[Insight]:
        """Generate operational insights based on execution history."""
        insights = []
        
        if not execution_data:
            return insights
        
        # Calculate statistics from execution data
        durations = [run.get('duration', 0) for run in execution_data if 'duration' in run]
        if durations:
            avg_duration = statistics.mean(durations)
            duration_stddev = statistics.stdev(durations) if len(durations) > 1 else 0
            max_duration = max(durations)
            
            # Check for increasing trend in duration
            recent_runs = execution_data[-5:]  # Last 5 runs
            if len(recent_runs) >= 3:
                recent_durations = [run.get('duration', 0) for run in recent_runs]
                if len(set(recent_durations)) > 1:  # Only check if there's variation
                    if recent_durations[-1] > avg_duration * 1.5:  # Latest duration is 50% higher than average
                        insights.append(Insight(
                            insight_type=InsightType.PERFORMANCE,
                            severity=InsightSeverity.MEDIUM,
                            title=f"Increasing Execution Time for {package_name}",
                            description=f"The last execution took {recent_durations[-1]:.2f}s, which is significantly higher than the average of {avg_duration:.2f}s.",
                            recommendations=[
                                "Investigate recent changes that might affect performance",
                                "Check data volume changes",
                                "Monitor system resources during execution"
                            ],
                            confidence=0.75,
                            supporting_data={
                                'average_duration': avg_duration,
                                'most_recent_duration': recent_durations[-1],
                                'trend': 'increasing'
                            },
                            timestamp=datetime.now()
                        ))
        
        # Check for failure patterns
        failures = [run for run in execution_data if run.get('status') == 'failure']
        if len(failures) / len(execution_data) > 0.2:  # More than 20% failure rate
            insights.append(Insight(
                insight_type=InsightType.OPERATIONAL,
                severity=InsightSeverity.HIGH,
                title=f"High Failure Rate for {package_name}",
                description=f"The package has a {(len(failures)/len(execution_data)*100):.1f}% failure rate based on recent executions.",
                recommendations=[
                    "Investigate root causes of failures",
                    "Implement additional error handling",
                    "Consider more robust retry logic"
                ],
                confidence=0.85,
                supporting_data={
                    'total_executions': len(execution_data),
                    'failures': len(failures),
                    'failure_rate': len(failures) / len(execution_data)
                },
                timestamp=datetime.now()
            ))
        
        return insights
    
    def generate_executive_summary(self, insights: List[Insight], package_name: str) -> str:
        """
        Generate an executive summary of the insights.
        
        Args:
            insights: List of insights to summarize
            package_name: Name of the package
            
        Returns:
            Executive summary as string
        """
        if not insights:
            return f"No significant insights identified for {package_name}."
        
        # Group insights by type and severity
        by_type = defaultdict(list)
        by_severity = defaultdict(list)
        
        for insight in insights:
            by_type[insight.insight_type.value].append(insight)
            by_severity[insight.severity.value].append(insight)
        
        summary = []
        summary.append(f"Cognitive Insights Summary for: {package_name}")
        summary.append("=" * 45)
        summary.append(f"Total Insights Identified: {len(insights)}")
        summary.append("")
        
        # Critical and High severity insights first
        if by_severity['critical'] or by_severity['high']:
            summary.append("CRITICAL AND HIGH SEVERITY INSIGHTS:")
            summary.append("-" * 30)
            for insight in by_severity['critical'] + by_severity['high']:
                summary.append(f"• {insight.title}")
                summary.append(f"  {insight.description[:100]}...")
                if insight.recommendations:
                    summary.append(f"  Recommendation: {insight.recommendations[0]}")
                summary.append("")
        
        # Summary by type
        summary.append("SUMMARY BY TYPE:")
        summary.append("-" * 15)
        for insight_type, type_insights in by_type.items():
            summary.append(f"{insight_type.upper()}: {len(type_insights)} insight(s)")
        
        summary.append("")
        
        # Confidence levels
        avg_confidence = statistics.mean([insight.confidence for insight in insights]) if insights else 0
        summary.append(f"Average Confidence in Insights: {avg_confidence:.2f}")
        
        # Top recommendations
        all_recommendations = []
        for insight in insights:
            all_recommendations.extend(insight.recommendations)
        
        top_recommendations = Counter(all_recommendations).most_common(3)
        if top_recommendations:
            summary.append("\nTOP RECOMMENDATIONS:")
            summary.append("-" * 20)
            for rec, count in top_recommendations:
                summary.append(f"• {rec} (mentioned in {count} insights)")
        
        return "\n".join(summary)


class CognitiveInsightsSystem:
    """
    Main system for cognitive insights generation
    """
    
    def __init__(self):
        self.engine = CognitiveInsightsEngine()
    
    def analyze_package(self, package_xml: str, package_name: str = "Unknown Package",
                       execution_data: Optional[List[Dict[str, Any]]] = None) -> List[Insight]:
        """
        Analyze an SSIS package and generate cognitive insights.
        
        Args:
            package_xml: SSIS package XML string
            package_name: Name of the package
            execution_data: Optional execution history data
            
        Returns:
            List of cognitive insights
        """
        return self.engine.generate_insights(package_xml, package_name, execution_data)
    
    def generate_summary(self, insights: List[Insight], package_name: str) -> str:
        """
        Generate an executive summary of insights.
        
        Args:
            insights: List of insights to summarize
            package_name: Name of the package
            
        Returns:
            Executive summary as string
        """
        return self.engine.generate_executive_summary(insights, package_name)
    
    def get_insight_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about generated insights.
        
        Returns:
            Dictionary with insight statistics
        """
        # This would return statistics about the insights generated across all packages
        # For this implementation, we'll return placeholder data
        return {
            "total_insights_generated": len(self.engine.insight_history),
            "most_common_types": ["performance", "optimization"],
            "average_confidence": 0.72
        }


# Example usage and testing
if __name__ == "__main__":
    print("Cognitive Insights System for SSIS Packages")
    print("=" * 42)
    
    # Initialize the system
    insights_system = CognitiveInsightsSystem()
    
    # Example SSIS package XML for testing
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
          <DTS:ComponentMetaData DTS:ComponentClassID="SSIS.Transformation.ScriptComponent" DTS:ObjectUID="{45678901-4567-4567-4567-456789012345}" DTS:ObjectName="Script Component - Data Validation">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.SqlServer.DtsSqlTask, DTS.SqlTask, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="SQL - PreProcessing" DTS:TaskType="PackageTask.DtsSqlTask">
        </DTS:Task>
      </DTS:Tasks>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    # Sample execution history data
    execution_data = [
        {"start_time": "2023-10-01T10:00:00", "duration": 125.5, "status": "success", "rows_processed": 10000},
        {"start_time": "2023-10-01T10:05:00", "duration": 132.1, "status": "success", "rows_processed": 10200},
        {"start_time": "2023-10-01T10:10:00", "duration": 140.3, "status": "success", "rows_processed": 10500},
        {"start_time": "2023-10-01T10:15:00", "duration": 156.7, "status": "success", "rows_processed": 10800},
        {"start_time": "2023-10-01T10:20:00", "duration": 210.2, "status": "success", "rows_processed": 11000},
    ]
    
    print(f"Analyzing sample package...")
    insights = insights_system.analyze_package(sample_package_xml, "CustomerLoad", execution_data)
    print(f"Generated {len(insights)} cognitive insights:")
    
    for i, insight in enumerate(insights, 1):
        print(f"\n{i}. {insight.title}")
        print(f"   Type: {insight.insight_type.value}")
        print(f"   Severity: {insight.severity.value}")
        print(f"   Confidence: {insight.confidence:.2f}")
        print(f"   Description: {insight.description}")
        if insight.recommendations:
            print(f"   Recommendation: {insight.recommendations[0]}")
    
    print(f"\nGenerating executive summary...")
    summary = insights_system.generate_summary(insights, "CustomerLoad")
    print(summary)
    
    print(f"\nGetting insight statistics...")
    stats = insights_system.get_insight_statistics()
    print(f"Statistics: {stats}")
    
    print(f"\nCognitive Insights system successfully implemented!")
    print("The system can analyze SSIS packages and generate actionable insights.")