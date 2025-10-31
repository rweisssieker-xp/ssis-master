"""
Data Governance and Compliance System for SSIS Packages
This module includes AI components for automatically classifying sensitive data,
managing compliance with data privacy regulations, and monitoring enforcement of
data governance policies.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime
from collections import defaultdict


class DataCategory(Enum):
    """Categories of data based on sensitivity"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    PERSONAL = "personal"  # PII
    FINANCIAL = "financial"
    MEDICAL = "medical"    # PHI
    GOVERNMENT = "government"


class ComplianceRegulation(Enum):
    """Data privacy regulations"""
    GDPR = "GDPR"  # General Data Protection Regulation
    CCPA = "CCPA"  # California Consumer Privacy Act
    HIPAA = "HIPAA"  # Health Insurance Portability and Accountability Act
    PCI_DSS = "PCI_DSS"  # Payment Card Industry Data Security Standard
    SOX = "SOX"  # Sarbanes-Oxley Act


@dataclass
class DataClassification:
    """Classification of a specific data element"""
    element_name: str  # Column, table, or field name
    category: DataCategory
    regulation_requirements: List[ComplianceRegulation]
    confidence: float  # 0.0 to 1.0
    sensitive_keywords: List[str]  # Keywords that led to classification
    pii_elements: List[str]  # Specific PII elements identified


@dataclass
class ComplianceRule:
    """A rule for data governance compliance"""
    regulation: ComplianceRegulation
    rule_name: str
    description: str
    required_actions: List[str]  # What needs to be done to comply
    monitoring_checks: List[str]  # How to verify compliance
    penalty: str  # What happens if not compliant


@dataclass
class ComplianceCheckResult:
    """Result of a compliance check"""
    rule_name: str
    passed: bool
    details: str
    severity: str  # "info", "warning", "violation", "critical"


