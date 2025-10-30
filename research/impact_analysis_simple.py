"""
Impact Analysis and Risk Assessment for SSIS Package Generation
This module analyzes SSIS requirements and generated packages to identify 
potential impacts, risks, and performance considerations.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import xml.etree.ElementTree as ET
import math


class RiskLevel(Enum):
    """Risk level classification"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ImpactType(Enum):
    """Types of impacts"""
    PERFORMANCE = "performance"
    DATA_QUALITY = "data_quality"
    SECURITY = "security"
    OPERATIONAL = "operational"
    COMPLIANCE = "compliance"


@dataclass
class RiskAssessment:
    """Represents a single risk assessment"""
    risk_id: str
    title: str
    description: str
    risk_level: RiskLevel
    impact_type: ImpactType
    probability: float  # 0.0 to 1.0
    mitigation_strategies: List[str]
    affected_components: List[str]


@dataclass
class ImpactAnalysis:
    """Represents impact analysis results"""
    potential_impacts: List[str]
    performance_considerations: List[str]
    data_volume_estimates: Dict[str, str]  # source -> estimated volume
    resource_requirements: List[str]
    timeline_implications: List[str]


class RiskAssessmentEngine:
    """
    Engine for analyzing risks in SSIS requirements and packages
    """
    
    def __init__(self):
        # Define risk patterns and rules
        self.risk_patterns = [
            # Performance risks
            {
                'pattern': r'large|big|huge|millions?|thousands?|substantial|significant|massive|extensive',
                'risk_level': RiskLevel.HIGH,
                'impact_type': ImpactType.PERFORMANCE,
                'title': 'High Data Volume Performance Risk',
                'description': 'Processing large volumes of data may cause performance issues',
                'probability': 0.8,
                'mitigation': [
                    'Implement incremental loading',
                    'Use staging tables with bulk operations',
                    'Optimize database queries',
                    'Consider parallel processing',
                    'Schedule during off-peak hours'
                ]
            },
            {
                'pattern': r'production|live|productiondb|critical|mission-critical',
                'risk_level': RiskLevel.CRITICAL,
                'impact_type': ImpactType.OPERATIONAL,
                'title': 'Production Environment Risk',
                'description': 'Changes to production environment carry high operational risk',
                'probability': 0.6,
                'mitigation': [
                    'Thorough testing in staging environment',
                    'Implement proper error handling',
                    'Create rollback procedures',
                    'Schedule during maintenance windows',
                    'Monitor performance closely'
                ]
            },
            {
                'pattern': r'foreach loop|foreach item|loop through|iterate through',
                'risk_level': RiskLevel.MEDIUM,
                'impact_type': ImpactType.PERFORMANCE,
                'title': 'Loop Processing Performance Risk',
                'description': 'Loop containers can significantly impact performance',
                'probability': 0.7,
                'mitigation': [
                    'Consider set-based operations instead of loops',
                    'Optimize the operation inside the loop',
                    'Process in batches if needed',
                    'Evaluate if parallel processing is possible'
                ]
            },
            {
                'pattern': r'sensitive|confidential|personal|private|pii|pci|hipaa|password|ssn|credit card',
                'risk_level': RiskLevel.CRITICAL,
                'impact_type': ImpactType.SECURITY,
                'title': 'Data Security and Compliance Risk',
                'description': 'Processing sensitive data requires security and compliance measures',
                'probability': 0.9,
                'mitigation': [
                    'Implement data masking for non-production environments',
                    'Use encrypted connections',
                    'Apply proper access controls',
                    'Log sensitive data access',
                    'Ensure compliance with regulations'
                ]
            },
            {
                'pattern': r'real-time|realtime|immediate|instant|urgent',
                'risk_level': RiskLevel.HIGH,
                'impact_type': ImpactType.OPERATIONAL,
                'title': 'Real-Time Processing Risk',
                'description': 'Real-time processing requirements add complexity and operational risk',
                'probability': 0.7,
                'mitigation': [
                    'Implement robust error handling',
                    'Design for high availability',
                    'Monitor for failures immediately',
                    'Have automated alerts for processing delays',
                    'Plan for failover mechanisms'
                ]
            }
        ]
        
        # Performance risk assessment patterns
        self.performance_patterns = {
            'data_volume': [
                (r'million', 1000000),
                (r'thousand', 1000),
                (r'large', 50000),
                (r'substantial', 25000),
                (r'extensive', 10000)
            ],
            'complexity_factors': [
                (r'join|multiple join|complex join', 0.3),  # 30% complexity increase
                (r'aggregate|sum|count|avg', 0.2),          # 20% complexity increase
                (r'transform|calculate|compute', 0.15),     # 15% complexity increase
                (r'lookup|reference table', 0.1),          # 10% complexity increase
            ]
        }
    
    def assess_risks(self, requirement_text: str) -> List[RiskAssessment]:
        """
        Assess risks based on the requirement text.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            List of identified risks
        """
        risks = []
        text_lower = requirement_text.lower()
        
        # Apply risk patterns
        for pattern_info in self.risk_patterns:
            if re.search(pattern_info['pattern'], text_lower, re.IGNORECASE):
                risk = RiskAssessment(
                    risk_id=f"RISK_{len(risks)+1:03d}",
                    title=pattern_info['title'],
                    description=pattern_info['description'],
                    risk_level=pattern_info['risk_level'],
                    impact_type=pattern_info['impact_type'],
                    probability=pattern_info['probability'],
                    mitigation_strategies=pattern_info['mitigation'],
                    affected_components=['package']  # Default to the entire package
                )
                risks.append(risk)
        
        # Remove duplicates based on title
        unique_risks = []
        seen_titles = set()
        for risk in risks:
            if risk.title not in seen_titles:
                seen_titles.add(risk.title)
                unique_risks.append(risk)
        
        return unique_risks
    
    def analyze_performance_impact(self, requirement_text: str) -> ImpactAnalysis:
        """
        Analyze potential performance impact of the requirement.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            ImpactAnalysis with performance considerations
        """
        text_lower = requirement_text.lower()
        
        # Estimate data volume
        volume_estimate = 0
        volume_estimates = {}
        
        for pattern, multiplier in self.performance_patterns['data_volume']:
            if re.search(pattern, text_lower):
                volume_estimate += multiplier
                volume_estimates[pattern] = str(multiplier)
        
        # Determine complexity
        complexity_factor = 1.0
        performance_considerations = []
        
        for pattern, factor in self.performance_patterns['complexity_factors']:
            if re.search(pattern, text_lower):
                complexity_factor += factor
                performance_considerations.append(f"Complexity factor: {pattern}")
        
        # Calculate estimated processing time (simplified model)
        estimated_time = volume_estimate * complexity_factor / 1000  # Simplified calculation
        
        # Determine performance considerations
        if volume_estimate > 10000:
            performance_considerations.append("High data volume - consider staging tables")
        if complexity_factor > 1.5:
            performance_considerations.append("Complex transformations - optimize queries")
        if 'daily' in text_lower or 'hourly' in text_lower:
            performance_considerations.append("Frequent execution - optimize for speed")
        
        # Resource requirements
        resource_requirements = []
        if volume_estimate > 100000:
            resource_requirements.append("High memory requirements")
        if complexity_factor > 2.0:
            resource_requirements.append("High CPU requirements")
        if 'real-time' in text_lower:
            resource_requirements.append("Low latency requirements")
        
        # Timeline implications
        timeline_implications = []
        if estimated_time > 3600:  # More than 1 hour
            timeline_implications.append(f"Expected execution time: {estimated_time/3600:.2f} hours")
        elif estimated_time > 60:  # More than 1 minute
            timeline_implications.append(f"Expected execution time: {estimated_time/60:.2f} minutes")
        else:
            timeline_implications.append(f"Expected execution time: {estimated_time:.2f} seconds")
        
        if 'production' in text_lower:
            timeline_implications.append("May require maintenance window")
        
        return ImpactAnalysis(
            potential_impacts=[f"Processing volume estimated at {volume_estimate} records"],
            performance_considerations=performance_considerations,
            data_volume_estimates=volume_estimates,
            resource_requirements=resource_requirements,
            timeline_implications=timeline_implications
        )
    
    def analyze_package_risks(self, package_xml: str) -> List[RiskAssessment]:
        """
        Analyze risks in an existing SSIS package XML using simple string matching.
        
        Args:
            package_xml: SSIS package XML string
            
        Returns:
            List of risks identified in the package
        """
        try:
            # Use simple string matching instead of complex XPath
            risks = []
            risk_id = len(risks) + 1
            
            # Check for ForEach loop containers (performance risk)
            if 'foreachloop' in package_xml.lower() or 'for each' in package_xml.lower():
                risks.append(RiskAssessment(
                    risk_id=f"PKG_RISK_{risk_id:03d}",
                    title="Foreach Loop Container Identified",
                    description="Package contains ForEach loop container which may impact performance",
                    risk_level=RiskLevel.MEDIUM,
                    impact_type=ImpactType.PERFORMANCE,
                    probability=0.8,
                    mitigation_strategies=[
                        "Consider if set-based operations could replace the loop",
                        "Optimize operations inside the loop",
                        "Process in batches if possible"
                    ],
                    affected_components=["Foreach Loop Container"]
                ))
                risk_id += 1
            
            # Check for Script Tasks (potential performance risk)
            if 'scripttask' in package_xml.lower() or 'script component' in package_xml.lower():
                risks.append(RiskAssessment(
                    risk_id=f"PKG_RISK_{risk_id:03d}",
                    title="Script Task Identified",
                    description="Package contains Script Task which may impact performance",
                    risk_level=RiskLevel.LOW,
                    impact_type=ImpactType.PERFORMANCE,
                    probability=0.5,
                    mitigation_strategies=[
                        "Review if built-in transformations could replace custom code",
                        "Optimize script code for performance",
                        "Consider parallel execution if possible"
                    ],
                    affected_components=["Script Task"]
                ))
                risk_id += 1
            
            # Check for lack of error handling (operational risk)
            if 'eventhandler' not in package_xml.lower() and 'onerror' not in package_xml.lower():
                risks.append(RiskAssessment(
                    risk_id=f"PKG_RISK_{risk_id:03d}",
                    title="No Event Handler Found",
                    description="Package does not contain event handlers for error handling",
                    risk_level=RiskLevel.MEDIUM,
                    impact_type=ImpactType.OPERATIONAL,
                    probability=0.7,
                    mitigation_strategies=[
                        "AddOnError event handler for error logging",
                        "AddOnWarning event handler for notification",
                        "Add event handlers for operational monitoring"
                    ],
                    affected_components=["entire package"]
                ))
                risk_id += 1
            
            # Check for hard-coded connections (security risk)
            if 'password=' in package_xml.lower() or 'user id=' in package_xml.lower():
                risks.append(RiskAssessment(
                    risk_id=f"PKG_RISK_{risk_id:03d}",
                    title="Hard-coded Credentials Detected",
                    description="Package contains hard-coded credentials which is a security risk",
                    risk_level=RiskLevel.CRITICAL,
                    impact_type=ImpactType.SECURITY,
                    probability=0.9,
                    mitigation_strategies=[
                        "Use package configurations for connection strings",
                        "Implement Windows authentication where possible",
                        "Use SQL Server's built-in protection mechanisms",
                        "Implement proper access controls"
                    ],
                    affected_components=["Connection Managers"]
                ))
                risk_id += 1
            
            return risks
            
        except Exception as e:
            print(f"Error analyzing package risks: {str(e)}")
            return []


