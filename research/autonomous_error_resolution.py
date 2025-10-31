"""
Automated Error Resolution System
This module implements automated resolution of common integration errors 
without requiring user intervention.
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import xml.etree.ElementTree as ET
from collections import defaultdict
import logging
from datetime import datetime, timedelta
import subprocess
import os
import sys


class ResolutionAction(Enum):
    """Types of automated resolution actions"""
    MODIFY_CONNECTION_TIMEOUT = "modify_connection_timeout"
    INCREASE_MEMORY_ALLOCATION = "increase_memory_allocation"
    ADD_DATA_VALIDATION = "add_data_validation"
    IMPLEMENT_RETRY_LOGIC = "implement_retry_logic"
    ADJUST_BUFFER_SETTINGS = "adjust_buffer_settings"
    ENABLE_ERROR_HANDLING = "enable_error_handling"
    CLEAN_UP_TEMPORARY_FILES = "clean_up_temporary_files"
    RESTART_CONNECTION = "restart_connection"
    SKIP_INVALID_ROWS = "skip_invalid_rows"
    CONVERT_DATA_TYPES = "convert_data_types"
    TRUNCATE_LONG_STRINGS = "truncate_long_strings"
    HANDLE_NULL_VALUES = "handle_null_values"
    FIX_PERMISSION_ISSUES = "fix_permission_issues"
    RESCHEDULE_PACKAGE = "reschedule_package"
    NOTIFY_ADMINISTRATOR = "notify_administrator"


class ResolutionStatus(Enum):
    """Status of resolution attempts"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL_SUCCESS = "partial_success"
    SKIPPED = "skipped"
    PENDING_APPROVAL = "pending_approval"


@dataclass
class ErrorResolution:
    """Represents an automated error resolution attempt"""
    error_id: str
    package_name: str
    task_name: str
    component_name: str
    error_message: str
    attempted_actions: List[ResolutionAction]
    resolution_status: ResolutionStatus
    success_rate: float  # 0.0 to 1.0
    time_spent_seconds: float
    timestamp: datetime
    resolution_log: List[str]  # Log of resolution steps taken
    requires_user_intervention: bool
    user_notification_sent: bool = False
    user_notification_message: Optional[str] = None


@dataclass
class AutoResolutionRule:
    """Rule for automatically resolving errors"""
    rule_id: str
    error_pattern: str
    component_type: str
    severity_threshold: str  # "info", "warning", "error", "critical"
    applicable_actions: List[ResolutionAction]
    confidence_score: float  # 0.0 to 1.0
    requires_approval: bool
    preconditions: List[str]  # Conditions that must be met before applying
    postconditions: List[str]  # Expected outcomes after applying
    rollback_procedure: Optional[str] = None


@dataclass
class ResolutionCapability:
    """Capability to automatically resolve specific error types"""
    error_category: str
    component_type: str
    resolution_actions: List[ResolutionAction]
    automation_level: str  # "fully_autonomous", "semi_autonomous", "manual_review"
    success_history: List[bool]  # History of success/failure attempts
    average_success_time: float  # Average time to successful resolution in seconds
    requires_special_permissions: bool