class SensitiveDataClassifier:
    """
    AI component for automatically classifying sensitive data
    """
    
    def __init__(self):
        # Define patterns that indicate sensitive data
        self.sensitive_patterns = {
            DataCategory.PERSONAL: [
                r'.*ssn.*',  # Social Security Number
                r'.*social.security.*',
                r'.*(first|last)?name.*',
                r'.*address.*',
                r'.*phone.*',
                r'.*email.*',
                r'.*dob.*',  # Date of birth
                r'.*date.of.birth.*',
                r'.*gender.*',
                r'.*nationality.*',
                r'.*passport.*',
                r'.*driving.license.*',
                r'.*national.id.*',
                r'.*employee.id.*',
            ],
            DataCategory.FINANCIAL: [
                r'.*credit.card.*',
                r'.*(credit|debit).card.*',
                r'.*account.number.*',
                r'.*routing.number.*',
                r'.*iban.*',
                r'.*swift.code.*',
                r'.*bank.account.*',
                r'.*(gross|net)?.salary.*',
                r'.*(gross|net)?.pay.*',
                r'.*tax.id.*',
                r'.*w2.*',
                r'.*1099.*',
                r'.*income.*',
                r'.*expense.*',
            ],
            DataCategory.MEDICAL: [
                r'.*medical.record.*',
                r'.*patient.id.*',
                r'.*diagnosis.*',
                r'.*treatment.*',
                r'.*medication.*',
                r'.*health.*',
                r'.*blood.type.*',
                r'.*allergies.*',
                r'.*vital.signs.*',
                r'.*doctor.*',
                r'.*hospital.*',
                r'.*(health|medical).history.*',
            ]
        }
        
        # Additional patterns for restricted/government data
        self.restricted_patterns = [
            r'.*(classified|confidential|secret).*',
            r'.*government.*',
            r'.*military.*',
            r'.*defense.*',
            r'.*security.clearance.*',
            r'.*fiscal.*',
            r'.*audit.*',
        ]
        
        # Map sensitive elements to compliance requirements
        self.compliance_requirements = {
            DataCategory.PERSONAL: [ComplianceRegulation.GDPR, ComplianceRegulation.CCPA],
            DataCategory.FINANCIAL: [ComplianceRegulation.GDPR, ComplianceRegulation.PCI_DSS],
            DataCategory.MEDICAL: [ComplianceRegulation.HIPAA, ComplianceRegulation.GDPR],
        }
    
    def classify_data_element(self, element_name: str) -> DataClassification:
        """
        Classify a data element based on its name and content.
        
        Args:
            element_name: Name of the data element to classify
            
        Returns:
            DataClassification with the classification details
        """
        element_lower = element_name.lower()
        
        # Identify potential categories
        matched_categories = []
        sensitive_keywords = []
        pii_elements = []
        
        # Check against known patterns
        for category, patterns in self.sensitive_patterns.items():
            for pattern in patterns:
                if re.search(pattern, element_lower):
                    matched_categories.append(category)
                    sensitive_keywords.append(re.search(pattern, element_lower).group())
                    if category == DataCategory.PERSONAL:
                        pii_elements.append(re.search(pattern, element_lower).group())
        
        # Check for restricted patterns
        for pattern in self.restricted_patterns:
            if re.search(pattern, element_lower):
                matched_categories.append(DataCategory.RESTRICTED)
                sensitive_keywords.append(re.search(pattern, element_lower).group())
        
        # If no sensitive category matched, use internal as default
        if not matched_categories:
            category = DataCategory.INTERNAL
            confidence = 0.1  # Low confidence for non-sensitive
        else:
            # Use the most sensitive category
            category = self._get_most_sensitive_category(matched_categories)
            confidence = 0.8  # Higher confidence for sensitive matches
        
        # Determine compliance requirements
        regulation_requirements = self.compliance_requirements.get(category, [])
        
        return DataClassification(
            element_name=element_name,
            category=category,
            regulation_requirements=regulation_requirements,
            confidence=confidence,
            sensitive_keywords=sensitive_keywords,
            pii_elements=pii_elements
        )
    
    def classify_data_structure(self, structure_name: str, 
                              column_names: List[str]) -> List[DataClassification]:
        """
        Classify all elements in a data structure (table, file, etc.).
        
        Args:
            structure_name: Name of the data structure
            column_names: List of column names in the structure
            
        Returns:
            List of DataClassifications for each column
        """
        classifications = []
        
        for col_name in column_names:
            classification = self.classify_data_element(col_name)
            classifications.append(classification)
        
        return classifications
    
    def _get_most_sensitive_category(self, categories: List[DataCategory]) -> DataCategory:
        """Get the most sensitive category from a list."""
        sensitivity_order = [
            DataCategory.PUBLIC,
            DataCategory.INTERNAL,
            DataCategory.CONFIDENTIAL,
            DataCategory.FINANCIAL,
            DataCategory.MEDICAL,
            DataCategory.PERSONAL,
            DataCategory.RESTRICTED
        ]
        
        # Return the most sensitive category
        for cat in reversed(sensitivity_order):
            if cat in categories:
                return cat
        
        return DataCategory.INTERNAL  # Default fallback