class ImpactAnalysisSystem:
    """
    Main system for impact analysis and risk assessment
    """
    
    def __init__(self):
        self.risk_engine = RiskAssessmentEngine()
    
    def analyze_requirement(self, requirement_text: str) -> Tuple[List[RiskAssessment], ImpactAnalysis]:
        """
        Analyze risks and impact for a requirement.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            Tuple of (list of risks, impact analysis)
        """
        risks = self.risk_engine.assess_risks(requirement_text)
        impact = self.risk_engine.analyze_performance_impact(requirement_text)
        
        return risks, impact
    
    def analyze_package(self, package_xml: str) -> List[RiskAssessment]:
        """
        Analyze risks in an existing package.
        
        Args:
            package_xml: SSIS package XML string
            
        Returns:
            List of package-specific risks
        """
        return self.risk_engine.analyze_package_risks(package_xml)
    
    def generate_risk_report(self, requirement_text: str, package_xml: str = None) -> str:
        """
        Generate a comprehensive risk and impact report.
        
        Args:
            requirement_text: Natural language requirement
            package_xml: Optional package XML to analyze
            
        Returns:
            Formatted risk report
        """
        # Analyze requirement
        req_risks, impact = self.analyze_requirement(requirement_text)
        
        # Analyze package if provided
        package_risks = []
        if package_xml:
            package_risks = self.analyze_package(package_xml)
        
        # Generate report
        report = []
        report.append("SSIS Package Risk Assessment and Impact Analysis")
        report.append("=" * 50)
        report.append("")
        report.append(f"Requirement: {requirement_text}")
        report.append("")
        
        # Requirement-based risks
        if req_risks:
            report.append("REQUIREMENT-BASED RISKS:")
            report.append("-" * 25)
            for risk in req_risks:
                report.append(f"ID: {risk.risk_id}")
                report.append(f"Title: {risk.title}")
                report.append(f"Level: {risk.risk_level.value.upper()}")
                report.append(f"Type: {risk.impact_type.value}")
                report.append(f"Probability: {risk.probability:.2f}")
                report.append(f"Description: {risk.description}")
                report.append("Mitigation Strategies:")
                for strategy in risk.mitigation_strategies:
                    report.append(f"  - {strategy}")
                report.append("")
        else:
            report.append("No specific risks identified in the requirement.")
            report.append("")
        
        # Impact analysis
        report.append("IMPACT ANALYSIS:")
        report.append("-" * 15)
        report.append(f"Potential Impacts: {', '.join(impact.potential_impacts)}")
        report.append(f"Performance Considerations:")
        for perf_consideration in impact.performance_considerations:
            report.append(f"  - {perf_consideration}")
        report.append(f"Data Volume Estimates: {dict(impact.data_volume_estimates)}")
        report.append(f"Resource Requirements: {', '.join(impact.resource_requirements) if impact.resource_requirements else 'Standard'}")
        report.append(f"Timeline Implications: {', '.join(impact.timeline_implications)}")
        report.append("")
        
        # Package-specific risks
        if package_risks:
            report.append("PACKAGE-SPECIFIC RISKS:")
            report.append("-" * 23)
            for risk in package_risks:
                report.append(f"ID: {risk.risk_id}")
                report.append(f"Title: {risk.title}")
                report.append(f"Level: {risk.risk_level.value.upper()}")
                report.append(f"Type: {risk.impact_type.value}")
                report.append(f"Description: {risk.description}")
                report.append(f"Affected Components: {', '.join(risk.affected_components)}")
                report.append("Mitigation Strategies:")
                for strategy in risk.mitigation_strategies:
                    report.append(f"  - {strategy}")
                report.append("")
        else:
            if package_xml:
                report.append("No specific package-based risks identified.")
            else:
                report.append("No package provided for analysis.")
            report.append("")
        
        # Risk Summary
        all_risks = req_risks + package_risks
        high_risk = sum(1 for r in all_risks if r.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL])
        med_risk = sum(1 for r in all_risks if r.risk_level == RiskLevel.MEDIUM)
        low_risk = sum(1 for r in all_risks if r.risk_level == RiskLevel.LOW)
        
        report.append("RISK SUMMARY:")
        report.append("-" * 12)
        report.append(f"Critical/High Risks: {high_risk}")
        report.append(f"Medium Risks: {med_risk}")
        report.append(f"Low Risks: {low_risk}")
        report.append(f"Total Risks: {len(all_risks)}")
        report.append("")
        
        if high_risk > 0:
            report.append("⚠️ HIGH RISK WARNING: This package requires extra review and testing!")
        elif med_risk > 0:
            report.append("⚠️ MEDIUM RISK: This package should be reviewed carefully.")
        else:
            report.append("👍 LOW RISK: Standard review procedures should suffice.")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Impact Analysis and Risk Assessment System for SSIS Packages")
    print("=" * 62)
    
    # Initialize the impact analysis system
    impact_system = ImpactAnalysisSystem()
    
    # Test requirements with various risk factors
    test_requirements = [
        "Process millions of customer records in the production database, joining with multiple reference tables and performing complex aggregations",
        "Load sensitive customer PII data from source to reporting database with real-time processing requirements",
        "Perform daily ETL from multiple sources using ForEach Loop containers to process individual files",
        "Extract sales data from staging to data warehouse with standard transformations and validations"
    ]
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} Risk Analysis ---")
        print(f"Requirement: {req}")
        
        # Perform risk analysis
        risks, impact = impact_system.analyze_requirement(req)
        
        print(f"Identified {len(risks)} risks and {len(impact.performance_considerations)} performance considerations")
        
        # Show top risks
        for j, risk in enumerate(risks[:2]):  # Show top 2 risks
            print(f"\nRisk {j+1}: {risk.title}")
            print(f"  Level: {risk.risk_level.value}")
            print(f"  Type: {risk.impact_type.value}")
            print(f"  Probability: {risk.probability:.2f}")
            print(f"  Mitigation: {', '.join(risk.mitigation_strategies[:2])}...")  # Show first 2 strategies
        
        # Show performance considerations
        print(f"\nPerformance considerations:")
        for perf in impact.performance_considerations[:3]:  # Show first 3
            print(f"  - {perf}")
        
        print(f"  Estimated volume: {dict(impact.data_volume_estimates) if impact.data_volume_estimates else 'Not identified'}")
        print(f"  Timeline: {', '.join(impact.timeline_implications[:2]) if impact.timeline_implications else 'Not calculated'}")
    
    # Generate a comprehensive report for one of the requirements
    print(f"\n{'='*65}")
    print("COMPREHENSIVE RISK ASSESSMENT REPORT EXAMPLE")
    print("="*65)
    
    sample_requirement = "Process millions of customer records in the production database, joining with multiple reference tables and performing complex aggregations"
    sample_package_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="ProductionConnection">
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:Tasks>
        <DTS:Task DTS:CreationName="Microsoft.SqlServer.Dts.ForEach.ForEachLoop, ForEachLoop, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91" DTS:ObjectName="ForEach Loop" DTS:TaskType="ForeachLoop.ForEachEnumerator">
        </DTS:Task>
      </DTS:Tasks>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    comprehensive_report = impact_system.generate_risk_report(sample_requirement, sample_package_xml)
    print(comprehensive_report)
    
    print(f"\nImpact Analysis and Risk Assessment system successfully implemented!")
    print("The system identifies potential risks and performance impacts in SSIS packages.")