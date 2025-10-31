"""
Automated Alert System with Root Cause Analysis for Data Integration Anomalies
This module implements an automated system to generate alerts when anomalies 
are detected and performs root cause analysis to identify underlying issues.
"""

import smtplib
import json
import sqlite3
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import hashlib
import threading
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class AlertSeverity(Enum):
    """Severity levels for alerts"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertChannel(Enum):
    """Channels through which alerts can be sent"""
    EMAIL = "email"
    SLACK = "slack"
    SMS = "sms"
    SYSTEM_LOG = "system_log"
    DATABASE = "database"


class AnomalyType(Enum):
    """Types of anomalies that can trigger alerts"""
    DATA_QUALITY_ISSUE = "data_quality_issue"
    PERFORMANCE_DEGRADATION = "performance_degradation"
    FAILURE_PREDICTION = "failure_prediction"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    SECURITY_VIOLATION = "security_violation"
    CONFIGURATION_CHANGE = "configuration_change"
    BUSINESS_RULE_VIOLATION = "business_rule_violation"


@dataclass
class Anomaly:
    """Represents a detected anomaly"""
    anomaly_id: str
    anomaly_type: AnomalyType
    source: str  # Source of the anomaly (table, process, system, etc.)
    description: str
    severity: AlertSeverity
    timestamp: datetime
    details: Dict[str, Any]
    confidence: float  # 0.0 to 1.0


@dataclass
class Alert:
    """Represents an alert generated from an anomaly"""
    alert_id: str
    anomaly: Anomaly
    severity: AlertSeverity
    channel: AlertChannel
    recipients: List[str]
    subject: str
    message: str
    timestamp: datetime
    acknowledged: bool = False
    acknowledged_by: Optional[str] = None
    acknowledged_timestamp: Optional[datetime] = None
    escalation_level: int = 0  # 0 = initial, higher numbers = escalated


@dataclass
class RootCauseAnalysis:
    """Result of root cause analysis for an anomaly"""
    anomaly_id: str
    likely_causes: List[Tuple[str, float]]  # [(cause, confidence), ...]
    evidence: List[str]  # Supporting evidence
    recommendations: List[str]  # Recommended actions
    confidence: float  # Overall confidence in the analysis


class AlertConfiguration:
    """Configuration for the alert system"""
    
    def __init__(self):
        # Alert routing configuration
        self.alert_routing = {
            AlertSeverity.INFO: [AlertChannel.SYSTEM_LOG],
            AlertSeverity.WARNING: [AlertChannel.SYSTEM_LOG, AlertChannel.EMAIL],
            AlertSeverity.ERROR: [AlertChannel.SYSTEM_LOG, AlertChannel.EMAIL, AlertChannel.SLACK],
            AlertSeverity.CRITICAL: [AlertChannel.SYSTEM_LOG, AlertChannel.EMAIL, AlertChannel.SLACK, AlertChannel.SMS]
        }
        
        # Escalation configuration (minutes before escalation)
        self.escalation_intervals = {
            0: 0,      # Immediate
            1: 15,     # 15 minutes
            2: 60,     # 1 hour
            3: 240     # 4 hours
        }
        
        # Suppression rules (prevent duplicate alerts)
        self.suppression_window_minutes = 30
        self.similar_alert_suppression = True
        
        # Notification recipients
        self.recipients = {
            AlertChannel.EMAIL: ["admin@example.com", "data-team@example.com"],
            AlertChannel.SLACK: ["#data-integration-alerts"],
            AlertChannel.SMS: ["+1234567890"]
        }
        
        # Root cause analysis settings
        self.enable_root_cause_analysis = True
        self.root_cause_timeout_seconds = 30
        
        # Database settings
        self.database_path = "alerts.db"
        
        # Email settings
        self.smtp_server = "localhost"
        self.smtp_port = 587
        self.email_sender = "alerts@company.com"
        self.email_username = ""
        self.email_password = ""


class AlertDatabase:
    """Database for storing and managing alerts"""
    
    def __init__(self, db_path: str = "alerts.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the alerts database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                alert_id TEXT PRIMARY KEY,
                anomaly_id TEXT,
                severity TEXT,
                channel TEXT,
                recipients TEXT,
                subject TEXT,
                message TEXT,
                timestamp DATETIME,
                acknowledged BOOLEAN,
                acknowledged_by TEXT,
                acknowledged_timestamp DATETIME,
                escalation_level INTEGER
            )
        """)
        
        # Create anomalies table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS anomalies (
                anomaly_id TEXT PRIMARY KEY,
                anomaly_type TEXT,
                source TEXT,
                description TEXT,
                severity TEXT,
                timestamp DATETIME,
                details TEXT,
                confidence REAL
            )
        """)
        
        # Create root cause analysis table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS root_cause_analysis (
                anomaly_id TEXT PRIMARY KEY,
                likely_causes TEXT,
                evidence TEXT,
                recommendations TEXT,
                confidence REAL,
                analysis_timestamp DATETIME
            )
        """)
        
        conn.commit()
        conn.close()
    
    def store_alert(self, alert: Alert):
        """Store an alert in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO alerts 
            (alert_id, anomaly_id, severity, channel, recipients, subject, message, 
             timestamp, acknowledged, acknowledged_by, acknowledged_timestamp, escalation_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert.alert_id,
            alert.anomaly.anomaly_id,
            alert.severity.value,
            alert.channel.value,
            json.dumps(alert.recipients),
            alert.subject,
            alert.message,
            alert.timestamp.isoformat(),
            alert.acknowledged,
            alert.acknowledged_by,
            alert.acknowledged_timestamp.isoformat() if alert.acknowledged_timestamp else None,
            alert.escalation_level
        ))
        
        conn.commit()
        conn.close()
    
    def store_anomaly(self, anomaly: Anomaly):
        """Store an anomaly in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO anomalies 
            (anomaly_id, anomaly_type, source, description, severity, timestamp, details, confidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            anomaly.anomaly_id,
            anomaly.anomaly_type.value,
            anomaly.source,
            anomaly.description,
            anomaly.severity.value,
            anomaly.timestamp.isoformat(),
            json.dumps(anomaly.details),
            anomaly.confidence
        ))
        
        conn.commit()
        conn.close()
    
    def store_root_cause_analysis(self, rca: RootCauseAnalysis):
        """Store root cause analysis results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO root_cause_analysis 
            (anomaly_id, likely_causes, evidence, recommendations, confidence, analysis_timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            rca.anomaly_id,
            json.dumps(rca.likely_causes),
            json.dumps(rca.evidence),
            json.dumps(rca.recommendations),
            rca.confidence,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def get_recent_alerts(self, hours: int = 24) -> List[Alert]:
        """Get alerts from the last N hours"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since_time = datetime.now() - timedelta(hours=hours)
        
        cursor.execute("""
            SELECT alert_id, anomaly_id, severity, channel, recipients, subject, message,
                   timestamp, acknowledged, acknowledged_by, acknowledged_timestamp, escalation_level
            FROM alerts
            WHERE timestamp > ?
            ORDER BY timestamp DESC
        """, (since_time.isoformat(),))
        
        rows = cursor.fetchall()
        conn.close()
        
        alerts = []
        for row in rows:
            # Reconstruct Alert object
            alert = Alert(
                alert_id=row[0],
                anomaly=Anomaly("", AnomalyType.DATA_QUALITY_ISSUE, "", "", AlertSeverity.INFO, datetime.now(), {}, 0.0),  # Placeholder
                severity=AlertSeverity(row[2]),
                channel=AlertChannel(row[3]),
                recipients=json.loads(row[4]),
                subject=row[5],
                message=row[6],
                timestamp=datetime.fromisoformat(row[7]),
                acknowledged=bool(row[8]),
                acknowledged_by=row[9],
                acknowledged_timestamp=datetime.fromisoformat(row[10]) if row[10] else None,
                escalation_level=row[11]
            )
            alerts.append(alert)
        
        return alerts
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str):
        """Mark an alert as acknowledged"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE alerts 
            SET acknowledged = 1, acknowledged_by = ?, acknowledged_timestamp = ?
            WHERE alert_id = ?
        """, (acknowledged_by, datetime.now().isoformat(), alert_id))
        
        conn.commit()
        conn.close()