class ComplianceManager:
    """
    Component for managing compliance with data privacy regulations
    """
    
    def __init__(self):
        self.compliance_rules = self._initialize_compliance_rules()
    
    def _initialize_compliance_rules(self) -> List[ComplianceRule]:
        """Initialize compliance rules for various regulations."""
        return [
            # GDPR Rules
            ComplianceRule(
                regulation=ComplianceRegulation.GDPR,
                rule_name="Data Minimization",
                description="Only collect and process personal data that is adequate, relevant and limited to what is necessary",
                required_actions=["Justify data collection", "Limit data processing"],
                monitoring_checks=["Monitor data volume", "Verify necessity of processing"],
                penalty="Fines up to 4% of annual global turnover or €20 million"
            ),
            ComplianceRule(
                regulation=ComplianceRegulation.GDPR,
                rule_name="Right to Erasure",
                description="Individuals have the right to request deletion of their personal data",
                required_actions=["Implement data deletion procedures", "Track data relationships"],
                monitoring_checks=["Verify deletion across systems", "Check for data copies"],
                penalty="Fines up to 4% of annual global turnover or €20 million"
            ),
            ComplianceRule(
                regulation=ComplianceRegulation.GDPR,
                rule_name="Data Portability",
                description="Individuals have the right to receive their personal data in a structured, commonly used format",
                required_actions=["Implement data export procedures", "Use standard formats"],
                monitoring_checks=["Test export functionality", "Verify data completeness"],
                penalty="Fines up to 4% of annual global turnover or €20 million"
            ),
            # CCPA Rules
            ComplianceRule(
                regulation=ComplianceRegulation.CCPA,
                rule_name="Right to Know",
                description="Consumers have the right to know what personal information is collected about them",
                required_actions=["Maintain data inventory", "Provide access procedures"],
                monitoring_checks=["Audit data collection", "Verify access requests"],
                penalty="Civil penalties up to $7,500 per intentional violation"
            ),
            ComplianceRule(
                regulation=ComplianceRegulation.CCPA,
                rule_name="Right to Delete",
                description="Consumers have the right to request deletion of personal information",
                required_actions=["Implement deletion processes", "Verify deletion completion"],
                monitoring_checks=["Track deletion requests", "Confirm data removal"],
                penalty="Civil penalties up to $7,500 per intentional violation"
            ),
            # HIPAA Rules
            ComplianceRule(
                regulation=ComplianceRegulation.HIPAA,
                rule_name="Minimum Necessary",
                description="Only share minimum necessary PHI for intended purpose",
                required_actions=["Implement access controls", "Limit data sharing"],
                monitoring_checks=["Audit data access", "Monitor data sharing"],
                penalty="Civil monetary penalties from $100 to $50,000 per violation"
            ),
            ComplianceRule(
                regulation=ComplianceRegulation.HIPAA,
                rule_name="Safeguards",
                description="Implement appropriate safeguards to protect PHI",
                required_actions=["Encrypt data", "Implement access controls", "Train staff"],
                monitoring_checks=["Security audits", "Access monitoring", "Training verification"],
                penalty="Civil monetary penalties from $100 to $50,000 per violation"
            ),
            # PCI DSS Rules
            ComplianceRule(
                regulation=ComplianceRegulation.PCI_DSS,
                rule_name="Protect Cardholder Data",
                description="Protect stored cardholder data",
                required_actions=["Encrypt PAN", "Mask PAN during display"],
                monitoring_checks=["Verify encryption", "Check masking implementation"],
                penalty="Fines from $5,000 to $100,000 per month after breach"
            ),
            ComplianceRule(
                regulation=ComplianceRegulation.PCI_DSS,
                rule_name="Strong Access Control",
                description="Restrict access to cardholder data by business need-to-know",
                required_actions=["Implement role-based access", "Regular access reviews"],
                monitoring_checks=["Access audits", "User authorization checks"],
                penalty="Fines from $5,000 to $100,000 per month after breach"
            )
        ]
    
    def get_applicable_rules(self, data_classifications: List[DataClassification]) -> List[ComplianceRule]:
        """
        Get compliance rules that apply to the given data classifications.
        
        Args:
            data_classifications: List of data classifications to check
            
        Returns:
            List of applicable compliance rules
        """
        applicable_regulations = set()
        
        # Collect all regulations that apply to the data
        for classification in data_classifications:
            for reg in classification.regulation_requirements:
                applicable_regulations.add(reg)
        
        # Get all rules for those regulations
        applicable_rules = []
        for rule in self.compliance_rules:
            if rule.regulation in applicable_regulations:
                applicable_rules.append(rule)
        
        return applicable_rules
    
    def check_compliance(self, data_classifications: List[DataClassification], 
                        ssis_package_description: str = "") -> List[ComplianceCheckResult]:
        """
        Check if a data processing activity is compliant.
        
        Args:
            data_classifications: List of data classifications for the process
            ssis_package_description: Description of the SSIS package or data flow
            
        Returns:
            List of compliance check results
        """
        applicable_rules = self.get_applicable_rules(data_classifications)
        results = []
        
        for rule in applicable_rules:
            # For now, just report that the rule applies
            # In a real implementation, we would check if the rule is actually followed
            results.append(ComplianceCheckResult(
                rule_name=rule.rule_name,
                passed=False,  # Default to not passed until verified
                details=f"Rule applies to data but compliance not yet verified: {rule.description}",
                severity="warning"
            ))
        
        return results


