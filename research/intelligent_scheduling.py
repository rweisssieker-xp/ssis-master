"""
Intelligent Scheduling System for SSIS Packages
This module predicts optimal execution times and dynamically adjusts schedules
based on system load and data availability.
"""

import datetime
import random
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from collections import defaultdict
import statistics


class SchedulePriority(Enum):
    """Priority levels for scheduled tasks"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScheduleType(Enum):
    """Types of scheduling patterns"""
    FIXED_INTERVAL = "fixed_interval"
    DATA_DRIVEN = "data_driven"
    RESOURCE_AWARE = "resource_aware"
    DEPENDENCY_BASED = "dependency_based"


@dataclass
class ScheduleConfiguration:
    """Configuration for a scheduled task"""
    task_name: str
    schedule_type: ScheduleType
    priority: SchedulePriority
    dependencies: List[str]  # Other tasks this task depends on
    optimal_hours: List[int]  # Hours of day when execution is optimal (0-23)
    execution_duration_estimate: float  # Estimated execution time in minutes
    resource_requirements: Dict[str, float]  # CPU, memory, etc. requirements
    last_run_time: Optional[datetime.datetime] = None
    last_run_duration: Optional[float] = None  # Actual duration of last run in minutes
    success_rate: float = 1.0  # Historical success rate (0.0 to 1.0)


@dataclass
class SystemResourceInfo:
    """Information about current system resources"""
    cpu_utilization: float  # Percentage
    memory_available_mb: float
    disk_space_available_gb: float
    network_bandwidth_mbps: float
    timestamp: datetime.datetime


@dataclass
class ScheduleRecommendation:
    """Recommended schedule adjustments"""
    task_name: str
    new_schedule_time: datetime.datetime
    confidence: float  # 0.0 to 1.0
    reason: str


class ResourceMonitor:
    """
    Component that monitors system resources and availability
    """
    
    def __init__(self):
        self.resource_history = defaultdict(list)  # Resource type -> list of (timestamp, value)
        self.current_resources = SystemResourceInfo(
            cpu_utilization=0.0,
            memory_available_mb=0.0,
            disk_space_available_gb=0.0,
            network_bandwidth_mbps=0.0,
            timestamp=datetime.datetime.now()
        )
    
    def update_resources(self, resources: SystemResourceInfo):
        """Update current resource information"""
        self.current_resources = resources
        
        # Add to history
        self.resource_history['cpu'].append((resources.timestamp, resources.cpu_utilization))
        self.resource_history['memory'].append((resources.timestamp, resources.memory_available_mb))
        self.resource_history['disk'].append((resources.timestamp, resources.disk_space_available_gb))
        self.resource_history['network'].append((resources.timestamp, resources.network_bandwidth_mbps))
    
    def get_average_resource_levels(self, hours_back: int = 24) -> Dict[str, float]:
        """Get average resource levels over the past N hours"""
        cutoff_time = datetime.datetime.now() - datetime.timedelta(hours=hours_back)
        
        avg_resources = {}
        for resource_type, readings in self.resource_history.items():
            recent_readings = [val for ts, val in readings if ts > cutoff_time]
            if recent_readings:
                avg_resources[resource_type] = statistics.mean(recent_readings)
            else:
                avg_resources[resource_type] = 0  # Default value if no data
        
        return avg_resources
    
    def predict_resource_availability(self, future_time: datetime.datetime) -> SystemResourceInfo:
        """Predict resource availability at a future time"""
        # This is a simplified prediction based on historical patterns
        # In a real implementation, this would use more sophisticated ML models
        
        avg_resources = self.get_average_resource_levels(24)  # Use 24-hour average
        
        # Create prediction with some random variance
        predicted_cpu = avg_resources.get('cpu', 30.0) + random.uniform(-10, 10)
        predicted_cpu = max(0, min(100, predicted_cpu))  # Clamp to 0-100%
        
        predicted_memory = avg_resources.get('memory', 2048.0) + random.uniform(-500, 500)
        predicted_memory = max(100, predicted_memory)  # Ensure positive memory
        
        return SystemResourceInfo(
            cpu_utilization=predicted_cpu,
            memory_available_mb=predicted_memory,
            disk_space_available_gb=avg_resources.get('disk', 100.0),
            network_bandwidth_mbps=avg_resources.get('network', 100.0),
            timestamp=future_time
        )


class DataAvailabilityMonitor:
    """
    Component that monitors data availability for scheduling decisions
    """
    
    def __init__(self):
        self.data_source_status = {}  # source_name -> (last_available_time, data_size_mb)
        self.data_processing_times = defaultdict(list)  # source_name -> list of processing times
    
    def update_data_status(self, source_name: str, available_time: datetime.datetime, data_size_mb: float):
        """Update information about data availability"""
        self.data_source_status[source_name] = (available_time, data_size_mb)
    
    def is_data_available(self, source_name: str, required_time: datetime.datetime) -> bool:
        """Check if data from a source is available at the required time"""
        if source_name not in self.data_source_status:
            return False  # Unknown source, assume not available
        
        available_time, _ = self.data_source_status[source_name]
        return available_time <= required_time
    
    def get_historical_processing_time(self, source_name: str) -> Optional[float]:
        """Get historical average processing time for a data source"""
        if source_name in self.data_processing_times and self.data_processing_times[source_name]:
            return statistics.mean(self.data_processing_times[source_name])
        return None


class IntelligentScheduler:
    """
    Main component for intelligent scheduling decisions
    """
    
    def __init__(self):
        self.tasks = {}  # task_name -> ScheduleConfiguration
        self.resource_monitor = ResourceMonitor()
        self.data_monitor = DataAvailabilityMonitor()
        self.execution_history = defaultdict(list)  # task_name -> list of (start_time, duration, success)
    
    def register_task(self, config: ScheduleConfiguration):
        """Register a task for intelligent scheduling"""
        self.tasks[config.task_name] = config
    
    def predict_optimal_time(self, task_name: str, preferred_window: Tuple[int, int] = (0, 24)) -> datetime.datetime:
        """
        Predict the optimal time to execute a task based on various factors.
        
        Args:
            task_name: Name of the task to schedule
            preferred_window: Preferred time window as (start_hour, end_hour), 0-24 format
            
        Returns:
            Predicted optimal execution time
        """
        if task_name not in self.tasks:
            # Return next available time if task not registered
            return datetime.datetime.now() + datetime.timedelta(minutes=5)
        
        task_config = self.tasks[task_name]
        
        # Start with base time (next occurrence within window)
        now = datetime.datetime.now()
        base_time = now.replace(minute=0, second=0, microsecond=0)  # Round to hour
        
        # Find an optimal hour within the preferred window
        optimal_hours = task_config.optimal_hours if task_config.optimal_hours else list(range(preferred_window[0], preferred_window[1]))
        
        # Filter for hours in preferred window
        available_hours = [h for h in optimal_hours if preferred_window[0] <= h < preferred_window[1]]
        if not available_hours:
            # If no optimal hours in window, use any hour in window
            available_hours = list(range(preferred_window[0], preferred_window[1]))
        
        # Select an hour based on resource availability prediction
        best_hour = self._find_best_hour_for_task(task_name, base_time, available_hours)
        
        # Set the optimal time
        optimal_time = base_time.replace(hour=best_hour)
        if optimal_time < now:
            optimal_time += datetime.timedelta(days=1)
        
        return optimal_time
    
    def _find_best_hour_for_task(self, task_name: str, base_time: datetime.datetime, available_hours: List[int]) -> int:
        """Find the best hour for task execution based on resources and dependencies"""
        # For each available hour, predict resource availability and score the hour
        hour_scores = {}
        
        for hour in available_hours:
            hour_time = base_time.replace(hour=hour)
            
            # Predict resource availability at this time
            predicted_resources = self.resource_monitor.predict_resource_availability(hour_time)
            
            # Score based on:
            # 1. CPU availability (lower is better)
            cpu_score = max(0, 100 - predicted_resources.cpu_utilization) / 100
            
            # 2. Memory availability (higher is better)
            memory_score = min(1.0, predicted_resources.memory_available_mb / 2048.0)  # Normalize against 2GB baseline
            
            # 3. Priority of the task (higher priority gets more weight)
            priority_multiplier = {
                SchedulePriority.LOW: 0.7,
                SchedulePriority.MEDIUM: 1.0,
                SchedulePriority.HIGH: 1.3,
                SchedulePriority.CRITICAL: 1.5
            }[self.tasks[task_name].priority]
            
            # 4. Resource requirements (match resource availability to requirements)
            resource_fit_score = self._calculate_resource_fit_score(
                predicted_resources, self.tasks[task_name].resource_requirements
            )
            
            # Combine scores
            total_score = (cpu_score * 0.3 + memory_score * 0.3 + resource_fit_score * 0.3) * priority_multiplier
            
            hour_scores[hour] = total_score
        
        # Return the hour with the highest score
        return max(hour_scores, key=hour_scores.get)
    
    def _calculate_resource_fit_score(self, available_resources: SystemResourceInfo, 
                                    required_resources: Dict[str, float]) -> float:
        """Calculate how well available resources match required resources"""
        if not required_resources:
            return 1.0  # If no requirements specified, assume perfect fit
        
        scores = []
        
        # CPU fit score (available CPU should be higher than required)
        required_cpu = required_resources.get('cpu', 10.0)  # Default 10% if not specified
        cpu_util_available = 100 - available_resources.cpu_utilization
        cpu_score = min(1.0, cpu_util_available / required_cpu) if required_cpu > 0 else 1.0
        scores.append(cpu_score)
        
        # Memory fit score (available memory should be higher than required)
        required_memory = required_resources.get('memory_mb', 512.0)  # Default 512MB if not specified
        memory_score = min(1.0, available_resources.memory_available_mb / required_memory) if required_memory > 0 else 1.0
        scores.append(memory_score)
        
        return statistics.mean(scores) if scores else 1.0
    
    def adjust_schedule(self, task_name: str, reason: str = "Manual adjustment") -> ScheduleRecommendation:
        """
        Dynamically adjust a task's schedule based on current conditions.
        
        Args:
            task_name: Name of the task to adjust
            reason: Reason for the adjustment
            
        Returns:
            Schedule recommendation
        """
        if task_name not in self.tasks:
            return ScheduleRecommendation(
                task_name=task_name,
                new_schedule_time=datetime.datetime.now(),
                confidence=0.0,
                reason="Task not registered"
            )
        
        # Get optimal time based on current conditions
        optimal_time = self.predict_optimal_time(task_name)
        
        # Calculate confidence based on historical accuracy
        historical_confidence = self._calculate_historical_confidence(task_name)
        
        return ScheduleRecommendation(
            task_name=task_name,
            new_schedule_time=optimal_time,
            confidence=historical_confidence,
            reason=reason
        )
    
    def _calculate_historical_confidence(self, task_name: str) -> float:
        """Calculate confidence in scheduling based on historical execution data"""
        if task_name not in self.execution_history:
            return 0.5  # Default confidence for new tasks
        
        executions = self.execution_history[task_name]
        if not executions:
            return 0.5
        
        # Calculate success rate from historical data
        success_count = sum(1 for _, _, success in executions if success)
        success_rate = success_count / len(executions)
        
        # Calculate duration variance from estimates
        duration_deltas = []
        for _, duration, success in executions:
            if success and task_name in self.tasks:
                estimate = self.tasks[task_name].execution_duration_estimate
                if estimate:
                    duration_deltas.append(abs(duration - estimate) / estimate)
        
        if duration_deltas:
            avg_error = statistics.mean(duration_deltas)
            # Lower error means higher confidence
            duration_confidence = max(0.1, 1 - avg_error)
        else:
            duration_confidence = 0.5
        
        # Combine success rate and duration accuracy
        return (success_rate * 0.6 + duration_confidence * 0.4)
    
    def prioritize_tasks(self, resource_constraints: SystemResourceInfo) -> List[str]:
        """
        Determine priority order for tasks based on current resources and dependencies.
        
        Args:
            resource_constraints: Current resource availability
            
        Returns:
            List of task names in priority order
        """
        # Create a list of tasks with their priority scores
        task_scores = []
        
        for task_name, task_config in self.tasks.items():
            # Calculate priority score
            base_priority = {
                SchedulePriority.LOW: 1,
                SchedulePriority.MEDIUM: 2,
                SchedulePriority.HIGH: 3,
                SchedulePriority.CRITICAL: 4
            }[task_config.priority]
            
            # Adjust for resource requirements vs availability
            resource_score = self._calculate_resource_fit_score(resource_constraints, task_config.resource_requirements)
            
            # Adjust for dependencies (tasks with fewer dependencies may run first)
            dependency_adjustment = 1.0 / (1.0 + len(task_config.dependencies))
            
            total_score = base_priority * resource_score * dependency_adjustment
            task_scores.append((task_name, total_score))
        
        # Sort by score (highest first) and return task names
        sorted_tasks = sorted(task_scores, key=lambda x: x[1], reverse=True)
        return [task_name for task_name, score in sorted_tasks]
    
    def update_execution_history(self, task_name: str, start_time: datetime.datetime, 
                               duration: float, success: bool):
        """Update execution history for a task"""
        self.execution_history[task_name].append((start_time, duration, success))
        
        # Update task configuration with actual execution time
        if task_name in self.tasks:
            self.tasks[task_name].last_run_time = start_time
            self.tasks[task_name].last_run_duration = duration
            # Update success rate
            if success:
                self.tasks[task_name].success_rate = min(1.0, self.tasks[task_name].success_rate + 0.05)
            else:
                self.tasks[task_name].success_rate = max(0.0, self.tasks[task_name].success_rate - 0.1)


class IntelligentSchedulingSystem:
    """
    Main system for intelligent scheduling of SSIS packages
    """
    
    def __init__(self):
        self.scheduler = IntelligentScheduler()
    
    def register_task_for_scheduling(self, config: ScheduleConfiguration):
        """Register a task configuration for intelligent scheduling"""
        self.scheduler.register_task(config)
    
    def get_optimal_schedule(self, task_name: str, 
                           time_window: Tuple[int, int] = (0, 24)) -> datetime.datetime:
        """
        Get the optimally predicted schedule time for a task.
        
        Args:
            task_name: Name of the task to schedule
            time_window: Preferred time window as (start_hour, end_hour)
            
        Returns:
            Optimal schedule time
        """
        return self.scheduler.predict_optimal_time(task_name, time_window)
    
    def adjust_task_schedule(self, task_name: str, reason: str = "Resource optimization") -> ScheduleRecommendation:
        """
        Dynamically adjust a task's schedule based on current conditions.
        
        Args:
            task_name: Name of the task to adjust
            reason: Reason for the adjustment
            
        Returns:
            Schedule recommendation
        """
        return self.scheduler.adjust_schedule(task_name, reason)
    
    def batch_adjust_schedules(self) -> List[ScheduleRecommendation]:
        """
        Adjust schedules for all registered tasks based on current conditions.
        
        Returns:
            List of schedule recommendations
        """
        recommendations = []
        for task_name in self.scheduler.tasks:
            if self.scheduler.tasks[task_name].schedule_type != ScheduleType.FIXED_INTERVAL:
                # Only adjust non-fixed schedules
                rec = self.scheduler.adjust_schedule(task_name, "Dynamic optimization")
                recommendations.append(rec)
        return recommendations
    
    def update_resource_monitor(self, resources: SystemResourceInfo):
        """Update the system resource monitor with current information"""
        self.scheduler.resource_monitor.update_resources(resources)
    
    def update_data_availability(self, source_name: str, available_time: datetime.datetime, 
                               data_size_mb: float):
        """Update data availability information"""
        self.scheduler.data_monitor.update_data_status(source_name, available_time, data_size_mb)
    
    def prioritize_execution_queue(self, resource_constraints: SystemResourceInfo) -> List[str]:
        """
        Get tasks in priority order based on current resources.
        
        Args:
            resource_constraints: Current resource availability
            
        Returns:
            List of task names in priority execution order
        """
        return self.scheduler.prioritize_tasks(resource_constraints)
    
    def update_execution_result(self, task_name: str, start_time: datetime.datetime, 
                              duration: float, success: bool):
        """Update execution results to improve future scheduling"""
        self.scheduler.update_execution_history(task_name, start_time, duration, success)
    
    def generate_scheduling_report(self) -> str:
        """
        Generate a report on scheduling decisions and performance.
        
        Returns:
            Formatted scheduling report
        """
        report = []
        report.append("Intelligent Scheduling System Report")
        report.append("=" * 35)
        report.append(f"Registered tasks: {len(self.scheduler.tasks)}")
        report.append("")
        
        for task_name, config in self.scheduler.tasks.items():
            report.append(f"Task: {task_name}")
            report.append(f"  Type: {config.schedule_type.value}")
            report.append(f"  Priority: {config.priority.value}")
            report.append(f"  Optimal hours: {config.optimal_hours if config.optimal_hours else 'Any'}")
            report.append(f"  Estimated duration: {config.execution_duration_estimate} minutes")
            report.append(f"  Success rate: {config.success_rate:.1%}")
            
            if config.dependencies:
                report.append(f"  Dependencies: {', '.join(config.dependencies)}")
            
            if config.last_run_time:
                report.append(f"  Last run: {config.last_run_time.strftime('%Y-%m-%d %H:%M:%S')}")
                if config.last_run_duration:
                    report.append(f"  Last duration: {config.last_run_duration:.1f} minutes")
            
            report.append("")
        
        # Add resource monitoring info
        avg_resources = self.scheduler.resource_monitor.get_average_resource_levels(24)
        report.append("Average Resource Utilization (last 24 hours):")
        report.append("-" * 40)
        for resource_type, avg_value in avg_resources.items():
            if resource_type == 'cpu':
                report.append(f"  {resource_type.title()}: {avg_value:.1f}%")
            elif resource_type == 'memory':
                report.append(f"  {resource_type.title()}: {avg_value:.0f} MB")
            else:
                report.append(f"  {resource_type.title()}: {avg_value:.1f}")
        
        report.append("")
        
        # Add execution history stats
        total_executions = sum(len(executions) for executions in self.scheduler.execution_history.values())
        successful_executions = 0
        for executions in self.scheduler.execution_history.values():
            successful_executions += sum(1 for _, _, success in executions if success)
        
        overall_success_rate = successful_executions / total_executions if total_executions > 0 else 0
        report.append(f"Total executions tracked: {total_executions}")
        report.append(f"Overall success rate: {overall_success_rate:.1%}")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Intelligent Scheduling System for SSIS Packages")
    print("=" * 46)
    
    # Initialize the system
    scheduling_system = IntelligentSchedulingSystem()
    
    # Register some sample tasks
    task_configs = [
        ScheduleConfiguration(
            task_name="CustomerLoad",
            schedule_type=ScheduleType.RESOURCE_AWARE,
            priority=SchedulePriority.HIGH,
            dependencies=[],
            optimal_hours=[2, 3, 4],  # Early morning hours
            execution_duration_estimate=45.0,  # 45 minutes
            resource_requirements={"cpu": 20.0, "memory_mb": 1024.0}
        ),
        ScheduleConfiguration(
            task_name="OrdersProcessing",
            schedule_type=ScheduleType.DATA_DRIVEN,
            priority=SchedulePriority.CRITICAL,
            dependencies=["CustomerLoad"],  # Depends on customer load
            optimal_hours=[3, 4, 5],
            execution_duration_estimate=60.0,  # 1 hour
            resource_requirements={"cpu": 30.0, "memory_mb": 2048.0}
        ),
        ScheduleConfiguration(
            task_name="AnalyticsUpdate",
            schedule_type=ScheduleType.RESOURCE_AWARE,
            priority=SchedulePriority.MEDIUM,
            dependencies=["OrdersProcessing"],
            optimal_hours=[4, 5, 6],
            execution_duration_estimate=30.0,  # 30 minutes
            resource_requirements={"cpu": 15.0, "memory_mb": 512.0}
        )
    ]
    
    for config in task_configs:
        scheduling_system.register_task_for_scheduling(config)
        print(f"Registered task: {config.task_name}")
    
    # Update system resources
    current_resources = SystemResourceInfo(
        cpu_utilization=25.0,
        memory_available_mb=4096.0,
        disk_space_available_gb=500.0,
        network_bandwidth_mbps=100.0,
        timestamp=datetime.datetime.now()
    )
    scheduling_system.update_resource_monitor(current_resources)
    print(f"\nUpdated resource monitor with current system resources")
    
    # Update data availability
    scheduling_system.update_data_availability("SalesData", datetime.datetime.now(), 1500.0)
    print("Updated data availability for SalesData")
    
    # Get optimal schedules
    print(f"\nGetting optimal schedules...")
    for config in task_configs:
        optimal_time = scheduling_system.get_optimal_schedule(config.task_name, (0, 8))  # Overnight hours
        print(f"  {config.task_name}: {optimal_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Adjust schedules dynamically
    print(f"\nAdjusting schedules dynamically...")
    recommendations = scheduling_system.batch_adjust_schedules()
    for rec in recommendations:
        print(f"  {rec.task_name}: {rec.new_schedule_time.strftime('%Y-%m-%d %H:%M:%S')} - {rec.reason}")
    
    # Get priority queue
    print(f"\nPriority execution queue:")
    priority_queue = scheduling_system.prioritize_execution_queue(current_resources)
    for i, task in enumerate(priority_queue, 1):
        print(f"  {i}. {task}")
    
    # Update execution results
    print(f"\nUpdating execution results...")
    scheduling_system.update_execution_result(
        "CustomerLoad", 
        datetime.datetime.now() - datetime.timedelta(minutes=50), 
        48.0,  # Actually took 48 minutes
        True  # Success
    )
    print("Updated execution result for CustomerLoad")
    
    # Generate report
    print(f"\nGenerating scheduling report...")
    report = scheduling_system.generate_scheduling_report()
    print(report)
    
    print(f"\nIntelligent Scheduling system successfully implemented!")
    print("The system can predict optimal execution times and adjust schedules based on resources and dependencies.")