class NotificationService:
    """Service for sending notifications through various channels"""
    
    def __init__(self, config: AlertConfiguration):
        self.config = config
    
    def send_email(self, recipients: List[str], subject: str, message: str):
        """Send email notification"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.config.email_sender
            msg['To'] = ", ".join(recipients)
            msg['Subject'] = subject
            
            # Add body to email
            msg.attach(MIMEText(message, 'plain'))
            
            # Create SMTP session
            server = smtplib.SMTP(self.config.smtp_server, self.config.smtp_port)
            server.starttls()  # Enable TLS encryption
            if self.config.email_username and self.config.email_password:
                server.login(self.config.email_username, self.config.email_password)
            
            # Send email
            text = msg.as_string()
            server.sendmail(self.config.email_sender, recipients, text)
            server.quit()
            
            print(f"Email sent successfully to {', '.join(recipients)}")
            return True
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False
    
    def send_slack_notification(self, channels: List[str], message: str):
        """Send Slack notification (placeholder implementation)"""
        # In a real implementation, you would use the Slack API
        print(f"Slack notification sent to {', '.join(channels)}: {message}")
        return True
    
    def send_sms(self, phone_numbers: List[str], message: str):
        """Send SMS notification (placeholder implementation)"""
        # In a real implementation, you would use an SMS service API
        print(f"SMS sent to {', '.join(phone_numbers)}: {message}")
        return True
    
    def log_to_system(self, message: str, severity: AlertSeverity):
        """Log message to system log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {severity.value.upper()}: {message}"
        print(log_entry)
        # In a real implementation, you might write to a log file or system logger
        return True
    
    def send_notification(self, channel: AlertChannel, recipients: List[str], 
                         subject: str, message: str) -> bool:
        """Send notification through the specified channel"""
        if channel == AlertChannel.EMAIL:
            return self.send_email(recipients, subject, message)
        elif channel == AlertChannel.SLACK:
            return self.send_slack_notification(recipients, message)
        elif channel == AlertChannel.SMS:
            return self.send_sms(recipients, message)
        elif channel == AlertChannel.SYSTEM_LOG:
            # For system log, treat the subject as the severity indicator
            severity = AlertSeverity.INFO
            if "CRITICAL" in subject.upper():
                severity = AlertSeverity.CRITICAL
            elif "ERROR" in subject.upper():
                severity = AlertSeverity.ERROR
            elif "WARNING" in subject.upper():
                severity = AlertSeverity.WARNING
            return self.log_to_system(message, severity)
        else:
            print(f"Unsupported notification channel: {channel}")
            return False