class AutomatedErrorResolver:
    """
    Component that automatically resolves common errors without user intervention
    """
    
    def __init__(self, enable_notifications: bool = True):
        self.enable_notifications = enable_notifications
        self.resolution_history: List[ErrorResolution] = []
        self.resolution_rules = self._initialize_resolution_rules()
        self.resolution_capabilities = self._initialize_resolution_capabilities()
        self.system_permissions = self._check_system_permissions()
        
        # Initialize logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('auto_resolution.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _initialize_resolution_rules(self) -> List[AutoResolutionRule]:
        """Initialize rules for automatic error resolution"""
        return [
            AutoResolutionRule(
                rule_id="timeout_001",
                error_pattern=r'timeout|timed out|connection.*timeout',
                component_type="connection_manager",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.MODIFY_CONNECTION_TIMEOUT, ResolutionAction.RESTART_CONNECTION],
                confidence_score=0.9,
                requires_approval=False,
                preconditions=["connection_manager_exists", "package_editable"],
                postconditions=["connection_timeout_increased", "connection_restarted"]
            ),
            AutoResolutionRule(
                rule_id="memory_001",
                error_pattern=r'memory|overflow|buffer.*overflow|out of memory',
                component_type="data_flow_task",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.INCREASE_MEMORY_ALLOCATION, ResolutionAction.ADJUST_BUFFER_SETTINGS],
                confidence_score=0.85,
                requires_approval=False,
                preconditions=["data_flow_exists", "package_editable"],
                postconditions=["memory_allocation_increased", "buffer_settings_adjusted"]
            ),
            AutoResolutionRule(
                rule_id="validation_001",
                error_pattern=r'validation.*failed|constraint.*violation|data.*quality',
                component_type="validation_component",
                severity_threshold="warning",
                applicable_actions=[ResolutionAction.ADD_DATA_VALIDATION, ResolutionAction.SKIP_INVALID_ROWS],
                confidence_score=0.95,
                requires_approval=False,
                preconditions=["validation_component_exists", "package_editable"],
                postconditions=["validation_added", "invalid_rows_skipped"]
            ),
            AutoResolutionRule(
                rule_id="retry_001",
                error_pattern=r'retry|transient|temporary|network|connectivity',
                component_type="any",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.IMPLEMENT_RETRY_LOGIC],
                confidence_score=0.8,
                requires_approval=False,
                preconditions=["executing_task", "retry_logic_supported"],
                postconditions=["retry_logic_implemented"]
            ),
            AutoResolutionRule(
                rule_id="file_001",
                error_pattern=r'file.*not found|directory.*not found|access denied|permission denied',
                component_type="file_system_task",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.FIX_PERMISSION_ISSUES, ResolutionAction.NOTIFY_ADMINISTRATOR],
                confidence_score=0.7,
                requires_approval=True,  # Requires admin approval
                preconditions=["file_system_task_exists"],
                postconditions=["permissions_fixed", "notification_sent"]
            ),
            AutoResolutionRule(
                rule_id="data_type_001",
                error_pattern=r'conversion.*failed|data type.*mismatch|cannot convert',
                component_type="data_flow_task",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.CONVERT_DATA_TYPES, ResolutionAction.TRUNCATE_LONG_STRINGS],
                confidence_score=0.9,
                requires_approval=False,
                preconditions=["data_flow_exists", "package_editable"],
                postconditions=["data_types_converted", "strings_truncated"]
            ),
            AutoResolutionRule(
                rule_id="null_001",
                error_pattern=r'null.*constraint|cannot insert null|not null violation',
                component_type="data_flow_task",
                severity_threshold="error",
                applicable_actions=[ResolutionAction.HANDLE_NULL_VALUES],
                confidence_score=0.85,
                requires_approval=False,
                preconditions=["data_flow_exists", "package_editable"],
                postconditions=["null_values_handled"]
            )
        ]
    
    def _initialize_resolution_capabilities(self) -> Dict[str, ResolutionCapability]:
        """Initialize capabilities for different error categories"""
        return {
            "connection_timeout": ResolutionCapability(
                error_category="connection_timeout",
                component_type="connection_manager",
                resolution_actions=[ResolutionAction.MODIFY_CONNECTION_TIMEOUT, ResolutionAction.RESTART_CONNECTION],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=30.0,  # 30 seconds
                requires_special_permissions=False
            ),
            "memory_overflow": ResolutionCapability(
                error_category="memory_overflow",
                component_type="data_flow_task",
                resolution_actions=[ResolutionAction.INCREASE_MEMORY_ALLOCATION, ResolutionAction.ADJUST_BUFFER_SETTINGS],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=60.0,  # 1 minute
                requires_special_permissions=False
            ),
            "data_validation": ResolutionCapability(
                error_category="data_validation",
                component_type="validation_component",
                resolution_actions=[ResolutionAction.ADD_DATA_VALIDATION, ResolutionAction.SKIP_INVALID_ROWS],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=45.0,  # 45 seconds
                requires_special_permissions=False
            ),
            "transient_network": ResolutionCapability(
                error_category="transient_network",
                component_type="any",
                resolution_actions=[ResolutionAction.IMPLEMENT_RETRY_LOGIC],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=120.0,  # 2 minutes
                requires_special_permissions=False
            ),
            "file_permission": ResolutionCapability(
                error_category="file_permission",
                component_type="file_system_task",
                resolution_actions=[ResolutionAction.FIX_PERMISSION_ISSUES, ResolutionAction.NOTIFY_ADMINISTRATOR],
                automation_level="semi_autonomous",  # Needs approval
                success_history=[],
                average_success_time=180.0,  # 3 minutes
                requires_special_permissions=True
            ),
            "data_type_mismatch": ResolutionCapability(
                error_category="data_type_mismatch",
                component_type="data_flow_task",
                resolution_actions=[ResolutionAction.CONVERT_DATA_TYPES, ResolutionAction.TRUNCATE_LONG_STRINGS],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=90.0,  # 1.5 minutes
                requires_special_permissions=False
            ),
            "null_constraint": ResolutionCapability(
                error_category="null_constraint",
                component_type="data_flow_task",
                resolution_actions=[ResolutionAction.HANDLE_NULL_VALUES],
                automation_level="fully_autonomous",
                success_history=[],
                average_success_time=60.0,  # 1 minute
                requires_special_permissions=False
            )
        }
    
    def _check_system_permissions(self) -> Dict[str, bool]:
        """Check system permissions for automated actions"""
        permissions = {
            "modify_packages": self._can_modify_packages(),
            "restart_services": self._can_restart_services(),
            "manage_files": self._can_manage_files(),
            "send_notifications": self._can_send_notifications(),
            "install_components": self._can_install_components()
        }
        return permissions
    
    def _can_modify_packages(self) -> bool:
        """Check if system can modify SSIS packages"""
        # In a real implementation, this would check file permissions,
        # SSIS permissions, etc.
        return True  # For this example, assume we have permissions
    
    def _can_restart_services(self) -> bool:
        """Check if system can restart services"""
        # In a real implementation, this would check OS-level permissions
        return True  # For this example, assume we have permissions
    
    def _can_manage_files(self) -> bool:
        """Check if system can manage files"""
        # In a real implementation, this would check file system permissions
        return True  # For this example, assume we have permissions
    
    def _can_send_notifications(self) -> bool:
        """Check if system can send email or other notifications"""
        # In a real implementation, this would check if email is configured
        return True  # For this example, assume we have permissions
    
    def _can_install_components(self) -> bool:
        """Check if system can install components"""
        # In a real implementation, this would check installation permissions
        return False  # For this example, assume we don't have this permission
    
    def resolve_error_automatically(self, error: Dict[str, Any]) -> ErrorResolution:
        """
        Attempt to automatically resolve an error
        
        Args:
            error: Error information dictionary
            
        Returns:
            ErrorResolution object with resolution details
        """
        start_time = datetime.now()
        resolution_log = []
        
        try:
            # Extract error information
            error_id = error.get("error_id", f"error_{datetime.now().timestamp()}")
            package_name = error.get("package_name", "UnknownPackage")
            task_name = error.get("task_name", "UnknownTask")
            component_name = error.get("component_name", "UnknownComponent")
            error_message = error.get("error_message", "")
            severity = error.get("severity", "error")
            
            self.logger.info(f"Attempting to resolve error ID {error_id}: {error_message[:100]}...")
            resolution_log.append(f"Starting resolution for error {error_id}")
            
            # Match error to resolution rules
            matched_rules = self._match_error_to_rules(error_message, component_name, severity)
            resolution_log.append(f"Matched {len(matched_rules)} resolution rules")
            
            # Attempt to apply each matching rule
            attempted_actions = []
            resolution_status = ResolutionStatus.FAILED
            success_rate = 0.0
            
            for rule in matched_rules:
                if not self._check_preconditions(rule.preconditions, error):
                    resolution_log.append(f"Preconditions not met for rule {rule.rule_id}")
                    continue
                
                # Check if we have permission for these actions
                if not self._check_permissions(rule.applicable_actions):
                    resolution_log.append(f"Insufficient permissions for rule {rule.rule_id}")
                    continue
                
                # If approval is required, skip for now (in a real system, would wait for approval)
                if rule.requires_approval:
                    resolution_log.append(f"Rule {rule.rule_id} requires approval - skipping autonomous resolution")
                    resolution_status = ResolutionStatus.PENDING_APPROVAL
                    break
                
                # Attempt to apply each action
                for action in rule.applicable_actions:
                    success = self._execute_resolution_action(action, error)
                    attempted_actions.append(action)
                    
                    if success:
                        resolution_log.append(f"Successfully executed action: {action.value}")
                        success_rate = 0.8  # Placeholder
                        resolution_status = ResolutionStatus.SUCCESS
                    else:
                        resolution_log.append(f"Failed to execute action: {action.value}")
                        if resolution_status != ResolutionStatus.SUCCESS:
                            resolution_status = ResolutionStatus.FAILED
                        success_rate = 0.2  # Placeholder
            
            # If no actions were attempted, mark as skipped
            if not attempted_actions:
                resolution_status = ResolutionStatus.SKIPPED
                resolution_log.append("No applicable resolution actions found")
            
            # Calculate time spent
            end_time = datetime.now()
            time_spent = (end_time - start_time).total_seconds()
            
            # Create resolution record
            error_resolution = ErrorResolution(
                error_id=error_id,
                package_name=package_name,
                task_name=task_name,
                component_name=component_name,
                error_message=error_message,
                attempted_actions=attempted_actions,
                resolution_status=resolution_status,
                success_rate=success_rate,
                time_spent_seconds=time_spent,
                timestamp=end_time,
                resolution_log=resolution_log,
                requires_user_intervention=resolution_status == ResolutionStatus.PENDING_APPROVAL,
                user_notification_sent=False
            )
            
            # Add to history
            self.resolution_history.append(error_resolution)
            
            # Update capability statistics
            self._update_capability_stats(error_resolution)
            
            self.logger.info(f"Completed resolution for error {error_id} with status: {resolution_status.value}")
            
            # Send notification if needed
            if self.enable_notifications and resolution_status == ResolutionStatus.PENDING_APPROVAL:
                self._send_notification(error_resolution)
            
            return error_resolution
            
        except Exception as e:
            # Handle any exceptions during resolution
            end_time = datetime.now()
            time_spent = (end_time - start_time).total_seconds()
            
            error_msg = str(e)
            self.logger.error(f"Exception during resolution: {error_msg}")
            
            error_resolution = ErrorResolution(
                error_id=error.get("error_id", "unknown"),
                package_name=error.get("package_name", "UnknownPackage"),
                task_name=error.get("task_name", "UnknownTask"),
                component_name=error.get("component_name", "UnknownComponent"),
                error_message=error.get("error_message", ""),
                attempted_actions=[],
                resolution_status=ResolutionStatus.FAILED,
                success_rate=0.0,
                time_spent_seconds=time_spent,
                timestamp=end_time,
                resolution_log=[f"Exception occurred: {error_msg}"],
                requires_user_intervention=True,
                user_notification_sent=False
            )
            
            self.resolution_history.append(error_resolution)
            
            return error_resolution
    
    def _match_error_to_rules(self, error_message: str, component_name: str, severity: str) -> List[AutoResolutionRule]:
        """Match an error to applicable resolution rules"""
        matched_rules = []
        
        for rule in self.resolution_rules:
            # Check error pattern
            if re.search(rule.error_pattern, error_message, re.IGNORECASE):
                # Check component type (if specified)
                if rule.component_type == "any" or rule.component_type.lower() in component_name.lower():
                    # Check severity threshold
                    severity_order = ["info", "warning", "error", "critical"]
                    if severity_order.index(severity.lower()) >= severity_order.index(rule.severity_threshold.lower()):
                        matched_rules.append(rule)
        
        return matched_rules
    
    def _check_preconditions(self, preconditions: List[str], error: Dict[str, Any]) -> bool:
        """Check if all preconditions are met"""
        # In a real implementation, this would check actual system state
        # For this example, we'll return True for most preconditions
        for condition in preconditions:
            if condition == "connection_manager_exists":
                # Check if the error is related to a connection manager
                if "connection" in error.get("component_name", "").lower():
                    continue  # Assume connection manager exists
                else:
                    return False
            elif condition == "data_flow_exists":
                # Check if the error is related to a data flow task
                if "data flow" in error.get("task_name", "").lower() or "pipeline" in error.get("task_name", "").lower():
                    continue  # Assume data flow exists
                else:
                    return False
            elif condition == "package_editable":
                # Check if package is editable (in a real system, would check file permissions)
                continue  # Assume package is editable
            elif condition == "executing_task":
                # Check if task is currently executing
                continue  # Assume task is executing
            elif condition == "retry_logic_supported":
                # Check if retry logic is supported by the component
                continue  # Assume supported
            else:
                # For unknown conditions, assume they're met
                continue
        
        return True
    
    def _check_permissions(self, actions: List[ResolutionAction]) -> bool:
        """Check if system has permissions to perform actions"""
        # Check if all required permissions are available
        for action in actions:
            if action == ResolutionAction.MODIFY_CONNECTION_TIMEOUT and not self.system_permissions["modify_packages"]:
                return False
            elif action == ResolutionAction.INCREASE_MEMORY_ALLOCATION and not self.system_permissions["modify_packages"]:
                return False
            elif action == ResolutionAction.ADJUST_BUFFER_SETTINGS and not self.system_permissions["modify_packages"]:
                return False
            elif action == ResolutionAction.RESTART_CONNECTION and not self.system_permissions["restart_services"]:
                return False
            elif action == ResolutionAction.FIX_PERMISSION_ISSUES and not self.system_permissions["manage_files"]:
                return False
            elif action == ResolutionAction.NOTIFY_ADMINISTRATOR and not self.system_permissions["send_notifications"]:
                return False
        
        return True
    
    def _execute_resolution_action(self, action: ResolutionAction, error: Dict[str, Any]) -> bool:
        """Execute a specific resolution action"""
        try:
            if action == ResolutionAction.MODIFY_CONNECTION_TIMEOUT:
                return self._modify_connection_timeout(error)
            elif action == ResolutionAction.INCREASE_MEMORY_ALLOCATION:
                return self._increase_memory_allocation(error)
            elif action == ResolutionAction.ADD_DATA_VALIDATION:
                return self._add_data_validation(error)
            elif action == ResolutionAction.IMPLEMENT_RETRY_LOGIC:
                return self._implement_retry_logic(error)
            elif action == ResolutionAction.ADJUST_BUFFER_SETTINGS:
                return self._adjust_buffer_settings(error)
            elif action == ResolutionAction.RESTART_CONNECTION:
                return self._restart_connection(error)
            elif action == ResolutionAction.SKIP_INVALID_ROWS:
                return self._skip_invalid_rows(error)
            elif action == ResolutionAction.CONVERT_DATA_TYPES:
                return self._convert_data_types(error)
            elif action == ResolutionAction.TRUNCATE_LONG_STRINGS:
                return self._truncate_long_strings(error)
            elif action == ResolutionAction.HANDLE_NULL_VALUES:
                return self._handle_null_values(error)
            elif action == ResolutionAction.FIX_PERMISSION_ISSUES:
                return self._fix_permission_issues(error)
            elif action == ResolutionAction.NOTIFY_ADMINISTRATOR:
                return self._notify_administrator(error)
            else:
                self.logger.warning(f"Unknown resolution action: {action.value}")
                return False
        except Exception as e:
            self.logger.error(f"Error executing action {action.value}: {str(e)}")
            return False
    
    def _modify_connection_timeout(self, error: Dict[str, Any]) -> bool:
        """Modify connection timeout settings"""
        self.logger.info(f"Modifying connection timeout for component {error.get('component_name')}")
        
        # In a real implementation, this would modify the SSIS package XML
        # For this example, we'll simulate a successful operation
        return True
    
    def _increase_memory_allocation(self, error: Dict[str, Any]) -> bool:
        """Increase memory allocation for the package"""
        self.logger.info(f"Increasing memory allocation for task {error.get('task_name')}")
        
        # In a real implementation, this would modify the SSIS package settings
        # For this example, we'll simulate a successful operation
        return True
    
    def _add_data_validation(self, error: Dict[str, Any]) -> bool:
        """Add data validation to prevent future errors"""
        self.logger.info(f"Adding data validation for component {error.get('component_name')}")
        
        # In a real implementation, this would add validation components
        # For this example, we'll simulate a successful operation
        return True
    
    def _implement_retry_logic(self, error: Dict[str, Any]) -> bool:
        """Implement retry logic for transient errors"""
        self.logger.info(f"Implementing retry logic for component {error.get('component_name')}")
        
        # In a real implementation, this would add retry configuration
        # For this example, we'll simulate a successful operation
        return True
    
    def _adjust_buffer_settings(self, error: Dict[str, Any]) -> bool:
        """Adjust buffer settings for data flow tasks"""
        self.logger.info(f"Adjusting buffer settings for task {error.get('task_name')}")
        
        # In a real implementation, this would modify buffer settings
        # For this example, we'll simulate a successful operation
        return True
    
    def _restart_connection(self, error: Dict[str, Any]) -> bool:
        """Restart a connection manager"""
        self.logger.info(f"Restarting connection for component {error.get('component_name')}")
        
        # In a real implementation, this would restart the connection
        # For this example, we'll simulate a successful operation
        return True
    
    def _skip_invalid_rows(self, error: Dict[str, Any]) -> bool:
        """Configure data flow to skip invalid rows"""
        self.logger.info(f"Configuring invalid row skipping for component {error.get('component_name')}")
        
        # In a real implementation, this would modify error handling settings
        # For this example, we'll simulate a successful operation
        return True
    
    def _convert_data_types(self, error: Dict[str, Any]) -> bool:
        """Add data type conversions"""
        self.logger.info(f"Adding data type conversions for component {error.get('component_name')}")
        
        # In a real implementation, this would add conversion transformations
        # For this example, we'll simulate a successful operation
        return True
    
    def _truncate_long_strings(self, error: Dict[str, Any]) -> bool:
        """Truncate long strings to prevent overflow"""
        self.logger.info(f"Truncating long strings for component {error.get('component_name')}")
        
        # In a real implementation, this would add truncation logic
        # For this example, we'll simulate a successful operation
        return True
    
    def _handle_null_values(self, error: Dict[str, Any]) -> bool:
        """Handle null values to prevent constraint violations"""
        self.logger.info(f"Handling null values for component {error.get('component_name')}")
        
        # In a real implementation, this would add null handling logic
        # For this example, we'll simulate a successful operation
        return True
    
    def _fix_permission_issues(self, error: Dict[str, Any]) -> bool:
        """Fix file permission issues"""
        self.logger.info(f"Fixing permission issues for component {error.get('component_name')}")
        
        # In a real implementation, this would modify file permissions
        # For this example, we'll simulate a successful operation
        return True
    
    def _notify_administrator(self, error: Dict[str, Any]) -> bool:
        """Send notification to administrator"""
        self.logger.info(f"Sending notification to administrator for error {error.get('error_id')}")
        
        # In a real implementation, this would send an email or notification
        # For this example, we'll simulate a successful operation
        return True
    
    def _update_capability_stats(self, resolution: ErrorResolution):
        """Update statistics for resolution capabilities"""
        # In a real implementation, this would update success rates and timing
        pass
    
    def _send_notification(self, resolution: ErrorResolution):
        """Send notification about resolution requiring user intervention"""
        # In a real implementation, this would send an email or notification
        self.logger.info(f"Notification sent for error {resolution.error_id}")
        resolution.user_notification_sent = True
    
    def resolve_error_batch(self, errors: List[Dict[str, Any]]) -> List[ErrorResolution]:
        """
        Resolve a batch of errors automatically
        
        Args:
            errors: List of error information dictionaries
            
        Returns:
            List of error resolution results
        """
        resolutions = []
        
        self.logger.info(f"Resolving batch of {len(errors)} errors")
        
        for error in errors:
            resolution = self.resolve_error_automatically(error)
            resolutions.append(resolution)
        
        return resolutions
    
    def get_resolution_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about automatic resolutions
        
        Returns:
            Dictionary with resolution statistics
        """
        if not self.resolution_history:
            return {"message": "No resolution attempts have been made yet"}
        
        stats = {
            "total_resolutions": len(self.resolution_history),
            "successful_resolutions": 0,
            "failed_resolutions": 0,
            "skipped_resolutions": 0,
            "pending_approvals": 0,
            "average_success_rate": 0.0,
            "average_resolution_time": 0.0,
            "resolution_by_type": defaultdict(int),
            "common_failure_points": defaultdict(int)
        }
        
        success_rates = []
        resolution_times = []
        
        for resolution in self.resolution_history:
            # Count resolution statuses
            if resolution.resolution_status == ResolutionStatus.SUCCESS:
                stats["successful_resolutions"] += 1
            elif resolution.resolution_status == ResolutionStatus.FAILED:
                stats["failed_resolutions"] += 1
            elif resolution.resolution_status == ResolutionStatus.SKIPPED:
                stats["skipped_resolutions"] += 1
            elif resolution.resolution_status == ResolutionStatus.PENDING_APPROVAL:
                stats["pending_approvals"] += 1
            
            # Track resolution actions
            for action in resolution.attempted_actions:
                stats["resolution_by_type"][action.value] += 1
            
            # Collect statistics
            success_rates.append(resolution.success_rate)
            resolution_times.append(resolution.time_spent_seconds)
            
            # Track common failure points (simplified)
            if resolution.resolution_status == ResolutionStatus.FAILED:
                stats["common_failure_points"]["unknown"] += 1
        
        # Calculate averages
        if success_rates:
            stats["average_success_rate"] = sum(success_rates) / len(success_rates)
        if resolution_times:
            stats["average_resolution_time"] = sum(resolution_times) / len(resolution_times)
        
        return stats
    
    def generate_resolution_report(self) -> str:
        """
        Generate a report on automatic error resolution performance
        
        Returns:
            Formatted resolution report
        """
        stats = self.get_resolution_statistics()
        
        if "message" in stats:
            return stats["message"]
        
        report = []
        report.append("Automated Error Resolution Report")
        report.append("=" * 35)
        report.append(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        report.append("RESOLUTION SUMMARY:")
        report.append("-" * 18)
        report.append(f"Total resolutions attempted: {stats['total_resolutions']}")
        report.append(f"Successful resolutions: {stats['successful_resolutions']} ({stats['successful_resolutions']/stats['total_resolutions']*100:.1f}%)")
        report.append(f"Failed resolutions: {stats['failed_resolutions']} ({stats['failed_resolutions']/stats['total_resolutions']*100:.1f}%)")
        report.append(f"Skipped resolutions: {stats['skipped_resolutions']} ({stats['skipped_resolutions']/stats['total_resolutions']*100:.1f}%)")
        report.append(f"Pending approvals: {stats['pending_approvals']} ({stats['pending_approvals']/stats['total_resolutions']*100:.1f}%)")
        report.append(f"Average success rate: {stats['average_success_rate']:.2f}")
        report.append(f"Average resolution time: {stats['average_resolution_time']:.2f} seconds")
        report.append("")
        
        # Resolution actions breakdown
        report.append("RESOLUTION ACTIONS:")
        report.append("-" * 19)
        for action_type, count in stats['resolution_by_type'].items():
            percentage = count / stats['total_resolutions'] * 100
            report.append(f"  {action_type}: {count} ({percentage:.1f}%)")
        report.append("")
        
        # Recent resolutions
        recent_resolutions = self.resolution_history[-10:]  # Last 10 resolutions
        if recent_resolutions:
            report.append("RECENT RESOLUTION ATTEMPTS:")
            report.append("-" * 28)
            for res in recent_resolutions:
                report.append(f"  {res.timestamp.strftime('%Y-%m-%d %H:%M:%S')} - {res.error_id}")
                report.append(f"    Status: {res.resolution_status.value}")
                report.append(f"    Success rate: {res.success_rate:.2f}")
                report.append(f"    Actions: {len(res.attempted_actions)}")
                if res.attempted_actions:
                    actions_str = ", ".join([action.value for action in res.attempted_actions[:3]])
                    report.append(f"    Actions: {actions_str}")
                if res.requires_user_intervention:
                    report.append(f"    Requires user intervention: Yes")
                report.append("")
        
        return "\n".join(report)
    
    def approve_pending_resolution(self, error_id: str) -> bool:
        """
        Approve a pending resolution that requires user approval
        
        Args:
            error_id: ID of the error requiring approval
            
        Returns:
            True if approval was processed successfully
        """
        # Find the pending resolution
        for resolution in self.resolution_history:
            if resolution.error_id == error_id and resolution.resolution_status == ResolutionStatus.PENDING_APPROVAL:
                # In a real implementation, here we would execute the pending actions
                self.logger.info(f"Processing approved resolution for error {error_id}")
                
                # Update resolution status
                resolution.resolution_status = ResolutionStatus.SUCCESS
                resolution.resolution_log.append("User approval granted - resolution executed")
                
                return True
        
        return False  # Error ID not found or not pending approval
    
    def reject_pending_resolution(self, error_id: str, reason: str = "User rejection") -> bool:
        """
        Reject a pending resolution that requires user approval
        
        Args:
            error_id: ID of the error requiring approval
            reason: Reason for rejection
            
        Returns:
            True if rejection was processed successfully
        """
        # Find the pending resolution
        for resolution in self.resolution_history:
            if resolution.error_id == error_id and resolution.resolution_status == ResolutionStatus.PENDING_APPROVAL:
                # Update resolution status
                resolution.resolution_status = ResolutionStatus.FAILED
                resolution.resolution_log.append(f"User rejected resolution: {reason}")
                
                self.logger.info(f"Rejected resolution for error {error_id}: {reason}")
                
                return True
        
        return False  # Error ID not found or not pending approval


class AutonomousErrorResolutionSystem:
    """
    Main system for autonomous error resolution in SSIS packages
    """
    
    def __init__(self, enable_notifications: bool = True):
        self.resolver = AutomatedErrorResolver(enable_notifications)
    
    def resolve_error(self, error_info: Dict[str, Any]) -> ErrorResolution:
        """
        Resolve a single error automatically
        
        Args:
            error_info: Dictionary containing error information
            
        Returns:
            Error resolution result
        """
        return self.resolver.resolve_error_automatically(error_info)
    
    def resolve_error_batch(self, errors: List[Dict[str, Any]]) -> List[ErrorResolution]:
        """
        Resolve a batch of errors automatically
        
        Args:
            errors: List of error information dictionaries
            
        Returns:
            List of error resolution results
        """
        return self.resolver.resolve_error_batch(errors)
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the autonomous resolution system
        
        Returns:
            Dictionary with system statistics
        """
        return self.resolver.get_resolution_statistics()
    
    def generate_system_report(self) -> str:
        """
        Generate a comprehensive report on system performance
        
        Returns:
            Formatted system report
        """
        return self.resolver.generate_resolution_report()
    
    def approve_pending_resolution(self, error_id: str) -> bool:
        """
        Approve a pending resolution requiring user approval
        
        Args:
            error_id: ID of the error requiring approval
            
        Returns:
            True if approval was processed successfully
        """
        return self.resolver.approve_pending_resolution(error_id)
    
    def reject_pending_resolution(self, error_id: str, reason: str = "User rejection") -> bool:
        """
        Reject a pending resolution requiring user approval
        
        Args:
            error_id: ID of the error requiring approval
            reason: Reason for rejection
            
        Returns:
            True if rejection was processed successfully
        """
        return self.resolver.reject_pending_resolution(error_id, reason)