class GovernancePolicyMonitor:
    """
    Component for monitoring enforcement of data governance policies
    """
    
    def __init__(self):
        self.policies = {}
        self.violations = []
        self.access_logs = []
    
    def add_policy(self, name: str, definition: str, enforcement_actions: List[str]):
        """Add a data governance policy."""
        self.policies[name] = {
            'definition': definition,
            'enforcement_actions': enforcement_actions,
            'created_at': datetime.now()
        }
    
    def log_access(self, user: str, action: str, data_elements: List[str], 
                   timestamp: datetime = None):
        """Log a data access event."""
        if timestamp is None:
            timestamp = datetime.now()
        
        self.access_logs.append({
            'user': user,
            'action': action,
            'data_elements': data_elements,
            'timestamp': timestamp
        })
    
    def check_policy_violations(self) -> List[Dict[str, Any]]:
        """Check for violations of governance policies."""
        violations = []
        
        # Check for access to restricted data without authorization
        for log in self.access_logs:
            for element in log['data_elements']:
                # Simple check: if element looks like sensitive data and action is not authorized
                if any(keyword in element.lower() for keyword in ['ssn', 'credit.card', 'patient', 'salary']):
                    if log['action'] not in ['read_authorized', 'delete_request', 'export_request']:
                        violations.append({
                            'type': 'Unauthorized access to sensitive data',
                            'details': f"User {log['user']} performed '{log['action']}' on {element}",
                            'timestamp': log['timestamp'],
                            'severity': 'high'
                        })
        
        return violations
    
    def generate_policy_report(self) -> str:
        """Generate a report on governance policy status."""
        report = []
        report.append("Data Governance Policy Report")
        report.append("=" * 32)
        report.append(f"Policies defined: {len(self.policies)}")
        report.append(f"Access events logged: {len(self.access_logs)}")
        report.append("")
        
        if self.policies:
            report.append("Defined Policies:")
            for name, details in self.policies.items():
                report.append(f"  - {name}: {details['definition']}")
            report.append("")
        
        # Check for violations
        violations = self.check_policy_violations()
        report.append(f"Policy Violations Detected: {len(violations)}")
        if violations:
            report.append("Recent Violations:")
            for violation in violations[:5]:  # Show first 5 violations
                report.append(f"  - {violation['details']} ({violation['severity']})")
        
        return "\n".join(report)