class RootCauseAnalyzer:
    """Performs root cause analysis for detected anomalies"""
    
    def __init__(self):
        # Knowledge base of common causes and solutions
        self.cause_knowledge_base = {
            AnomalyType.DATA_QUALITY_ISSUE: [
                ("Source system data corruption", 0.3),
                ("Network transmission errors", 0.2),
                ("ETL transformation logic error", 0.25),
                ("Source system schema changes", 0.15),
                ("Data type mismatches", 0.1)
            ],
            AnomalyType.PERFORMANCE_DEGRADATION: [
                ("Resource contention", 0.35),
                ("Database locking issues", 0.25),
                ("Network latency", 0.15),
                ("Increased data volume", 0.15),
                ("Query optimization needed", 0.1)
            ],
            AnomalyType.FAILURE_PREDICTION: [
                ("Upcoming system maintenance", 0.2),
                ("Resource exhaustion imminent", 0.3),
                ("Connection instability", 0.25),
                ("Authentication issues", 0.15),
                ("Data validation failures", 0.1)
            ],
            AnomalyType.RESOURCE_EXHAUSTION: [
                ("Memory leak", 0.3),
                ("Disk space shortage", 0.25),
                ("CPU throttling", 0.2),
                ("Database connection pool exhaustion", 0.15),
                ("Thread starvation", 0.1)
            ],
            AnomalyType.SECURITY_VIOLATION: [
                ("Unauthorized access attempt", 0.4),
                ("Credential compromise", 0.25),
                ("Data exfiltration attempt", 0.2),
                ("Malware infection", 0.1),
                ("Configuration vulnerability", 0.05)
            ]
        }
        
        # Evidence patterns
        self.evidence_patterns = {
            "high_cpu_usage": "CPU utilization exceeded 90% for more than 10 minutes",
            "memory_leak": "Memory usage increased steadily over time without release",
            "network_latency": "Network response times exceeded normal thresholds by 300%",
            "data_volume_spike": "Data volume increased by more than 200% compared to baseline",
            "connection_failures": "Multiple connection attempts failed consecutively",
            "authentication_errors": "Repeated authentication failures detected",
            "schema_changes": "Source schema has changed since last successful run",
            "lock_waits": "Database locks exceeded normal wait times"
        }
    
    def analyze_root_cause(self, anomaly: Anomaly) -> RootCauseAnalysis:
        """
        Perform root cause analysis for the given anomaly
        
        Args:
            anomaly: The anomaly to analyze
            
        Returns:
            RootCauseAnalysis with likely causes and recommendations
        """
        # Get likely causes based on anomaly type
        likely_causes = self.cause_knowledge_base.get(anomaly.anomaly_type, [])
        
        # Adjust confidence based on provided details
        adjusted_causes = []
        for cause, base_confidence in likely_causes:
            # Adjust confidence based on anomaly details
            adjusted_confidence = self._adjust_confidence(base_confidence, cause, anomaly)
            adjusted_causes.append((cause, adjusted_confidence))
        
        # Sort by confidence
        adjusted_causes.sort(key=lambda x: x[1], reverse=True)
        
        # Generate evidence
        evidence = self._generate_evidence(anomaly)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(anomaly, adjusted_causes)
        
        # Calculate overall confidence
        overall_confidence = self._calculate_overall_confidence(adjusted_causes)
        
        return RootCauseAnalysis(
            anomaly_id=anomaly.anomaly_id,
            likely_causes=adjusted_causes,
            evidence=evidence,
            recommendations=recommendations,
            confidence=overall_confidence
        )
    
    def _adjust_confidence(self, base_confidence: float, cause: str, anomaly: Anomaly) -> float:
        """Adjust confidence based on anomaly details"""
        adjusted = base_confidence
        
        # Look for specific details that support this cause
        details_str = json.dumps(anomaly.details).lower()
        
        if "cpu" in cause.lower() and ("cpu" in details_str or "utilization" in details_str):
            adjusted += 0.1
        if "memory" in cause.lower() and ("memory" in details_str or "ram" in details_str):
            adjusted += 0.1
        if "network" in cause.lower() and ("network" in details_str or "latency" in details_str):
            adjusted += 0.1
        if "connection" in cause.lower() and ("connection" in details_str or "failed" in details_str):
            adjusted += 0.1
        if "schema" in cause.lower() and ("schema" in details_str or "column" in details_str):
            adjusted += 0.1
        if "authentication" in cause.lower() and ("auth" in details_str or "password" in details_str):
            adjusted += 0.1
        
        return min(1.0, adjusted)  # Cap at 1.0
    
    def _generate_evidence(self, anomaly: Anomaly) -> List[str]:
        """Generate evidence supporting the root cause analysis"""
        evidence = []
        
        # Add evidence based on anomaly details
        if "cpu" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("high_cpu_usage", ""))
        if "memory" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("memory_leak", ""))
        if "network" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("network_latency", ""))
        if "volume" in str(anomaly.details).lower() or "size" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("data_volume_spike", ""))
        if "connection" in str(anomaly.details).lower() or "connect" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("connection_failures", ""))
        if "auth" in str(anomaly.details).lower() or "password" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("authentication_errors", ""))
        if "schema" in str(anomaly.details).lower() or "column" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("schema_changes", ""))
        if "lock" in str(anomaly.details).lower():
            evidence.append(self.evidence_patterns.get("lock_waits", ""))
        
        # Filter out empty evidence strings
        return [ev for ev in evidence if ev]
    
    def _generate_recommendations(self, anomaly: Anomaly, likely_causes: List[Tuple[str, float]]) -> List[str]:
        """Generate recommendations based on the likely causes"""
        recommendations = []
        
        # Get top likely causes
        top_causes = [cause for cause, confidence in likely_causes[:3]]
        
        for cause in top_causes:
            if "resource" in cause.lower() or "cpu" in cause.lower() or "memory" in cause.lower():
                recommendations.extend([
                    "Monitor system resource utilization",
                    "Scale up system resources if consistently high utilization",
                    "Optimize queries to reduce resource consumption"
                ])
            elif "network" in cause.lower():
                recommendations.extend([
                    "Check network connectivity and bandwidth",
                    "Monitor for network latency spikes",
                    "Consider using local staging for large data transfers"
                ])
            elif "connection" in cause.lower():
                recommendations.extend([
                    "Implement retry logic with exponential backoff",
                    "Check connection pool configuration",
                    "Verify authentication credentials"
                ])
            elif "schema" in cause.lower():
                recommendations.extend([
                    "Review source system schema changes",
                    "Update ETL mappings to accommodate new schema",
                    "Implement schema evolution handling"
                ])
            elif "authentication" in cause.lower():
                recommendations.extend([
                    "Rotate and secure authentication credentials",
                    "Implement credential rotation automation",
                    "Audit access permissions"
                ])
            elif "security" in cause.lower():
                recommendations.extend([
                    "Review security logs for suspicious activity",
                    "Implement additional monitoring for security events",
                    "Update security policies and controls"
                ])
            elif "performance" in cause.lower():
                recommendations.extend([
                    "Analyze query execution plans",
                    "Consider indexing strategies",
                    "Review ETL job scheduling"
                ])
        
        # Add general recommendations based on severity
        if anomaly.severity == AlertSeverity.CRITICAL:
            recommendations.append("Immediate investigation and remediation required")
            recommendations.append("Consider pausing affected processes until issue is resolved")
        elif anomaly.severity == AlertSeverity.ERROR:
            recommendations.append("Prioritize investigation within 24 hours")
        elif anomaly.severity == AlertSeverity.WARNING:
            recommendations.append("Monitor situation and investigate if persists")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def _calculate_overall_confidence(self, likely_causes: List[Tuple[str, float]]) -> float:
        """Calculate overall confidence in the analysis"""
        if not likely_causes:
            return 0.0
        
        # Weighted average of top causes
        top_causes = likely_causes[:3]
        total_weight = sum(range(len(top_causes), 0, -1))  # 3, 2, 1 for top 3
        weighted_sum = sum(conf * weight for (_, conf), weight in zip(top_causes, range(len(top_causes), 0, -1)))
        
        if total_weight == 0:
            return max(conf for _, conf in likely_causes)
        
        return min(1.0, weighted_sum / total_weight)