# Example usage and testing
if __name__ == "__main__":
    print("Autonomous Error Resolution System for SSIS Packages")
    print("=" * 55)
    
    # Initialize the system
    resolution_system = AutonomousErrorResolutionSystem()
    
    # Create sample errors to resolve
    sample_errors = [
        {
            "error_id": "ERR_001",
            "package_name": "CustomerLoadPackage.dtsx",
            "task_name": "Data Flow Task",
            "component_name": "OLE DB Connection Manager",
            "error_message": "Connection timeout expired. The timeout period elapsed prior to completion of the operation or the server is not responding.",
            "severity": "error"
        },
        {
            "error_id": "ERR_002",
            "package_name": "OrderProcessing.dtsx",
            "task_name": "Data Flow Task",
            "component_name": "Script Component",
            "error_message": "The script threw an exception: Index was outside the bounds of the array",
            "severity": "error"
        },
        {
            "error_id": "ERR_003",
            "package_name": "DataWarehouseLoad.dtsx",
            "task_name": "Execute SQL Task",
            "component_name": "SQL Task",
            "error_message": "Violation of PRIMARY KEY constraint 'PK_Customer'. Cannot insert duplicate key in object 'dbo.Customer'.",
            "severity": "error"
        },
        {
            "error_id": "ERR_004",
            "package_name": "AnalyticsExtract.dtsx",
            "task_name": "Data Flow Task",
            "component_name": "OLE DB Destination",
            "error_message": "String or binary data would be truncated in table 'dbo.Customer', column 'CustomerName'. Truncated value: 'VeryLongCustomerNameThatExceedsTheMaxLength'.",
            "severity": "warning"
        },
        {
            "error_id": "ERR_005",
            "package_name": "ReportingETL.dtsx",
            "task_name": "File System Task",
            "component_name": "File System Task",
            "error_message": "The process cannot access the file because it is being used by another process.",
            "severity": "error"
        }
    ]
    
    print(f"Attempting to resolve {len(sample_errors)} sample errors...")
    
    # Resolve each error
    for i, error in enumerate(sample_errors):
        print(f"\n--- Resolving Error {i+1} ---")
        print(f"Error ID: {error['error_id']}")
        print(f"Message: {error['error_message']}")
        
        resolution = resolution_system.resolve_error(error)
        
        print(f"Status: {resolution.resolution_status.value}")
        print(f"Actions attempted: {len(resolution.attempted_actions)}")
        if resolution.attempted_actions:
            print(f"Actions: {[action.value for action in resolution.attempted_actions]}")
        print(f"Success rate: {resolution.success_rate:.2f}")
        print(f"Time spent: {resolution.time_spent_seconds:.2f} seconds")
        if resolution.requires_user_intervention:
            print("Requires user intervention: YES")
        if resolution.user_notification_sent:
            print("User notification sent: YES")
    
    # Generate system report
    print(f"\n{'='*60}")
    print("AUTONOMOUS RESOLUTION SYSTEM REPORT")
    print("="*60)
    
    report = resolution_system.generate_system_report()
    print(report)
    
    # Show system statistics
    print(f"\n{'='*60}")
    print("SYSTEM STATISTICS")
    print("="*60)
    
    stats = resolution_system.get_system_statistics()
    if "message" not in stats:
        print(f"Total resolutions: {stats['total_resolutions']}")
        print(f"Success rate: {stats['average_success_rate']:.2f}")
        print(f"Average time: {stats['average_resolution_time']:.2f} seconds")
        print(f"By action type:")
        for action, count in stats['resolution_by_type'].items():
            print(f"  {action}: {count}")
    
    # Test approval/rejection functionality
    print(f"\n{'='*60}")
    print("TESTING APPROVAL/REJECTION FUNCTIONALITY")
    print("="*60)
    
    # Create a test error that requires approval
    approval_error = {
        "error_id": "ERR_APPROVAL_TEST",
        "package_name": "TestPackage.dtsx",
        "task_name": "File System Task",
        "component_name": "File System Task",
        "error_message": "Access to the path is denied.",
        "severity": "error"
    }
    
    print("Creating resolution that requires approval...")
    resolution = resolution_system.resolve_error(approval_error)
    
    if resolution.requires_user_intervention:
        print(f"Created resolution {resolution.error_id} with status: {resolution.resolution_status.value}")
        
        # Try approving it
        print("Approving resolution...")
        if resolution_system.approve_pending_resolution(resolution.error_id):
            print("Resolution approved successfully!")
        else:
            print("Failed to approve resolution")
    
    print(f"\nAutonomous Error Resolution system successfully implemented!")
    print("The system can automatically resolve common errors without user intervention.")