class DataGovernanceComplianceSystem:
    """
    Main system for data governance and compliance
    """
    
    def __init__(self):
        self.classifier = SensitiveDataClassifier()
        self.compliance_manager = ComplianceManager()
        self.policy_monitor = GovernancePolicyMonitor()
    
    def classify_sensitive_data(self, structure_name: str, 
                              column_names: List[str]) -> List[DataClassification]:
        """
        Classify sensitive data elements in a structure.
        
        Args:
            structure_name: Name of the structure (table, file, etc.)
            column_names: List of column names to classify
            
        Returns:
            List of data classifications
        """
        return self.classifier.classify_data_structure(structure_name, column_names)
    
    def assess_compliance(self, structure_name: str, column_names: List[str], 
                         ssis_package_description: str = "") -> List[ComplianceCheckResult]:
        """
        Assess compliance of a data processing activity.
        
        Args:
            structure_name: Name of the structure being processed
            column_names: Columns being processed
            ssis_package_description: Description of the SSIS package
            
        Returns:
            List of compliance check results
        """
        classifications = self.classifier.classify_data_structure(structure_name, column_names)
        return self.compliance_manager.check_compliance(classifications, ssis_package_description)
    
    def register_data_access(self, user: str, action: str, 
                           data_elements: List[str], timestamp: datetime = None):
        """
        Register a data access event for monitoring.
        
        Args:
            user: User performing the action
            action: Type of action (read, write, delete, etc.)
            data_elements: List of data elements accessed
            timestamp: When the action occurred
        """
        self.policy_monitor.log_access(user, action, data_elements, timestamp)
    
    def add_governance_policy(self, name: str, definition: str, 
                             enforcement_actions: List[str]):
        """
        Add a data governance policy.
        
        Args:
            name: Name of the policy
            definition: Description of the policy
            enforcement_actions: Actions to take when policy is violated
        """
        self.policy_monitor.add_policy(name, definition, enforcement_actions)
    
    def check_policy_violations(self) -> List[Dict[str, Any]]:
        """
        Check for violations of data governance policies.
        
        Returns:
            List of violations
        """
        return self.policy_monitor.check_policy_violations()
    
    def generate_compliance_report(self, structure_name: str, 
                                 column_names: List[str]) -> str:
        """
        Generate a compliance report for a data structure.
        
        Args:
            structure_name: Name of the structure
            column_names: Columns in the structure
            
        Returns:
            Compliance report as string
        """
        report = []
        report.append(f"Data Governance and Compliance Report for: {structure_name}")
        report.append("=" * 55)
        
        # Get classifications
        classifications = self.classifier.classify_data_structure(structure_name, column_names)
        
        report.append(f"Classified {len(classifications)} data elements:")
        for classification in classifications:
            report.append(f"  - {classification.element_name}: {classification.category.value} "
                         f"(confidence: {classification.confidence:.2f})")
            if classification.regulation_requirements:
                regs = ", ".join([reg.value for reg in classification.regulation_requirements])
                report.append(f"    Compliance: {regs}")
            if classification.sensitive_keywords:
                report.append(f"    Keywords: {', '.join(classification.sensitive_keywords)}")
            report.append("")
        
        # Get applicable rules
        report.append("Applicable Compliance Rules:")
        applicable_rules = self.compliance_manager.get_applicable_rules(classifications)
        for rule in applicable_rules:
            report.append(f"  - {rule.regulation.value}: {rule.rule_name}")
            report.append(f"    {rule.description}")
            report.append("")
        
        # Check for compliance
        compliance_results = self.compliance_manager.check_compliance(classifications)
        report.append(f"Compliance Status Check: {len(compliance_results)} rules checked")
        for result in compliance_results:
            status = "PASS" if result.passed else "FAIL"
            report.append(f"  {status}: {result.rule_name} ({result.severity})")
            report.append(f"    {result.details}")
        
        report.append("")
        
        # Add policy monitor report
        policy_report = self.policy_monitor.generate_policy_report()
        report.append(policy_report)
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Data Governance and Compliance System for SSIS Packages")
    print("=" * 55)
    
    # Initialize the system
    governance_system = DataGovernanceComplianceSystem()
    
    # Example: Classify a customer table
    customer_columns = [
        "CustomerID",
        "FirstName", 
        "LastName",
        "Email",
        "Phone",
        "Address",
        "SSN",
        "CreditCardNumber",
        "AnnualIncome",
        "RegistrationDate",
        "LastLogin"
    ]
    
    print("\nClassifying sensitive data elements in 'Customer' table...")
    classifications = governance_system.classify_sensitive_data("Customer", customer_columns)
    
    for classification in classifications:
        print(f"  {classification.element_name}: {classification.category.value} "
              f"(confidence: {classification.confidence:.2f})")
        if classification.regulation_requirements:
            regs = ", ".join([reg.value for reg in classification.regulation_requirements])
            print(f"    Requires compliance with: {regs}")
    
    # Assess compliance
    print(f"\nAssessing compliance for Customer table processing...")
    compliance_results = governance_system.assess_compliance("Customer", customer_columns)
    print(f"Found {len(compliance_results)} compliance considerations:")
    for result in compliance_results:
        print(f"  - {result.rule_name}: {result.severity}")
    
    # Add some governance policies
    governance_system.add_governance_policy(
        "SSN Access Policy",
        "Access to SSN data requires special authorization",
        ["Log access", "Alert admin", "Require justification"]
    )
    
    # Register some data access events
    governance_system.register_data_access(
        "data_engineer_1",
        "read",
        ["Customer.FirstName", "Customer.LastName", "Customer.Email"],
        datetime.now()
    )
    
    governance_system.register_data_access(
        "analyst_1", 
        "read_authorized",
        ["Customer.AnnualIncome", "Customer.RegistrationDate"],
        datetime.now()
    )
    
    # Register unauthorized access to sensitive data
    governance_system.register_data_access(
        "user_1",
        "read",
        ["Customer.SSN", "Customer.CreditCardNumber"],
        datetime.now()
    )
    
    # Check for violations
    print(f"\nChecking for policy violations...")
    violations = governance_system.check_policy_violations()
    if violations:
        print(f"Found {len(violations)} violations:")
        for violation in violations:
            print(f"  - {violation['details']} ({violation['severity']})")
    else:
        print("No policy violations detected.")
    
    # Generate a full compliance report
    print(f"\nGenerating comprehensive compliance report...")
    report = governance_system.generate_compliance_report("Customer", customer_columns)
    print(report)
    
    print(f"\nData Governance and Compliance system successfully implemented!")
    print("The system can classify sensitive data, assess compliance with regulations,")
    print("and monitor for policy violations.")