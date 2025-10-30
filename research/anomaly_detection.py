"""
Anomaly Detection for Contradictory Requirements
This module identifies inconsistencies, contradictions, and logical issues 
in SSIS package requirements.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict


class AnomalyType(Enum):
    """Types of anomalies that can be detected in requirements"""
    CONTRADICTION = "contradiction"
    INCONSISTENCY = "inconsistency"
    LOGICAL_ERROR = "logical_error"
    TECHNICAL_IMPOSSIBILITY = "technical_impossibility"
    DATA_QUALITY_ISSUE = "data_quality_issue"
    RESOURCE_MISMATCH = "resource_mismatch"


@dataclass
class Anomaly:
    """Represents a detected anomaly in requirements"""
    anomaly_type: AnomalyType
    issue: str
    severity: str  # "high", "medium", "low"
    confidence: float  # 0.0 to 1.0
    suggested_resolution: str
    affected_components: List[str]


@dataclass
class AnomalyDetectionResult:
    """Result of anomaly detection process"""
    has_anomalies: bool
    anomalies: List[Anomaly]
    confidence: float
    summary: str


class AnomalyDetector:
    """
    Detector that identifies anomalies in SSIS requirements
    """
    
    def __init__(self):
        # Define patterns that indicate contradictions or anomalies
        self.contradiction_patterns = [
            # Contradictory frequency vs performance requirements
            {
                'pattern': r'(real-?time|immediate|instant|urgent).*vs.*(batch|daily|weekly|monthly)',
                'type': AnomalyType.CONTRADICTION,
                'severity': 'high',
                'confidence': 0.9,
                'issue': 'Real-time processing conflicts with batch processing',
                'resolution': 'Choose either real-time or batch processing approach'
            },
            # Contradictory volume vs performance requirements
            {
                'pattern': r'(millions?|billions?|thousands?).*vs.*(fast|quick|immediate|rapid)',
                'type': AnomalyType.CONTRADICTION,
                'severity': 'medium',
                'confidence': 0.8,
                'issue': 'Large data volume conflicts with fast processing requirement',
                'resolution': 'Consider batch processing or optimized approach for large volumes'
            },
            # Contradictory transformation approach
            {
                'pattern': r'(change|modify|transform|convert).*vs.*(without modification|unchanged|as is)',
                'type': AnomalyType.CONTRADICTION,
                'severity': 'high',
                'confidence': 0.85,
                'issue': 'Requirement to transform data conflicts with leaving data unchanged',
                'resolution': 'Clarify whether transformations are needed or if data should remain unchanged'
            },
            # Conflicting security requirements
            {
                'pattern': r'(sensitive|confidential|protected).*vs.*(public|unsecured|open)',
                'type': AnomalyType.CONTRADICTION,
                'severity': 'high',
                'confidence': 0.95,
                'issue': 'Sensitive data requirement conflicts with public access requirement',
                'resolution': 'Sensitive data should not be exposed publicly, review access requirements'
            },
            # Logical impossibility
            {
                'pattern': r'(aggregate|sum|calculate|compute).*vs.*(individual|separate|unaggregated)',
                'type': AnomalyType.LOGICAL_ERROR,
                'severity': 'medium',
                'confidence': 0.7,
                'issue': 'Requesting aggregation conflicts with keeping data individual',
                'resolution': 'Clarify whether you want aggregated or individual records'
            },
            # Resource contradiction
            {
                'pattern': r'(production|critical|live).*vs.*(limited|constrained|test)',
                'type': AnomalyType.RESOURCE_MISMATCH,
                'severity': 'high',
                'confidence': 0.9,
                'issue': 'Production environment requirements conflict with limited resource constraints',
                'resolution': 'Production environments need adequate resources, consider upgrading infrastructure'
            }
        ]
        
        # Define inconsistency patterns
        self.inconsistency_patterns = [
            # Inconsistent naming
            {
                'pattern': r'([A-Za-z_][A-Za-z0-9_]*)\s+vs\s+\1',
                'type': AnomalyType.INCONSISTENCY,
                'severity': 'low',
                'confidence': 0.6,
                'issue': 'Inconsistent naming of same entity',
                'resolution': 'Use consistent naming for the same entity'
            },
            # Inconsistent operation
            {
                'pattern': r'(extract|get|pull|read).*and.*(delete|remove|erase)',
                'type': AnomalyType.INCONSISTENCY,
                'severity': 'high',
                'confidence': 0.8,
                'issue': 'Data extraction and deletion in same operation is inconsistent',
                'resolution': 'Separate extract and delete operations into different tasks'
            }
        ]
        
        # Define technical impossibility patterns
        self.impossibility_patterns = [
            {
                'pattern': r'(real-?time|live|instant).*vs.*(monthly|yearly|batch)',
                'type': AnomalyType.TECHNICAL_IMPOSSIBILITY,
                'severity': 'high',
                'confidence': 0.9,
                'issue': 'Real-time processing requirement is technically incompatible with monthly execution',
                'resolution': 'Choose appropriate processing frequency for real-time requirements'
            }
        ]
        
        # Define data quality issue patterns
        self.dq_patterns = [
            {
                'pattern': r'without validation|no validation|skip validation',
                'type': AnomalyType.DATA_QUALITY_ISSUE,
                'severity': 'medium',
                'confidence': 0.7,
                'issue': 'Skipping data validation may lead to quality issues',
                'resolution': 'Include appropriate validation steps to ensure data quality'
            }
        ]
    
    def detect_anomalies(self, requirement_text: str) -> AnomalyDetectionResult:
        """
        Detect anomalies in a requirement text.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            AnomalyDetectionResult with findings
        """
        anomalies = []
        text_lower = requirement_text.lower()
        
        # Check for contradictions
        for pattern_info in self.contradiction_patterns:
            if re.search(pattern_info['pattern'], text_lower, re.IGNORECASE):
                anomaly = Anomaly(
                    anomaly_type=pattern_info['type'],
                    issue=pattern_info['issue'],
                    severity=pattern_info['severity'],
                    confidence=pattern_info['confidence'],
                    suggested_resolution=pattern_info['resolution'],
                    affected_components=['requirement']
                )
                anomalies.append(anomaly)
        
        # Check for inconsistencies
        for pattern_info in self.inconsistency_patterns:
            if re.search(pattern_info['pattern'], text_lower, re.IGNORECASE):
                anomaly = Anomaly(
                    anomaly_type=pattern_info['type'],
                    issue=pattern_info['issue'],
                    severity=pattern_info['severity'],
                    confidence=pattern_info['confidence'],
                    suggested_resolution=pattern_info['resolution'],
                    affected_components=['requirement']
                )
                anomalies.append(anomaly)
        
        # Check for technical impossibilities
        for pattern_info in self.impossibility_patterns:
            if re.search(pattern_info['pattern'], text_lower, re.IGNORECASE):
                anomaly = Anomaly(
                    anomaly_type=pattern_info['type'],
                    issue=pattern_info['issue'],
                    severity=pattern_info['severity'],
                    confidence=pattern_info['confidence'],
                    suggested_resolution=pattern_info['resolution'],
                    affected_components=['requirement']
                )
                anomalies.append(anomaly)
        
        # Check for data quality issues
        for pattern_info in self.dq_patterns:
            if re.search(pattern_info['pattern'], text_lower, re.IGNORECASE):
                anomaly = Anomaly(
                    anomaly_type=pattern_info['type'],
                    issue=pattern_info['issue'],
                    severity=pattern_info['severity'],
                    confidence=pattern_info['confidence'],
                    suggested_resolution=pattern_info['resolution'],
                    affected_components=['data_validation']
                )
                anomalies.append(anomaly)
        
        # Calculate overall confidence
        overall_confidence = sum(anomaly.confidence for anomaly in anomalies) / len(anomalies) if anomalies else 0.0
        
        # Create summary
        if anomalies:
            summary = f"Detected {len(anomalies)} potential issues in the requirement"
        else:
            summary = "No anomalies detected in the requirement"
        
        return AnomalyDetectionResult(
            has_anomalies=len(anomalies) > 0,
            anomalies=anomalies,
            confidence=overall_confidence,
            summary=summary
        )
    
    def detect_contextual_anomalies(self, requirement_text: str, context_info: Dict[str, str] = None) -> List[Anomaly]:
        """
        Detect anomalies based on broader context information.
        
        Args:
            requirement_text: Natural language requirement
            context_info: Additional context information (database types, existing packages, etc.)
            
        Returns:
            List of contextual anomalies
        """
        contextual_anomalies = []
        
        if not context_info:
            return contextual_anomalies
        
        # Check for database compatibility issues
        if 'source_db_type' in context_info and 'dest_db_type' in context_info:
            source_db = context_info['source_db_type'].lower()
            dest_db = context_info['dest_db_type'].lower()
            
            if source_db != dest_db:
                # Check if transformation is mentioned
                if 'transform' not in requirement_text and 'convert' not in requirement_text:
                    anomaly = Anomaly(
                        anomaly_type=AnomalyType.TECHNICAL_IMPOSSIBILITY,
                        issue=f'Potential compatibility issue between {source_db} and {dest_db} databases',
                        severity='medium',
                        confidence=0.7,
                        suggested_resolution='Consider data transformations to handle database-specific differences',
                        affected_components=['connection', 'data_flow']
                    )
                    contextual_anomalies.append(anomaly)
        
        # Check for schema consistency
        if 'source_schema' in context_info and 'dest_schema' in context_info:
            source_schema = context_info['source_schema']
            dest_schema = context_info['dest_schema']
            
            # This is a simplified check - in real implementation, we'd compare actual schemas
            if source_schema != dest_schema:
                anomaly = Anomaly(
                    anomaly_type=AnomalyType.INCONSISTENCY,
                    issue='Schema mismatch between source and destination',
                    severity='high',
                    confidence=0.8,
                    suggested_resolution='Map source fields to destination fields explicitly',
                    affected_components=['data_flow', 'mappings']
                )
                contextual_anomalies.append(anomaly)
        
        return contextual_anomalies


class AnomalyDetectionSystem:
    """
    Main system for anomaly detection in SSIS requirements
    """
    
    def __init__(self):
        self.detector = AnomalyDetector()
    
    def analyze_requirement(self, requirement_text: str, context_info: Dict[str, str] = None) -> AnomalyDetectionResult:
        """
        Analyze a requirement for anomalies.
        
        Args:
            requirement_text: Natural language requirement
            context_info: Optional context information
            
        Returns:
            AnomalyDetectionResult with findings
        """
        # Detect basic anomalies in the requirement
        result = self.detector.detect_anomalies(requirement_text)
        
        # Detect contextual anomalies if context is provided
        if context_info:
            contextual_anomalies = self.detector.detect_contextual_anomalies(requirement_text, context_info)
            result.anomalies.extend(contextual_anomalies)
            result.has_anomalies = len(result.anomalies) > 0
            result.confidence = sum(a.confidence for a in result.anomalies) / len(result.anomalies) if result.anomalies else 0.0
        
        return result
    
    def generate_anomaly_report(self, result: AnomalyDetectionResult) -> str:
        """
        Generate a formatted report of detected anomalies.
        """
        report = []
        report.append("SSIS Requirement Anomaly Detection Report")
        report.append("=" * 45)
        report.append(f"Has Anomalies: {result.has_anomalies}")
        report.append(f"Overall Confidence: {result.confidence:.2f}")
        report.append(f"Summary: {result.summary}")
        report.append("")
        
        if result.anomalies:
            report.append("DETECTED ANOMALIES:")
            report.append("-" * 20)
            
            for i, anomaly in enumerate(result.anomalies, 1):
                report.append(f"{i}. Issue: {anomaly.issue}")
                report.append(f"   Type: {anomaly.anomaly_type.value}")
                report.append(f"   Severity: {anomaly.severity.upper()}")
                report.append(f"   Confidence: {anomaly.confidence:.2f}")
                report.append(f"   Resolution: {anomaly.suggested_resolution}")
                if anomaly.affected_components:
                    report.append(f"   Affected: {', '.join(anomaly.affected_components)}")
                report.append("")
        else:
            report.append("No anomalies detected in the requirement.")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Anomaly Detection for Contradictory Requirements")
    print("=" * 50)
    
    # Initialize the anomaly detection system
    anomaly_system = AnomalyDetectionSystem()
    
    # Test requirements with various types of anomalies
    test_requirements = [
        "Extract customer data in real-time from ProductionDB to ReportingDB for daily batch processing",
        "Load millions of transaction records with immediate processing requirements",
        "Transform customer data without making any modifications to the data",
        "Process sensitive financial data and make it publicly accessible",
        "Aggregate sales data and keep it as individual records",
        "Extract customer data and delete it from source in the same operation",
        "Process production data with limited test environment resources",
        "Load data without validation to improve performance",
        "Get customer information from source to destination for regular monthly processing"
    ]
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req}")
        
        # Analyze the requirement
        result = anomaly_system.analyze_requirement(req)
        
        print(f"Has anomalies: {result.has_anomalies}")
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Anomaly count: {len(result.anomalies)}")
        
        if result.anomalies:
            print("\nDetected anomalies:")
            for j, anomaly in enumerate(result.anomalies):
                print(f"  {j+1}. {anomaly.issue} (Severity: {anomaly.severity})")
                print(f"      Resolution: {anomaly.suggested_resolution}")
        else:
            print("  No anomalies detected")
    
    # Test with context information
    print(f"\n{'='*60}")
    print("TESTING WITH CONTEXT INFORMATION")
    print("="*60)
    
    context_info = {
        'source_db_type': 'SQL Server',
        'dest_db_type': 'Oracle',
        'source_schema': 'dbo.Customers',
        'dest_schema': 'sales.client_info'
    }
    
    context_req = "Extract customer data from SQL Server to Oracle without transformations"
    print(f"Requirement: {context_req}")
    print(f"Context: {context_info}")
    
    context_result = anomaly_system.analyze_requirement(context_req, context_info)
    context_report = anomaly_system.generate_anomaly_report(context_result)
    print(f"\nReport:\n{context_report}")
    
    print(f"\nAnomaly Detection System successfully implemented!")
    print("The system identifies contradictions and logical issues in SSIS requirements.")