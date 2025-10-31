"""
Historical Error Pattern Learning System
This module learns from historical error patterns to suggest optimal solutions 
and predict error occurrences based on past experiences.
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
import numpy as np
from datetime import datetime, timedelta
import pickle
import statistics
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
import logging


class ErrorPatternType(Enum):
    """Types of error patterns"""
    FREQUENCY_PATTERN = "frequency_pattern"
    TEMPORAL_PATTERN = "temporal_pattern"
    CONTEXTUAL_PATTERN = "contextual_pattern"
    SEQUENTIAL_PATTERN = "sequential_pattern"
    CORRELATION_PATTERN = "correlation_pattern"


class SolutionEffectiveness(Enum):
    """Effectiveness levels of solutions"""
    HIGHLY_EFFECTIVE = "highly_effective"
    MODERATELY_EFFECTIVE = "moderately_effective"
    MINIMALLY_EFFECTIVE = "minimally_effective"
    INEFFECTIVE = "ineffective"


@dataclass
class ErrorOccurrence:
    """Represents a single error occurrence"""
    error_id: str
    package_name: str
    task_name: str
    component_name: str
    error_message: str
    error_category: str
    timestamp: datetime
    severity: str
    resolution_action: Optional[str] = None
    resolution_success: Optional[bool] = None
    execution_context: Optional[Dict[str, Any]] = None
    system_state: Optional[Dict[str, Any]] = None


@dataclass
class ErrorPattern:
    """Represents an identified error pattern"""
    pattern_id: str
    pattern_type: ErrorPatternType
    description: str
    pattern_features: Dict[str, Any]
    frequency: int
    first_occurrence: datetime
    last_occurrence: datetime
    associated_errors: List[str]  # List of error IDs
    confidence_score: float  # 0.0 to 1.0
    suggested_solutions: List[str]


@dataclass
class SolutionRecommendation:
    """Represents a recommended solution for an error pattern"""
    pattern_id: str
    solution_description: str
    effectiveness_score: float  # 0.0 to 1.0
    implementation_complexity: str  # "low", "medium", "high"
    success_rate: float  # Historical success rate
    usage_count: int  # How many times this solution was tried
    similar_patterns: List[str]  # Pattern IDs of similar patterns
    confidence: float  # Confidence in this recommendation


@dataclass
class PredictiveAlert:
    """Represents a predictive alert for potential errors"""
    alert_id: str
    predicted_error_pattern: str
    probability: float  # 0.0 to 1.0
    predicted_timeframe: Tuple[datetime, datetime]
    risk_level: str  # "low", "medium", "high", "critical"
    recommended_preventive_actions: List[str]
    confidence: float


class HistoricalErrorPatternLearner:
    """
    Learns from historical error patterns to identify trends and suggest solutions
    """
    
    def __init__(self):
        self.error_history: List[ErrorOccurrence] = []
        self.error_patterns: Dict[str, ErrorPattern] = {}
        self.solution_history: Dict[str, List[Tuple[str, bool, datetime]]] = defaultdict(list)
        self.pattern_clusters: Dict[str, List[str]] = defaultdict(list)
        
        # Initialize ML components for pattern recognition
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english'
        )
        self.pattern_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        
        # Pattern recognition components
        self.temporal_patterns = self._initialize_temporal_patterns()
        self.contextual_patterns = self._initialize_contextual_patterns()
        self.frequency_patterns = self._initialize_frequency_patterns()
        
        # Solution effectiveness tracking
        self.solution_effectiveness = defaultdict(lambda: {
            'successes': 0,
            'failures': 0,
            'total_attempts': 0,
            'average_effectiveness': 0.0
        })
    
    def _initialize_temporal_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize known temporal patterns"""
        return {
            "morning_peak": {
                "description": "Errors occurring during morning business hours",
                "start_hour": 8,
                "end_hour": 12,
                "common_errors": ["connection_timeout", "resource_exhaustion", "performance_degradation"]
            },
            "evening_processing": {
                "description": "Batch processing errors in evening hours",
                "start_hour": 18,
                "end_hour": 23,
                "common_errors": ["memory_overflow", "disk_space_error", "timeout_error"]
            },
            "weekend_maintenance": {
                "description": "Maintenance window errors on weekends",
                "days": [5, 6],  # Saturday, Sunday (0=Monday)
                "common_errors": ["maintenance_mode", "backup_failure", "upgrade_error"]
            },
            "monday_blues": {
                "description": "Higher error rates on Mondays",
                "day_of_week": 0,  # Monday
                "common_errors": ["data_quality_issue", "validation_failure", "connection_error"]
            }
        }
    
    def _initialize_contextual_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize known contextual patterns"""
        return {
            "high_volume_processing": {
                "description": "Errors during high-volume data processing",
                "volume_threshold": 100000,
                "resource_pressure": "high",
                "common_errors": ["buffer_overflow", "memory_exhaustion", "performance_timeout"]
            },
            "schema_changes": {
                "description": "Errors related to schema changes",
                "change_indicators": ["ALTER TABLE", "DROP COLUMN", "ADD COLUMN"],
                "common_errors": ["data_type_mismatch", "column_not_found", "constraint_violation"]
            },
            "network_unstable": {
                "description": "Network-related errors during unstable conditions",
                "network_conditions": ["high_latency", "packet_loss", "bandwidth_constrained"],
                "common_errors": ["connection_timeout", "network_disconnect", "data_corruption"]
            },
            "resource_contention": {
                "description": "Resource contention errors",
                "resource_types": ["cpu", "memory", "disk_io", "network_bandwidth"],
                "common_errors": ["resource_exhaustion", "performance_degradation", "timeout_error"]
            }
        }
    
    def _initialize_frequency_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize known frequency-based patterns"""
        return {
            "recurring_daily": {
                "description": "Errors that occur daily at specific times",
                "interval": "daily",
                "tolerance_minutes": 30,
                "minimum_occurrences": 5
            },
            "recurring_weekly": {
                "description": "Errors that occur weekly on specific days",
                "interval": "weekly",
                "tolerance_hours": 2,
                "minimum_occurrences": 3
            },
            "sporadic_burst": {
                "description": "Bursts of errors occurring in short timeframes",
                "burst_window_minutes": 60,
                "errors_per_burst": 10,
                "minimum_bursts": 2
            }
        }
    
    def add_error_occurrence(self, error: ErrorOccurrence):
        """
        Add an error occurrence to the historical records
        
        Args:
            error: Error occurrence to add
        """
        self.error_history.append(error)
        
        # Update solution history if resolution is provided
        if error.resolution_action and error.resolution_success is not None:
            self.solution_history[error.error_category].append((
                error.resolution_action,
                error.resolution_success,
                error.timestamp
            ))
            
            # Update solution effectiveness tracking
            solution_key = f"{error.error_category}:{error.resolution_action}"
            if error.resolution_success:
                self.solution_effectiveness[solution_key]['successes'] += 1
            else:
                self.solution_effectiveness[solution_key]['failures'] += 1
            
            self.solution_effectiveness[solution_key]['total_attempts'] += 1
            total = self.solution_effectiveness[solution_key]['successes'] + self.solution_effectiveness[solution_key]['failures']
            if total > 0:
                self.solution_effectiveness[solution_key]['average_effectiveness'] = (
                    self.solution_effectiveness[solution_key]['successes'] / total
                )
    
    def discover_patterns(self) -> List[ErrorPattern]:
        """
        Discover patterns in the historical error data
        
        Returns:
            List of discovered error patterns
        """
        new_patterns = []
        
        # Discover temporal patterns
        temporal_patterns = self._discover_temporal_patterns()
        new_patterns.extend(temporal_patterns)
        
        # Discover frequency patterns
        frequency_patterns = self._discover_frequency_patterns()
        new_patterns.extend(frequency_patterns)
        
        # Discover contextual patterns
        contextual_patterns = self._discover_contextual_patterns()
        new_patterns.extend(contextual_patterns)
        
        # Discover sequential patterns (errors that tend to occur together)
        sequential_patterns = self._discover_sequential_patterns()
        new_patterns.extend(sequential_patterns)
        
        # Discover correlation patterns
        correlation_patterns = self._discover_correlation_patterns()
        new_patterns.extend(correlation_patterns)
        
        # Store discovered patterns
        for pattern in new_patterns:
            self.error_patterns[pattern.pattern_id] = pattern
        
        return new_patterns
    
    def _discover_temporal_patterns(self) -> List[ErrorPattern]:
        """Discover temporal patterns in error occurrences"""
        patterns = []
        
        # Group errors by hour of day
        hourly_errors = defaultdict(list)
        for error in self.error_history:
            hour = error.timestamp.hour
            hourly_errors[hour].append(error)
        
        # Identify peak hours
        for hour, errors in hourly_errors.items():
            if len(errors) > 5:  # Minimum threshold for significance
                # Check if this hour has significantly more errors than average
                avg_errors_per_hour = len(self.error_history) / 24
                if len(errors) > avg_errors_per_hour * 2:  # Twice the average
                    pattern_id = f"temporal_hour_{hour:02d}"
                    pattern = ErrorPattern(
                        pattern_id=pattern_id,
                        pattern_type=ErrorPatternType.TEMPORAL_PATTERN,
                        description=f"High error frequency at hour {hour}:00",
                        pattern_features={
                            "hour": hour,
                            "error_count": len(errors),
                            "average_errors": avg_errors_per_hour
                        },
                        frequency=len(errors),
                        first_occurrence=min(e.timestamp for e in errors),
                        last_occurrence=max(e.timestamp for e in errors),
                        associated_errors=[e.error_id for e in errors],
                        confidence_score=min(1.0, len(errors) / 20),  # Normalize to 0-1
                        suggested_solutions=[
                            f"Schedule resource-intensive tasks outside of {hour}:00 hour",
                            "Increase monitoring during this time period",
                            "Implement load balancing for peak hours"
                        ]
                    )
                    patterns.append(pattern)
        
        # Check for day-of-week patterns
        weekday_errors = defaultdict(list)
        for error in self.error_history:
            weekday = error.timestamp.weekday()  # 0=Monday, 6=Sunday
            weekday_errors[weekday].append(error)
        
        for weekday, errors in weekday_errors.items():
            if len(errors) > 3:  # Minimum threshold
                avg_errors_per_day = len(self.error_history) / 7
                if len(errors) > avg_errors_per_day * 1.5:  # 50% above average
                    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                    pattern_id = f"temporal_weekday_{weekday}"
                    pattern = ErrorPattern(
                        pattern_id=pattern_id,
                        pattern_type=ErrorPatternType.TEMPORAL_PATTERN,
                        description=f"High error frequency on {weekdays[weekday]}s",
                        pattern_features={
                            "weekday": weekday,
                            "weekday_name": weekdays[weekday],
                            "error_count": len(errors),
                            "average_errors": avg_errors_per_day
                        },
                        frequency=len(errors),
                        first_occurrence=min(e.timestamp for e in errors),
                        last_occurrence=max(e.timestamp for e in errors),
                        associated_errors=[e.error_id for e in errors],
                        confidence_score=min(1.0, len(errors) / 15),  # Normalize to 0-1
                        suggested_solutions=[
                            f"Schedule maintenance on {weekdays[weekday]}s",
                            "Increase resources on {weekdays[weekday]}s",
                            "Implement weekend processing for {weekdays[weekday]} workloads"
                        ]
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _discover_frequency_patterns(self) -> List[ErrorPattern]:
        """Discover frequency-based patterns in error occurrences"""
        patterns = []
        
        # Group errors by category
        category_errors = defaultdict(list)
        for error in self.error_history:
            category_errors[error.error_category].append(error)
        
        # Identify frequently occurring error categories
        for category, errors in category_errors.items():
            if len(errors) >= 3:  # Minimum threshold
                # Calculate frequency statistics
                error_dates = [e.timestamp.date() for e in errors]
                unique_dates = set(error_dates)
                frequency_per_day = len(errors) / len(unique_dates) if unique_dates else 0
                
                # Check for daily recurrence
                if frequency_per_day >= 1:  # At least once per day
                    pattern_id = f"frequency_daily_{category}"
                    pattern = ErrorPattern(
                        pattern_id=pattern_id,
                        pattern_type=ErrorPatternType.FREQUENCY_PATTERN,
                        description=f"Daily recurrence of {category} errors",
                        pattern_features={
                            "category": category,
                            "total_occurrences": len(errors),
                            "unique_days": len(unique_dates),
                            "frequency_per_day": frequency_per_day
                        },
                        frequency=len(errors),
                        first_occurrence=min(e.timestamp for e in errors),
                        last_occurrence=max(e.timestamp for e in errors),
                        associated_errors=[e.error_id for e in errors],
                        confidence_score=min(1.0, frequency_per_day / 5),  # Normalize
                        suggested_solutions=[
                            f"Implement preventive measures for {category} errors",
                            f"Add monitoring for {category} error patterns",
                            f"Schedule regular maintenance for {category} related components"
                        ]
                    )
                    patterns.append(pattern)
        
        return patterns
    
    def _discover_contextual_patterns(self) -> List[ErrorPattern]:
        """Discover contextual patterns in error occurrences"""
        patterns = []
        
        # Group errors by execution context
        context_groups = defaultdict(list)
        for error in self.error_history:
            if error.execution_context:
                # Create a hashable context key
                context_key = str(sorted(error.execution_context.items()))
                context_groups[context_key].append(error)
        
        # Identify context-specific patterns
        for context_key, errors in context_groups.items():
            if len(errors) >= 2:  # Minimum threshold
                # Extract common context elements
                common_context = {}
                if errors[0].execution_context:
                    for key, value in errors[0].execution_context.items():
                        if all(e.execution_context and e.execution_context.get(key) == value for e in errors):
                            common_context[key] = value
                
                pattern_id = f"contextual_{hash(context_key) % 10000}"
                pattern = ErrorPattern(
                    pattern_id=pattern_id,
                    pattern_type=ErrorPatternType.CONTEXTUAL_PATTERN,
                    description=f"Context-specific errors with common context: {dict(list(common_context.items())[:3])}",
                    pattern_features={
                        "context_elements": common_context,
                        "error_count": len(errors),
                        "contexts_analyzed": len(context_groups)
                    },
                    frequency=len(errors),
                    first_occurrence=min(e.timestamp for e in errors),
                    last_occurrence=max(e.timestamp for e in errors),
                    associated_errors=[e.error_id for e in errors],
                    confidence_score=min(1.0, len(errors) / 10),  # Normalize
                    suggested_solutions=[
                        "Review context-specific configurations",
                        "Implement context-aware error handling",
                        "Add context validation before processing"
                    ]
                )
                patterns.append(pattern)
        
        return patterns
    
    def _discover_sequential_patterns(self) -> List[ErrorPattern]:
        """Discover sequential patterns (errors that tend to occur together)"""
        patterns = []
        
        # Group errors by time windows (within 30 minutes of each other)
        time_windows = defaultdict(list)
        window_minutes = 30
        
        for error in self.error_history:
            # Create time window key (rounded to nearest window_minutes)
            window_start = error.timestamp.replace(
                minute=(error.timestamp.minute // window_minutes) * window_minutes,
                second=0,
                microsecond=0
            )
            time_windows[window_start].append(error)
        
        # Identify windows with multiple errors
        sequential_clusters = []
        for window_start, errors in time_windows.items():
            if len(errors) >= 2:  # At least 2 errors in sequence
                sequential_clusters.append({
                    "window_start": window_start,
                    "window_end": window_start + timedelta(minutes=window_minutes),
                    "errors": errors
                })
        
        # Create patterns from sequential clusters
        for i, cluster in enumerate(sequential_clusters):
            error_categories = [e.error_category for e in cluster["errors"]]
            unique_categories = list(set(error_categories))
            
            pattern_id = f"sequential_{i:04d}"
            pattern = ErrorPattern(
                pattern_id=pattern_id,
                pattern_type=ErrorPatternType.SEQUENTIAL_PATTERN,
                description=f"Sequential errors: {', '.join(unique_categories[:3])}",
                pattern_features={
                    "sequence_length": len(cluster["errors"]),
                    "categories": unique_categories,
                    "time_window": f"{cluster['window_start']} - {cluster['window_end']}"
                },
                frequency=len(cluster["errors"]),
                first_occurrence=min(e.timestamp for e in cluster["errors"]),
                last_occurrence=max(e.timestamp for e in cluster["errors"]),
                associated_errors=[e.error_id for e in cluster["errors"]],
                confidence_score=min(1.0, len(cluster["errors"]) / 20),  # Normalize
                suggested_solutions=[
                    "Implement error cascading prevention",
                    "Add intermediate checkpoints in sequential processes",
                    "Implement rollback mechanisms for dependent operations"
                ]
            )
            patterns.append(pattern)
        
        return patterns
    
    def _discover_correlation_patterns(self) -> List[ErrorPattern]:
        """Discover correlation patterns between different error types"""
        patterns = []
        
        # Use TF-IDF to find similarities between error messages
        if len(self.error_history) >= 5:  # Need minimum data for correlation analysis
            try:
                error_messages = [e.error_message for e in self.error_history]
                tfidf_matrix = self.tfidf_vectorizer.fit_transform(error_messages)
                
                # Calculate cosine similarity between all pairs
                similarity_matrix = cosine_similarity(tfidf_matrix)
                
                # Find highly similar errors (similarity > 0.7)
                similar_pairs = []
                for i in range(len(similarity_matrix)):
                    for j in range(i + 1, len(similarity_matrix[i])):
                        if similarity_matrix[i][j] > 0.7:
                            similar_pairs.append((i, j, similarity_matrix[i][j]))
                
                # Group similar errors
                if similar_pairs:
                    # Simple clustering approach
                    clusters = []
                    used_indices = set()
                    
                    for i, j, similarity in similar_pairs:
                        if i not in used_indices and j not in used_indices:
                            cluster = [self.error_history[i], self.error_history[j]]
                            used_indices.add(i)
                            used_indices.add(j)
                            clusters.append(cluster)
                    
                    # Create patterns from clusters
                    for idx, cluster in enumerate(clusters):
                        categories = list(set(e.error_category for e in cluster))
                        pattern_id = f"correlation_cluster_{idx:03d}"
                        pattern = ErrorPattern(
                            pattern_id=pattern_id,
                            pattern_type=ErrorPatternType.CORRELATION_PATTERN,
                            description=f"Correlated error types: {', '.join(categories[:3])}",
                            pattern_features={
                                "correlated_categories": categories,
                                "cluster_size": len(cluster),
                                "average_similarity": statistics.mean(
                                    similarity for _, _, similarity in similar_pairs[:len(cluster)]
                                ) if similar_pairs else 0.0
                            },
                            frequency=len(cluster),
                            first_occurrence=min(e.timestamp for e in cluster),
                            last_occurrence=max(e.timestamp for e in cluster),
                            associated_errors=[e.error_id for e in cluster],
                            confidence_score=min(1.0, len(cluster) / 15),  # Normalize
                            suggested_solutions=[
                                "Investigate root cause of correlated errors",
                                "Implement preventive measures for correlated error types",
                                "Add monitoring for correlated error patterns"
                            ]
                        )
                        patterns.append(pattern)
            except Exception as e:
                logging.warning(f"Error during correlation pattern discovery: {str(e)}")
        
        return patterns
    
    def suggest_optimal_solutions(self, error_pattern: ErrorPattern) -> List[SolutionRecommendation]:
        """
        Suggest optimal solutions based on historical patterns
        
        Args:
            error_pattern: Error pattern to suggest solutions for
            
        Returns:
            List of solution recommendations
        """
        recommendations = []
        
        # Get solutions that have been successful for this pattern
        pattern_solutions = self.solution_history.get(error_pattern.pattern_features.get('category', ''), [])
        
        # Calculate success rates for each solution
        solution_stats = defaultdict(lambda: {'successes': 0, 'attempts': 0})
        for solution, success, timestamp in pattern_solutions:
            solution_stats[solution]['attempts'] += 1
            if success:
                solution_stats[solution]['successes'] += 1
        
        # Create recommendations based on historical success
        for solution, stats in solution_stats.items():
            if stats['attempts'] > 0:
                success_rate = stats['successes'] / stats['attempts']
                
                # Determine effectiveness based on success rate
                if success_rate >= 0.8:
                    effectiveness = SolutionEffectiveness.HIGHLY_EFFECTIVE
                elif success_rate >= 0.6:
                    effectiveness = SolutionEffectiveness.MODERATELY_EFFECTIVE
                elif success_rate >= 0.4:
                    effectiveness = SolutionEffectiveness.MINIMALLY_EFFECTIVE
                else:
                    effectiveness = SolutionEffectiveness.INEFFECTIVE
                
                # Find similar patterns for cross-referencing
                similar_patterns = []
                for pattern_id, pattern in self.error_patterns.items():
                    if (pattern_id != error_pattern.pattern_id and 
                        pattern.pattern_type == error_pattern.pattern_type):
                        similar_patterns.append(pattern_id)
                
                recommendation = SolutionRecommendation(
                    pattern_id=error_pattern.pattern_id,
                    solution_description=solution,
                    effectiveness_score=success_rate,
                    implementation_complexity=self._estimate_complexity(solution),
                    success_rate=success_rate,
                    usage_count=stats['attempts'],
                    similar_patterns=similar_patterns[:5],  # Top 5 similar patterns
                    confidence=min(1.0, stats['attempts'] / 20)  # Normalize confidence
                )
                recommendations.append(recommendation)
        
        # Add pattern-specific suggestions
        for suggestion in error_pattern.suggested_solutions:
            # Check if this suggestion has been used before
            existing_solution = next(
                (r for r in recommendations if r.solution_description == suggestion), 
                None
            )
            
            if not existing_solution:
                # This is a new suggestion, add it with moderate confidence
                recommendation = SolutionRecommendation(
                    pattern_id=error_pattern.pattern_id,
                    solution_description=suggestion,
                    effectiveness_score=0.6,  # Default effectiveness
                    implementation_complexity=self._estimate_complexity(suggestion),
                    success_rate=0.6,
                    usage_count=0,
                    similar_patterns=[],
                    confidence=0.5  # Moderate confidence for new suggestions
                )
                recommendations.append(recommendation)
        
        # Sort by effectiveness score
        recommendations.sort(key=lambda x: x.effectiveness_score, reverse=True)
        
        return recommendations
    
    def _estimate_complexity(self, solution: str) -> str:
        """Estimate the complexity of implementing a solution"""
        solution_lower = solution.lower()
        
        # Simple keyword-based complexity estimation
        if any(keyword in solution_lower for keyword in [
            'simple', 'easy', 'basic', 'straightforward', 'minor', 'small'
        ]):
            return "low"
        elif any(keyword in solution_lower for keyword in [
            'moderate', 'medium', 'intermediate', 'average'
        ]):
            return "medium"
        elif any(keyword in solution_lower for keyword in [
            'complex', 'difficult', 'major', 'significant', 'extensive'
        ]):
            return "high"
        else:
            # Default estimation based on solution length and keywords
            word_count = len(solution.split())
            if word_count < 10:
                return "low"
            elif word_count < 20:
                return "medium"
            else:
                return "high"
    
    def predict_future_errors(self, lookahead_hours: int = 24) -> List[PredictiveAlert]:
        """
        Predict future errors based on discovered patterns
        
        Args:
            lookahead_hours: Number of hours to look ahead for predictions
            
        Returns:
            List of predictive alerts
        """
        alerts = []
        current_time = datetime.now()
        prediction_window_end = current_time + timedelta(hours=lookahead_hours)
        
        # Predict based on temporal patterns
        for pattern_id, pattern in self.error_patterns.items():
            if pattern.pattern_type == ErrorPatternType.TEMPORAL_PATTERN:
                # Check if this pattern is likely to occur in the prediction window
                if self._should_temporal_pattern_occur(pattern, current_time, prediction_window_end):
                    probability = self._calculate_temporal_probability(pattern, current_time)
                    risk_level = self._determine_risk_level(probability)
                    
                    alert = PredictiveAlert(
                        alert_id=f"pred_{len(alerts)+1:04d}",
                        predicted_error_pattern=pattern_id,
                        probability=probability,
                        predicted_timeframe=(current_time, prediction_window_end),
                        risk_level=risk_level,
                        recommended_preventive_actions=pattern.suggested_solutions,
                        confidence=pattern.confidence_score
                    )
                    alerts.append(alert)
        
        # Predict based on frequency patterns
        for pattern_id, pattern in self.error_patterns.items():
            if pattern.pattern_type == ErrorPatternType.FREQUENCY_PATTERN:
                # Check if this pattern is due to recur based on frequency
                if self._should_frequency_pattern_recur(pattern, current_time):
                    probability = self._calculate_frequency_probability(pattern, current_time)
                    risk_level = self._determine_risk_level(probability)
                    
                    alert = PredictiveAlert(
                        alert_id=f"pred_{len(alerts)+1:04d}",
                        predicted_error_pattern=pattern_id,
                        probability=probability,
                        predicted_timeframe=(current_time, prediction_window_end),
                        risk_level=risk_level,
                        recommended_preventive_actions=pattern.suggested_solutions,
                        confidence=pattern.confidence_score
                    )
                    alerts.append(alert)
        
        return alerts
    
    def _should_temporal_pattern_occur(self, pattern: ErrorPattern, 
                                      current_time: datetime, 
                                      prediction_window_end: datetime) -> bool:
        """Determine if a temporal pattern should occur in the prediction window"""
        # Extract temporal features from pattern
        features = pattern.pattern_features
        if 'hour' in features:
            target_hour = features['hour']
            # Check if target hour is within prediction window
            current_hour = current_time.hour
            end_hour = prediction_window_end.hour
            return current_hour <= target_hour <= end_hour or (
                current_hour > end_hour and (target_hour >= current_hour or target_hour <= end_hour)
            )
        elif 'weekday' in features:
            target_weekday = features['weekday']
            # Check if target weekday is within prediction window
            current_weekday = current_time.weekday()
            end_weekday = prediction_window_end.weekday()
            return current_weekday <= target_weekday <= end_weekday or (
                current_weekday > end_weekday and (target_weekday >= current_weekday or target_weekday <= end_weekday)
            )
        
        return False
    
    def _calculate_temporal_probability(self, pattern: ErrorPattern, current_time: datetime) -> float:
        """Calculate probability of temporal pattern occurrence"""
        # Simple calculation based on pattern frequency and recent occurrences
        recent_occurrences = sum(1 for e in pattern.associated_errors 
                                if datetime.fromisoformat(e.timestamp) > current_time - timedelta(days=7))
        total_occurrences = pattern.frequency
        
        if total_occurrences == 0:
            return 0.0
        
        # Weight recent occurrences more heavily
        recent_ratio = recent_occurrences / min(total_occurrences, 7)  # Normalize to week
        overall_ratio = total_occurrences / len(self.error_history) if self.error_history else 0.0
        
        return min(1.0, (recent_ratio * 0.7 + overall_ratio * 0.3))
    
    def _should_frequency_pattern_recur(self, pattern: ErrorPattern, current_time: datetime) -> bool:
        """Determine if a frequency pattern should recur"""
        features = pattern.pattern_features
        if 'frequency_per_day' in features:
            freq_per_day = features['frequency_per_day']
            # If it occurs more than once per day, it's likely to recur
            return freq_per_day >= 1.0
        return False
    
    def _calculate_frequency_probability(self, pattern: ErrorPattern, current_time: datetime) -> float:
        """Calculate probability based on frequency patterns"""
        features = pattern.pattern_features
        if 'frequency_per_day' in features:
            freq_per_day = features['frequency_per_day']
            # Normalize frequency to probability (0-1 scale)
            return min(1.0, freq_per_day / 10)  # Cap at 10 occurrences per day
        return 0.5  # Default probability
    
    def _determine_risk_level(self, probability: float) -> str:
        """Determine risk level based on probability"""
        if probability >= 0.8:
            return "critical"
        elif probability >= 0.6:
            return "high"
        elif probability >= 0.4:
            return "medium"
        else:
            return "low"
    
    def get_pattern_insights(self) -> Dict[str, Any]:
        """
        Get insights about discovered patterns
        
        Returns:
            Dictionary with pattern insights
        """
        if not self.error_patterns:
            return {"message": "No patterns discovered yet"}
        
        insights = {
            "total_patterns": len(self.error_patterns),
            "patterns_by_type": defaultdict(int),
            "most_frequent_patterns": [],
            "highest_confidence_patterns": [],
            "patterns_by_category": defaultdict(int),
            "solution_effectiveness": dict(self.solution_effectiveness)
        }
        
        # Categorize patterns
        for pattern_id, pattern in self.error_patterns.items():
            insights["patterns_by_type"][pattern.pattern_type.value] += 1
            
            # Track patterns by error category if available
            if pattern.pattern_features.get('category'):
                category = pattern.pattern_features['category']
                insights["patterns_by_category"][category] += 1
        
        # Find most frequent patterns
        sorted_patterns = sorted(
            self.error_patterns.items(), 
            key=lambda x: x[1].frequency, 
            reverse=True
        )
        insights["most_frequent_patterns"] = [
            {
                "pattern_id": pid,
                "type": pattern.pattern_type.value,
                "frequency": pattern.frequency,
                "description": pattern.description
            }
            for pid, pattern in sorted_patterns[:10]  # Top 10
        ]
        
        # Find highest confidence patterns
        sorted_by_confidence = sorted(
            self.error_patterns.items(),
            key=lambda x: x[1].confidence_score,
            reverse=True
        )
        insights["highest_confidence_patterns"] = [
            {
                "pattern_id": pid,
                "type": pattern.pattern_type.value,
                "confidence": pattern.confidence_score,
                "description": pattern.description
            }
            for pid, pattern in sorted_by_confidence[:10]  # Top 10
        ]
        
        return insights
    
    def save_model(self, filepath: str = "error_pattern_model.pkl"):
        """
        Save the learned model to a file
        
        Args:
            filepath: Path to save the model
        """
        model_data = {
            'error_history': self.error_history,
            'error_patterns': self.error_patterns,
            'solution_history': dict(self.solution_history),
            'solution_effectiveness': dict(self.solution_effectiveness),
            'tfidf_vectorizer': self.tfidf_vectorizer,
            'pattern_classifier': self.pattern_classifier
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        print(f"Error pattern learning model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load a learned model from a file
        
        Args:
            filepath: Path to the model file
        """
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.error_history = model_data['error_history']
            self.error_patterns = model_data['error_patterns']
            self.solution_history = defaultdict(list, model_data['solution_history'])
            self.solution_effectiveness = defaultdict(
                lambda: {'successes': 0, 'failures': 0, 'total_attempts': 0, 'average_effectiveness': 0.0},
                model_data['solution_effectiveness']
            )
            self.tfidf_vectorizer = model_data['tfidf_vectorizer']
            self.pattern_classifier = model_data['pattern_classifier']
            
            print(f"Error pattern learning model loaded from {filepath}")
        except FileNotFoundError:
            print(f"Model file {filepath} not found")
        except Exception as e:
            print(f"Error loading model: {str(e)}")


class HistoricalErrorLearningSystem:
    """
    Main system for learning from historical error patterns and suggesting optimal solutions
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.learner = HistoricalErrorPatternLearner()
        
        # Load existing model if specified
        if model_file:
            self.learner.load_model(model_file)
    
    def add_error_occurrence(self, error: ErrorOccurrence):
        """
        Add an error occurrence to learn from
        
        Args:
            error: Error occurrence to add
        """
        self.learner.add_error_occurrence(error)
    
    def discover_and_learn_patterns(self) -> List[ErrorPattern]:
        """
        Discover patterns in historical error data
        
        Returns:
            List of discovered error patterns
        """
        return self.learner.discover_patterns()
    
    def suggest_optimal_solutions(self, error_pattern: ErrorPattern) -> List[SolutionRecommendation]:
        """
        Suggest optimal solutions for an error pattern
        
        Args:
            error_pattern: Error pattern to suggest solutions for
            
        Returns:
            List of solution recommendations
        """
        return self.learner.suggest_optimal_solutions(error_pattern)
    
    def predict_future_errors(self, lookahead_hours: int = 24) -> List[PredictiveAlert]:
        """
        Predict future errors based on learned patterns
        
        Args:
            lookahead_hours: Number of hours to look ahead
            
        Returns:
            List of predictive alerts
        """
        return self.learner.predict_future_errors(lookahead_hours)
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """
        Get insights about learned error patterns
        
        Returns:
            Dictionary with learning insights
        """
        return self.learner.get_pattern_insights()
    
    def generate_learning_report(self) -> str:
        """
        Generate a comprehensive report of learned patterns and insights
        
        Returns:
            Formatted learning report
        """
        insights = self.get_learning_insights()
        
        report = []
        report.append("Historical Error Pattern Learning Report")
        report.append("=" * 45)
        report.append(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        if "message" in insights:
            report.append(insights["message"])
            return "\n".join(report)
        
        report.append(f"Total patterns discovered: {insights['total_patterns']}")
        report.append("")
        
        # Patterns by type
        report.append("Patterns by Type:")
        report.append("-" * 18)
        for pattern_type, count in insights["patterns_by_type"].items():
            report.append(f"  {pattern_type}: {count}")
        report.append("")
        
        # Most frequent patterns
        report.append("Most Frequent Patterns:")
        report.append("-" * 22)
        for pattern in insights["most_frequent_patterns"][:5]:
            report.append(f"  {pattern['description']}")
            report.append(f"    Type: {pattern['type']}")
            report.append(f"    Frequency: {pattern['frequency']}")
            report.append("")
        
        # Highest confidence patterns
        report.append("Highest Confidence Patterns:")
        report.append("-" * 27)
        for pattern in insights["highest_confidence_patterns"][:5]:
            report.append(f"  {pattern['description']}")
            report.append(f"    Type: {pattern['type']}")
            report.append(f"    Confidence: {pattern['confidence']:.2f}")
            report.append("")
        
        # Solution effectiveness
        if insights["solution_effectiveness"]:
            report.append("Solution Effectiveness:")
            report.append("-" * 22)
            top_solutions = sorted(
                insights["solution_effectiveness"].items(),
                key=lambda x: x[1]['average_effectiveness'],
                reverse=True
            )[:10]  # Top 10
            
            for solution_key, stats in top_solutions:
                report.append(f"  {solution_key}:")
                report.append(f"    Success Rate: {stats['average_effectiveness']:.2f}")
                report.append(f"    Attempts: {stats['total_attempts']}")
                report.append("")
        
        return "\n".join(report)
    
    def save_learning_model(self, filepath: str = "historical_error_model.pkl"):
        """
        Save the learning model
        
        Args:
            filepath: Path to save the model
        """
        self.learner.save_model(filepath)
    
    def load_learning_model(self, filepath: str):
        """
        Load a learning model
        
        Args:
            filepath: Path to the model file
        """
        self.learner.load_model(filepath)


# Example usage and testing
if __name__ == "__main__":
    print("Historical Error Pattern Learning System")
    print("=" * 45)
    
    # Initialize the learning system
    learning_system = HistoricalErrorLearningSystem()
    
    # Generate sample error occurrences for training
    print("Generating sample error occurrences...")
    
    # Create sample errors with various patterns
    sample_errors = []
    
    # Morning peak errors (8-12 AM)
    for i in range(20):
        error_time = datetime.now().replace(
            hour=8 + (i % 4),  # 8, 9, 10, 11 AM
            minute=(i * 15) % 60,
            second=0,
            microsecond=0
        )
        
        error = ErrorOccurrence(
            error_id=f"ERR_MORNING_{i:03d}",
            package_name="MorningLoadPackage.dtsx",
            task_name="Data Flow Task",
            component_name="OLE DB Destination",
            error_message="Connection timeout during morning load process" if i % 2 == 0 else "Memory overflow during large data processing",
            error_category="connection_timeout" if i % 2 == 0 else "memory_overflow",
            timestamp=error_time,
            severity="error" if i % 3 != 0 else "warning",
            resolution_action="Increase connection timeout" if i % 2 == 0 else "Add memory monitoring",
            resolution_success=True if i % 4 != 0 else False,
            execution_context={
                "data_volume": "high",
                "system_load": "high",
                "time_of_day": "morning"
            }
        )
        sample_errors.append(error)
    
    # Evening errors (6-11 PM)
    for i in range(15):
        error_time = datetime.now().replace(
            hour=18 + (i % 5),  # 6, 7, 8, 9, 10 PM
            minute=(i * 12) % 60,
            second=0,
            microsecond=0
        )
        
        error = ErrorOccurrence(
            error_id=f"ERR_EVENING_{i:03d}",
            package_name="EveningETLPackage.dtsx",
            task_name="Execute SQL Task",
            component_name="SQL Task",
            error_message="Disk space error during evening batch processing" if i % 2 == 0 else "Backup failure during scheduled backup",
            error_category="disk_space_error" if i % 2 == 0 else "backup_failure",
            timestamp=error_time,
            severity="error",
            resolution_action="Free up disk space" if i % 2 == 0 else "Check backup configuration",
            resolution_success=True,
            execution_context={
                "operation": "batch_processing" if i % 2 == 0 else "backup",
                "system_load": "high",
                "time_of_day": "evening"
            }
        )
        sample_errors.append(error)
    
    # Weekly recurring errors (Mondays)
    for i in range(8):
        # Mondays for the past few weeks
        error_time = datetime.now() - timedelta(weeks=i)
        error_time = error_time.replace(
            weekday=0,  # Monday
            hour=9,
            minute=0,
            second=0,
            microsecond=0
        )
        
        error = ErrorOccurrence(
            error_id=f"ERR_MONDAY_{i:03d}",
            package_name="MondayProcessingPackage.dtsx",
            task_name="Data Validation Task",
            component_name="Validation Component",
            error_message="Data quality issue with Monday data loads",
            error_category="data_quality_issue",
            timestamp=error_time,
            severity="warning" if i % 2 == 0 else "error",
            resolution_action="Add data validation rules",
            resolution_success=True,
            execution_context={
                "day_of_week": "monday",
                "data_source": "weekly_reports",
                "validation_required": True
            }
        )
        sample_errors.append(error)
    
    print(f"Generated {len(sample_errors)} sample error occurrences")
    
    # Add errors to the learning system
    print("Adding errors to learning system...")
    for error in sample_errors:
        learning_system.add_error_occurrence(error)
    
    # Discover patterns
    print("Discovering error patterns...")
    discovered_patterns = learning_system.discover_and_learn_patterns()
    print(f"Discovered {len(discovered_patterns)} error patterns:")
    
    for i, pattern in enumerate(discovered_patterns[:5]):  # Show first 5
        print(f"  {i+1}. {pattern.description}")
        print(f"     Type: {pattern.pattern_type.value}")
        print(f"     Frequency: {pattern.frequency}")
        print(f"     Confidence: {pattern.confidence_score:.2f}")
        print(f"     Associated errors: {len(pattern.associated_errors)}")
        if pattern.suggested_solutions:
            print(f"     Suggested solutions: {len(pattern.suggested_solutions)}")
        print("")
    
    # Suggest solutions for the first pattern
    if discovered_patterns:
        print("Suggesting solutions for the first discovered pattern...")
        solutions = learning_system.suggest_optimal_solutions(discovered_patterns[0])
        print(f"Generated {len(solutions)} solution recommendations:")
        
        for i, solution in enumerate(solutions[:3]):  # Show first 3
            print(f"  {i+1}. {solution.solution_description}")
            print(f"     Effectiveness: {solution.effectiveness_score:.2f}")
            print(f"     Success Rate: {solution.success_rate:.2f}")
            print(f"     Complexity: {solution.implementation_complexity}")
            print(f"     Confidence: {solution.confidence:.2f}")
            print("")
    
    # Predict future errors
    print("Predicting future errors...")
    predictions = learning_system.predict_future_errors(lookahead_hours=48)
    print(f"Generated {len(predictions)} predictive alerts:")
    
    for i, alert in enumerate(predictions[:3]):  # Show first 3
        print(f"  {i+1}. Pattern: {alert.predicted_error_pattern}")
        print(f"     Probability: {alert.probability:.2f}")
        print(f"     Risk Level: {alert.risk_level}")
        print(f"     Confidence: {alert.confidence:.2f}")
        if alert.recommended_preventive_actions:
            print(f"     Preventive Actions: {len(alert.recommended_preventive_actions)}")
        print("")
    
    # Generate learning report
    print("=" * 60)
    print("LEARNING INSIGHTS REPORT")
    print("=" * 60)
    report = learning_system.generate_learning_report()
    print(report)
    
    # Save the model
    learning_system.save_learning_model("historical_error_model.pkl")
    print("\nLearning model saved successfully!")
    
    print(f"\nHistorical Error Pattern Learning system successfully implemented!")
    print("The system can learn from historical errors, discover patterns,")
    print("suggest optimal solutions, and predict future errors.")