class AutomatedAlertSystem:
    """
    Main system for automated alerts with root cause analysis
    """
    
    def __init__(self, config: Optional[AlertConfiguration] = None):
        self.config = config or AlertConfiguration()
        self.notification_service = NotificationService(self.config)
        self.database = AlertDatabase(self.config.database_path)
        self.root_cause_analyzer = RootCauseAnalyzer()
        
        # Suppression tracking
        self.suppression_cache = defaultdict(list)  # source -> [timestamps]
        
        # Active alerts tracking
        self.active_alerts = {}  # alert_id -> Alert
        
        print("Automated Alert System initialized")
    
    def process_anomaly(self, anomaly: Anomaly) -> Optional[Alert]:
        """
        Process an anomaly and generate appropriate alerts
        
        Args:
            anomaly: The anomaly to process
            
        Returns:
            Generated Alert object or None if suppressed
        """
        # Check if alert should be suppressed
        if self._should_suppress_alert(anomaly):
            print(f"Alert suppressed for anomaly: {anomaly.anomaly_id}")
            return None
        
        # Store the anomaly in database
        self.database.store_anomaly(anomaly)
        
        # Perform root cause analysis if enabled
        root_cause_analysis = None
        if self.config.enable_root_cause_analysis:
            try:
                root_cause_analysis = self.root_cause_analyzer.analyze_root_cause(anomaly)
                # Store RCA in database
                self.database.store_root_cause_analysis(root_cause_analysis)
            except Exception as e:
                print(f"Root cause analysis failed: {str(e)}")
        
        # Generate alerts for each configured channel based on severity
        channels = self.config.alert_routing.get(anomaly.severity, [AlertChannel.SYSTEM_LOG])
        
        # Generate alert content
        alert_subject, alert_message = self._generate_alert_content(anomaly, root_cause_analysis)
        
        # Create alert for each channel
        alerts = []
        for channel in channels:
            recipients = self.config.recipients.get(channel, [])
            
            # Generate unique alert ID
            alert_id = self._generate_alert_id(anomaly, channel)
            
            alert = Alert(
                alert_id=alert_id,
                anomaly=anomaly,
                severity=anomaly.severity,
                channel=channel,
                recipients=recipients,
                subject=alert_subject,
                message=alert_message,
                timestamp=datetime.now()
            )
            
            # Send the notification
            success = self.notification_service.send_notification(
                channel, recipients, alert_subject, alert_message
            )
            
            if success:
                # Store alert in database
                self.database.store_alert(alert)
                self.active_alerts[alert_id] = alert
                alerts.append(alert)
                
                print(f"Alert {alert_id} sent via {channel.value}")
            else:
                print(f"Failed to send alert {alert_id} via {channel.value}")
        
        return alerts[0] if alerts else None
    
    def _should_suppress_alert(self, anomaly: Anomaly) -> bool:
        """Check if an alert should be suppressed to prevent noise"""
        if not self.config.similar_alert_suppression:
            return False
        
        # Check suppression cache for similar alerts
        current_time = datetime.now()
        suppression_key = f"{anomaly.source}_{anomaly.anomaly_type.value}"
        
        # Remove old timestamps outside the suppression window
        self.suppression_cache[suppression_key] = [
            timestamp for timestamp in self.suppression_cache[suppression_key]
            if current_time - timestamp < timedelta(minutes=self.config.suppression_window_minutes)
        ]
        
        # If we have recent alerts of the same type from the same source, suppress
        if self.suppression_cache[suppression_key]:
            return True
        
        # Add current timestamp to suppression cache
        self.suppression_cache[suppression_key].append(current_time)
        return False
    
    def _generate_alert_content(self, anomaly: Anomaly, 
                              root_cause_analysis: Optional[RootCauseAnalysis]) -> Tuple[str, str]:
        """Generate alert subject and message content"""
        # Subject line
        subject = f"[{anomaly.severity.value.upper()}] {anomaly.anomaly_type.value.replace('_', ' ').title()}"
        
        # Detailed message
        message_lines = [
            f"Anomaly ID: {anomaly.anomaly_id}",
            f"Source: {anomaly.source}",
            f"Timestamp: {anomaly.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Severity: {anomaly.severity.value}",
            f"Confidence: {anomaly.confidence:.2f}",
            "",
            f"Description: {anomaly.description}",
            ""
        ]
        
        # Add details if present
        if anomaly.details:
            message_lines.append("Details:")
            for key, value in anomaly.details.items():
                message_lines.append(f"  {key}: {value}")
            message_lines.append("")
        
        # Add root cause analysis if available
        if root_cause_analysis:
            message_lines.append("ROOT CAUSE ANALYSIS:")
            message_lines.append("-" * 20)
            message_lines.append(f"Overall Confidence: {root_cause_analysis.confidence:.2f}")
            message_lines.append("")
            
            if root_cause_analysis.likely_causes:
                message_lines.append("Likely Causes:")
                for cause, confidence in root_cause_analysis.likely_causes[:3]:  # Top 3 causes
                    message_lines.append(f"  {cause} (Confidence: {confidence:.2f})")
                message_lines.append("")
            
            if root_cause_analysis.evidence:
                message_lines.append("Evidence:")
                for evidence in root_cause_analysis.evidence[:5]:  # Top 5 evidence
                    message_lines.append(f"  • {evidence}")
                message_lines.append("")
            
            if root_cause_analysis.recommendations:
                message_lines.append("Recommendations:")
                for recommendation in root_cause_analysis.recommendations[:5]:  # Top 5 recommendations
                    message_lines.append(f"  • {recommendation}")
                message_lines.append("")
        
        # Add acknowledgment instruction
        message_lines.append("To acknowledge this alert, please contact the data team or use the alert management system.")
        
        return subject, "\n".join(message_lines)
    
    def _generate_alert_id(self, anomaly: Anomaly, channel: AlertChannel) -> str:
        """Generate a unique alert ID"""
        # Create a hash based on anomaly ID, channel, and timestamp
        hash_input = f"{anomaly.anomaly_id}_{channel.value}_{datetime.now().isoformat()}"
        return hashlib.md5(hash_input.encode()).hexdigest()[:12]
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """
        Acknowledge an alert
        
        Args:
            alert_id: ID of the alert to acknowledge
            acknowledged_by: Who acknowledged the alert
            
        Returns:
            True if successful, False otherwise
        """
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.acknowledged = True
            alert.acknowledged_by = acknowledged_by
            alert.acknowledged_timestamp = datetime.now()
            
            # Update in database
            self.database.acknowledge_alert(alert_id, acknowledged_by)
            
            print(f"Alert {alert_id} acknowledged by {acknowledged_by}")
            return True
        else:
            print(f"Alert {alert_id} not found")
            return False
    
    def escalate_alert(self, alert_id: str) -> bool:
        """
        Escalate an alert to the next level
        
        Args:
            alert_id: ID of the alert to escalate
            
        Returns:
            True if successful, False otherwise
        """
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            
            # Check if escalation is warranted
            if alert.escalation_level < len(self.config.escalation_intervals) - 1:
                alert.escalation_level += 1
                
                # Send escalated alert
                new_channel = AlertChannel.SMS  # Example escalation channel
                recipients = self.config.recipients.get(new_channel, [])
                
                success = self.notification_service.send_notification(
                    new_channel, recipients, 
                    f"[ESCALATED] {alert.subject}", 
                    f"This alert has been escalated.\n\n{alert.message}"
                )
                
                if success:
                    # Store escalation in database
                    self.database.store_alert(alert)
                    print(f"Alert {alert_id} escalated to level {alert.escalation_level}")
                    return True
                else:
                    print(f"Failed to escalate alert {alert_id}")
                    return False
            else:
                print(f"Alert {alert_id} already at maximum escalation level")
                return False
        else:
            print(f"Alert {alert_id} not found")
            return False
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get a summary of recent alerts"""
        recent_alerts = self.database.get_recent_alerts(24)  # Last 24 hours
        
        summary = {
            "total_alerts": len(recent_alerts),
            "alerts_by_severity": Counter(alert.severity.value for alert in recent_alerts),
            "alerts_by_channel": Counter(alert.channel.value for alert in recent_alerts),
            "acknowledged_alerts": sum(1 for alert in recent_alerts if alert.acknowledged),
            "unacknowledged_alerts": sum(1 for alert in recent_alerts if not alert.acknowledged)
        }
        
        return summary
    
    def generate_alert_report(self) -> str:
        """Generate a comprehensive alert report"""
        summary = self.get_alert_summary()
        recent_alerts = self.database.get_recent_alerts(24)  # Last 24 hours
        
        report = []
        report.append("Automated Alert System Report")
        report.append("=" * 35)
        report.append(f"Report Period: Last 24 hours")
        report.append(f"Total Alerts: {summary['total_alerts']}")
        report.append("")
        
        report.append("Alerts by Severity:")
        for severity, count in summary['alerts_by_severity'].items():
            report.append(f"  {severity.upper()}: {count}")
        report.append("")
        
        report.append("Alerts by Channel:")
        for channel, count in summary['alerts_by_channel'].items():
            report.append(f"  {channel}: {count}")
        report.append("")
        
        report.append("Acknowledgment Status:")
        report.append(f"  Acknowledged: {summary['acknowledged_alerts']}")
        report.append(f"  Unacknowledged: {summary['unacknowledged_alerts']}")
        report.append("")
        
        # Top 5 recent unacknowledged alerts
        unacknowledged = [alert for alert in recent_alerts if not alert.acknowledged][:5]
        if unacknowledged:
            report.append("Recent Unacknowledged Alerts:")
            report.append("-" * 30)
            for alert in unacknowledged:
                report.append(f"  [{alert.timestamp.strftime('%H:%M')}] {alert.subject}")
                report.append(f"    Severity: {alert.severity.value}")
                report.append(f"    Channel: {alert.channel.value}")
                report.append("")
        
        return "\n".join(report)


def main():
    """
    Main function to demonstrate the Automated Alert System
    """
    print("Initializing Automated Alert System with Root Cause Analysis...")
    
    # Create configuration
    config = AlertConfiguration()
    
    # Configure email (for demo purposes)
    config.smtp_server = "smtp.example.com"
    config.email_sender = "alerts@company.com"
    config.recipients[AlertChannel.EMAIL] = ["data-team@company.com", "admin@company.com"]
    config.recipients[AlertChannel.SLACK] = ["#data-alerts"]
    config.recipients[AlertChannel.SMS] = ["+1234567890"]
    
    # Initialize the alert system
    alert_system = AutomatedAlertSystem(config)
    
    print("\n--- Testing Alert Generation ---")
    
    # Create sample anomalies
    sample_anomalies = [
        Anomaly(
            anomaly_id="dq-001",
            anomaly_type=AnomalyType.DATA_QUALITY_ISSUE,
            source="Customer_Table",
            description="Detected 15% null values in email column",
            severity=AlertSeverity.WARNING,
            timestamp=datetime.now(),
            details={
                "column": "email",
                "null_percentage": 15.2,
                "total_records": 100000,
                "affected_records": 15200
            },
            confidence=0.85
        ),
        Anomaly(
            anomaly_id="perf-001",
            anomaly_type=AnomalyType.PERFORMANCE_DEGRADATION,
            source="Monthly_ETL_Job",
            description="Job execution time increased by 300% compared to baseline",
            severity=AlertSeverity.ERROR,
            timestamp=datetime.now(),
            details={
                "job_name": "Monthly_ETL_Job",
                "baseline_time_seconds": 3600,
                "current_time_seconds": 14400,
                "increase_percentage": 300
            },
            confidence=0.92
        ),
        Anomaly(
            anomaly_id="res-001",
            anomaly_type=AnomalyType.RESOURCE_EXHAUSTION,
            source="ETL_Server_Node1",
            description="Memory usage exceeded 95% for 15 minutes",
            severity=AlertSeverity.CRITICAL,
            timestamp=datetime.now(),
            details={
                "resource_type": "memory",
                "usage_percentage": 95.5,
                "duration_minutes": 15,
                "available_gb": 0.5,
                "total_gb": 32
            },
            confidence=0.95
        ),
        Anomaly(
            anomaly_id="sec-001",
            anomaly_type=AnomalyType.SECURITY_VIOLATION,
            source="Customer_Data_Source",
            description="Multiple failed login attempts detected",
            severity=AlertSeverity.CRITICAL,
            timestamp=datetime.now(),
            details={
                "attempts_count": 25,
                "time_window_minutes": 5,
                "source_ip": "192.168.1.100",
                "user_account": "service_account"
            },
            confidence=0.88
        )
    ]
    
    print(f"Generated {len(sample_anomalies)} sample anomalies")
    
    # Process each anomaly
    for i, anomaly in enumerate(sample_anomalies):
        print(f"\nProcessing anomaly {i+1}: {anomaly.anomaly_type.value}")
        print(f"  Source: {anomaly.source}")
        print(f"  Severity: {anomaly.severity.value}")
        
        # Process the anomaly to generate alerts
        alerts = alert_system.process_anomaly(anomaly)
        
        if alerts:
            if isinstance(alerts, list):
                print(f"  Generated {len(alerts)} alerts")
            else:
                print(f"  Generated alert: {alerts.alert_id}")
        else:
            print("  Alert was suppressed")
    
    # Acknowledge one of the alerts
    print(f"\n--- Acknowledging an Alert ---")
    if alert_system.active_alerts:
        alert_id_to_ack = list(alert_system.active_alerts.keys())[0]
        success = alert_system.acknowledge_alert(alert_id_to_ack, "Data Engineer")
        if success:
            print(f"Successfully acknowledged alert {alert_id_to_ack}")
        else:
            print(f"Failed to acknowledge alert {alert_id_to_ack}")
    
    # Generate and display alert report
    print(f"\n--- Alert System Report ---")
    report = alert_system.generate_alert_report()
    print(report)
    
    # Show alert summary
    print(f"\n--- Alert Summary ---")
    summary = alert_system.get_alert_summary()
    print(f"Total alerts: {summary['total_alerts']}")
    print(f"By severity: {dict(summary['alerts_by_severity'])}")
    print(f"By channel: {dict(summary['alerts_by_channel'])}")
    print(f"Acknowledged: {summary['acknowledged_alerts']}")
    print(f"Unacknowledged: {summary['unacknowledged_alerts']}")
    
    print(f"\nAutomated Alert System with Root Cause Analysis successfully implemented!")
    print("The system can automatically generate alerts, perform root cause analysis,")
    print("and send notifications through multiple channels based on severity.")


if __name__ == "__main__":
    main()