"""
Predictive Model for Identifying Potential Data Integration Failures
This module implements machine learning algorithms to predict potential 
failures in data integration processes before they occur.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime, timedelta
import json
import pickle
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')


class FailureType(Enum):
    """Types of integration failures"""
    CONNECTION_ERROR = "connection_error"
    DATA_TYPE_MISMATCH = "data_type_mismatch"
    TIMEOUT_ERROR = "timeout_error"
    CONSTRAINT_VIOLATION = "constraint_violation"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    VALIDATION_ERROR = "validation_error"
    TRANSFORMATION_ERROR = "transformation_error"
    NETWORK_ERROR = "network_error"


class RiskLevel(Enum):
    """Risk levels for predicted failures"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class IntegrationFeature:
    """Features used for predicting integration failures"""
    # Source characteristics
    source_data_size_mb: float
    source_record_count: int
    source_complexity_score: float  # 0-1 scale
    source_availability_score: float  # 0-1 scale
    source_connection_stability: float  # 0-1 scale
    
    # Destination characteristics
    dest_data_size_mb: float
    dest_record_count: int
    dest_complexity_score: float  # 0-1 scale
    dest_availability_score: float  # 0-1 scale
    dest_connection_stability: float  # 0-1 scale
    
    # Transformation characteristics
    transformation_count: int
    transformation_complexity: float  # 0-1 scale
    custom_script_count: int
    
    # Historical performance
    historical_success_rate: float  # 0-1 scale
    avg_execution_time: float  # in seconds
    max_execution_time: float
    recent_failure_count: int  # failures in last 10 runs
    last_failure_days_ago: int
    
    # System resources
    system_cpu_utilization: float  # 0-1 scale
    system_memory_available_gb: float
    system_disk_space_available_gb: float
    network_latency_ms: float
    
    # Time-based factors
    hour_of_day: int  # 0-23
    day_of_week: int  # 0-6 (Monday-Sunday)
    is_weekend: bool
    is_business_hours: bool
    load_frequency_per_day: float


@dataclass
class FailurePrediction:
    """Result of failure prediction"""
    failure_probability: float  # 0-1 scale
    risk_level: RiskLevel
    failure_type: Optional[FailureType]
    confidence: float  # 0-1 scale
    contributing_factors: List[str]
    recommended_actions: List[str]


class IntegrationFailurePredictor:
    """
    Predicts potential data integration failures using machine learning
    """
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_columns = [
            'source_data_size_mb', 'source_record_count', 'source_complexity_score', 
            'source_availability_score', 'source_connection_stability',
            'dest_data_size_mb', 'dest_record_count', 'dest_complexity_score', 
            'dest_availability_score', 'dest_connection_stability',
            'transformation_count', 'transformation_complexity', 'custom_script_count',
            'historical_success_rate', 'avg_execution_time', 'max_execution_time',
            'recent_failure_count', 'last_failure_days_ago',
            'system_cpu_utilization', 'system_memory_available_gb', 
            'system_disk_space_available_gb', 'network_latency_ms',
            'hour_of_day', 'day_of_week', 'is_weekend', 'is_business_hours', 
            'load_frequency_per_day'
        ]
        
        # Define risk thresholds
        self.risk_thresholds = {
            RiskLevel.LOW: (0.0, 0.3),
            RiskLevel.MEDIUM: (0.3, 0.6),
            RiskLevel.HIGH: (0.6, 0.8),
            RiskLevel.CRITICAL: (0.8, 1.0)
        }
    
    def prepare_features(self, integration_features: IntegrationFeature) -> np.ndarray:
        """
        Prepare features for prediction from IntegrationFeature object
        """
        feature_values = [
            integration_features.source_data_size_mb,
            integration_features.source_record_count,
            integration_features.source_complexity_score,
            integration_features.source_availability_score,
            integration_features.source_connection_stability,
            integration_features.dest_data_size_mb,
            integration_features.dest_record_count,
            integration_features.dest_complexity_score,
            integration_features.dest_availability_score,
            integration_features.dest_connection_stability,
            integration_features.transformation_count,
            integration_features.transformation_complexity,
            integration_features.custom_script_count,
            integration_features.historical_success_rate,
            integration_features.avg_execution_time,
            integration_features.max_execution_time,
            integration_features.recent_failure_count,
            integration_features.last_failure_days_ago,
            integration_features.system_cpu_utilization,
            integration_features.system_memory_available_gb,
            integration_features.system_disk_space_available_gb,
            integration_features.network_latency_ms,
            integration_features.hour_of_day,
            integration_features.day_of_week,
            integration_features.is_weekend,
            integration_features.is_business_hours,
            integration_features.load_frequency_per_day
        ]
        
        return np.array(feature_values).reshape(1, -1)
    
    def train_model(self, features_list: List[IntegrationFeature], 
                   labels: List[bool]) -> Dict[str, Any]:
        """
        Train the failure prediction model
        
        Args:
            features_list: List of IntegrationFeature objects
            labels: List of boolean values indicating if failure occurred (True) or not (False)
            
        Returns:
            Dictionary with training metrics
        """
        # Convert features to DataFrame
        feature_data = []
        for features in features_list:
            feature_dict = {col: getattr(features, col.replace(' ', '_').replace('-', '_')) 
                           for col in self.feature_columns}
            feature_data.append(feature_dict)
        
        X = pd.DataFrame(feature_data)
        y = np.array(labels)
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        # Scale the features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train the model (using Random Forest as it works well for this type of problem)
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        )
        
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Make predictions on test set
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Calculate metrics
        try:
            auc_score = roc_auc_score(y_test, y_pred_proba)
        except ValueError:
            auc_score = 0.5  # Default if only one class present
        
        report = classification_report(y_test, y_pred, output_dict=True)
        
        training_metrics = {
            'auc_score': auc_score,
            'accuracy': report['accuracy'],
            'precision': report.get('1', {}).get('precision', 0),
            'recall': report.get('1', {}).get('recall', 0),
            'f1_score': report.get('1', {}).get('f1-score', 0),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        return training_metrics
    
    def predict_failure(self, integration_features: IntegrationFeature) -> FailurePrediction:
        """
        Predict the probability of integration failure
        
        Args:
            integration_features: IntegrationFeature object with current characteristics
            
        Returns:
            FailurePrediction object with prediction results
        """
        if not self.is_trained:
            # If not trained, return a default prediction
            return FailurePrediction(
                failure_probability=0.1,  # Conservative default
                risk_level=RiskLevel.LOW,
                failure_type=None,
                confidence=0.5,
                contributing_factors=["Model not trained yet"],
                recommended_actions=["Train model with historical data"]
            )
        
        # Prepare features
        X = self.prepare_features(integration_features)
        X_scaled = self.scaler.transform(X)
        
        # Get prediction probability
        failure_prob = self.model.predict_proba(X_scaled)[0][1]
        
        # Determine risk level
        risk_level = self._get_risk_level(failure_prob)
        
        # Identify contributing factors
        contributing_factors = self._identify_contributing_factors(integration_features)
        
        # Generate recommended actions
        recommended_actions = self._generate_recommended_actions(
            integration_features, failure_prob, contributing_factors
        )
        
        # Determine likely failure type based on high-risk features
        failure_type = self._predict_failure_type(integration_features, contributing_factors)
        
        return FailurePrediction(
            failure_probability=failure_prob,
            risk_level=risk_level,
            failure_type=failure_type,
            confidence=0.8,  # Model confidence
            contributing_factors=contributing_factors,
            recommended_actions=recommended_actions
        )
    
    def _get_risk_level(self, probability: float) -> RiskLevel:
        """Determine risk level from failure probability"""
        for risk_level, (low, high) in self.risk_thresholds.items():
            if low <= probability < high:
                return risk_level
        return RiskLevel.CRITICAL  # For probability >= 0.8
    
    def _identify_contributing_factors(self, features: IntegrationFeature) -> List[str]:
        """Identify factors that contribute to failure risk"""
        factors = []
        
        # High data volumes
        if features.source_data_size_mb > 1000 or features.dest_data_size_mb > 1000:  # More than 1GB
            factors.append("High data volume")
        
        # High transformation complexity
        if features.transformation_count > 10 or features.transformation_complexity > 0.7:
            factors.append("High transformation complexity")
        
        # Connection instability
        if features.source_connection_stability < 0.8 or features.dest_connection_stability < 0.8:
            factors.append("Unstable connections")
        
        # Resource constraints
        if features.system_cpu_utilization > 0.8:
            factors.append("High CPU utilization")
        if features.system_memory_available_gb < 2.0:  # Less than 2GB
            factors.append("Low memory availability")
        
        # Historical failure patterns
        if features.recent_failure_count > 2:
            factors.append("Recent failure history")
        
        # High load frequency
        if features.load_frequency_per_day > 10:
            factors.append("High frequency load")
        
        # Network issues
        if features.network_latency_ms > 100:  # More than 100ms
            factors.append("High network latency")
        
        if not factors:
            factors.append("All risk factors within acceptable ranges")
        
        return factors
    
    def _generate_recommended_actions(self, features: IntegrationFeature, 
                                    failure_prob: float, 
                                    contributing_factors: List[str]) -> List[str]:
        """Generate recommended actions based on risk factors"""
        actions = []
        
        if failure_prob > 0.5:
            actions.append("Consider scheduling during off-peak hours")
            actions.append("Monitor system resources closely during execution")
        
        # Resource-related actions
        if features.system_cpu_utilization > 0.8:
            actions.append("Scale up system resources or optimize queries")
        if features.system_memory_available_gb < 2.0:
            actions.append("Increase available memory or process data in smaller batches")
        
        # Connection-related actions
        if features.source_connection_stability < 0.8:
            actions.append("Implement retry logic for source connections")
        if features.dest_connection_stability < 0.8:
            actions.append("Implement retry logic for destination connections")
        
        # High volume actions
        if features.source_data_size_mb > 1000 or features.dest_data_size_mb > 1000:
            actions.append("Consider implementing batch processing")
            actions.append("Optimize data loading techniques")
        
        # Historical issues
        if features.recent_failure_count > 2:
            actions.append("Investigate root cause of recent failures")
            actions.append("Consider adding validation checks")
        
        # Network-related actions
        if features.network_latency_ms > 100:
            actions.append("Optimize network configuration or use local staging")
        
        # Default actions
        if not actions:
            actions.extend([
                "Continue with current configuration",
                "Monitor for any anomalies during execution"
            ])
        
        return actions
    
    def _predict_failure_type(self, features: IntegrationFeature, 
                            contributing_factors: List[str]) -> Optional[FailureType]:
        """Predict the most likely type of failure based on features"""
        # Determine failure type based on the most significant risk factors
        if features.system_cpu_utilization > 0.9 or features.system_memory_available_gb < 1.0:
            return FailureType.RESOURCE_EXHAUSTION
        
        if features.network_latency_ms > 200:
            return FailureType.NETWORK_ERROR
        
        if features.source_connection_stability < 0.7 or features.dest_connection_stability < 0.7:
            return FailureType.CONNECTION_ERROR
        
        if features.transformation_complexity > 0.8 or features.custom_script_count > 3:
            return FailureType.TRANSFORMATION_ERROR
        
        if features.recent_failure_count > 3 and 'Recent failure history' in contributing_factors:
            return FailureType.VALIDATION_ERROR  # Assuming validation errors based on history
        
        # Default to timeout if high volume and high resource usage
        if (features.source_data_size_mb > 500 and features.system_cpu_utilization > 0.7):
            return FailureType.TIMEOUT_ERROR
        
        return None
    
    def save_model(self, filepath: str):
        """Save the trained model to a file"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained,
            'feature_columns': self.feature_columns
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """Load a trained model from a file"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.is_trained = model_data['is_trained']
        self.feature_columns = model_data['feature_columns']


class IntegrationFailurePredictionSystem:
    """
    Main system for predicting data integration failures
    """
    
    def __init__(self):
        self.predictor = IntegrationFailurePredictor()
        self.prediction_history: List[Tuple[IntegrationFeature, FailurePrediction]] = []
    
    def train_predictor(self, historical_features: List[IntegrationFeature], 
                       failure_labels: List[bool]) -> Dict[str, Any]:
        """
        Train the failure prediction model with historical data
        
        Args:
            historical_features: List of IntegrationFeature objects from past integrations
            failure_labels: List of boolean values indicating if failure occurred
            
        Returns:
            Dictionary with training metrics
        """
        return self.predictor.train_model(historical_features, failure_labels)
    
    def predict_failure(self, integration_features: IntegrationFeature) -> FailurePrediction:
        """
        Predict if the upcoming integration is likely to fail
        
        Args:
            integration_features: IntegrationFeature object with current characteristics
            
        Returns:
            FailurePrediction object with prediction results
        """
        prediction = self.predictor.predict_failure(integration_features)
        
        # Store in history
        self.prediction_history.append((integration_features, prediction))
        
        return prediction
    
    def get_prediction_insights(self) -> Dict[str, Any]:
        """Get insights from the prediction history"""
        if not self.prediction_history:
            return {"message": "No predictions made yet"}
        
        insights = {
            "total_predictions": len(self.prediction_history),
            "high_risk_predictions": 0,
            "critical_risk_predictions": 0,
            "average_failure_probability": 0.0,
            "most_common_risk_factors": {},
            "recommended_actions_summary": {}
        }
        
        failure_probs = []
        risk_factors = []
        actions_taken = []
        
        for _, prediction in self.prediction_history:
            failure_probs.append(prediction.failure_probability)
            
            if prediction.risk_level == RiskLevel.HIGH:
                insights["high_risk_predictions"] += 1
            elif prediction.risk_level == RiskLevel.CRITICAL:
                insights["critical_risk_predictions"] += 1
            
            risk_factors.extend(prediction.contributing_factors)
            actions_taken.extend(prediction.recommended_actions)
        
        if failure_probs:
            insights["average_failure_probability"] = sum(failure_probs) / len(failure_probs)
        
        # Count most common factors
        factor_counts = {}
        for factor in risk_factors:
            factor_counts[factor] = factor_counts.get(factor, 0) + 1
        
        # Sort by count
        sorted_factors = sorted(factor_counts.items(), key=lambda x: x[1], reverse=True)
        insights["most_common_risk_factors"] = dict(sorted_factors[:10])  # Top 10
        
        # Count most common actions
        action_counts = {}
        for action in actions_taken:
            action_counts[action] = action_counts.get(action, 0) + 1
        
        sorted_actions = sorted(action_counts.items(), key=lambda x: x[1], reverse=True)
        insights["recommended_actions_summary"] = dict(sorted_actions[:10])  # Top 10
        
        return insights
    
    def generate_prediction_report(self, prediction: FailurePrediction, 
                                 integration_features: Optional[IntegrationFeature] = None) -> str:
        """Generate a human-readable prediction report"""
        report = []
        report.append("Integration Failure Prediction Report")
        report.append("=" * 38)
        
        report.append(f"Failure Probability: {prediction.failure_probability:.2%}")
        report.append(f"Risk Level: {prediction.risk_level.value.upper()}")
        report.append(f"Confidence: {prediction.confidence:.2%}")
        
        if prediction.failure_type:
            report.append(f"Likely Failure Type: {prediction.failure_type.value}")
        
        report.append("")
        report.append("Contributing Risk Factors:")
        report.append("-" * 25)
        for factor in prediction.contributing_factors:
            report.append(f"• {factor}")
        
        report.append("")
        report.append("Recommended Actions:")
        report.append("-" * 18)
        for action in prediction.recommended_actions:
            report.append(f"• {action}")
        
        if integration_features:
            report.append("")
            report.append("Integration Characteristics:")
            report.append("-" * 25)
            report.append(f"Source Data Size: {integration_features.source_data_size_mb} MB")
            report.append(f"Transformation Count: {integration_features.transformation_count}")
            report.append(f"System CPU Utilization: {integration_features.system_cpu_utilization:.1%}")
            report.append(f"Historical Success Rate: {integration_features.historical_success_rate:.1%}")
        
        return "\n".join(report)
    
    def save_prediction_model(self, filepath: str):
        """Save the prediction model"""
        self.predictor.save_model(filepath)
    
    def load_prediction_model(self, filepath: str):
        """Load the prediction model"""
        self.predictor.load_model(filepath)


def generate_sample_data(num_samples: int = 1000) -> Tuple[List[IntegrationFeature], List[bool]]:
    """
    Generate sample data for training the model
    This simulates real-world integration characteristics and outcomes
    """
    features_list = []
    labels = []
    
    for _ in range(num_samples):
        # Randomly determine if this integration would fail (about 20% failure rate in our sample)
        should_fail = np.random.random() < 0.2
        
        # Generate features with realistic ranges
        features = IntegrationFeature(
            # Source characteristics
            source_data_size_mb=np.random.uniform(1, 5000),  # 1MB to 5GB
            source_record_count=np.random.randint(100, 1000000),
            source_complexity_score=np.random.uniform(0.1, 1.0),
            source_availability_score=np.random.uniform(0.5, 1.0),
            source_connection_stability=np.random.uniform(0.3, 1.0),
            
            # Destination characteristics
            dest_data_size_mb=np.random.uniform(1, 5000),
            dest_record_count=np.random.randint(100, 1000000),
            dest_complexity_score=np.random.uniform(0.1, 1.0),
            dest_availability_score=np.random.uniform(0.5, 1.0),
            dest_connection_stability=np.random.uniform(0.3, 1.0),
            
            # Transformation characteristics
            transformation_count=np.random.randint(0, 20),
            transformation_complexity=np.random.uniform(0.1, 1.0),
            custom_script_count=np.random.randint(0, 10),
            
            # Historical performance
            historical_success_rate=np.random.uniform(0.3, 1.0),
            avg_execution_time=np.random.uniform(1, 3600),  # 1 second to 1 hour
            max_execution_time=np.random.uniform(10, 7200),  # 10 seconds to 2 hours
            recent_failure_count=np.random.randint(0, 10),
            last_failure_days_ago=np.random.randint(0, 30),
            
            # System resources
            system_cpu_utilization=np.random.uniform(0.1, 0.99),
            system_memory_available_gb=np.random.uniform(1, 32),  # 1-32 GB
            system_disk_space_available_gb=np.random.uniform(10, 1000),  # 10-1000 GB
            network_latency_ms=np.random.uniform(1, 500),  # 1-500 ms
            
            # Time-based factors
            hour_of_day=np.random.randint(0, 24),
            day_of_week=np.random.randint(0, 7),
            is_weekend=np.random.choice([True, False]),
            is_business_hours=np.random.choice([True, False], p=[0.7, 0.3]),
            load_frequency_per_day=np.random.uniform(0.1, 100)  # 0.1 to 100 loads per day
        )
        
        # Adjust likelihood of failure based on high-risk features
        risk_score = 0
        if features.source_data_size_mb > 2000: risk_score += 0.3
        if features.transformation_count > 10: risk_score += 0.2
        if features.system_cpu_utilization > 0.8: risk_score += 0.2
        if features.system_memory_available_gb < 4: risk_score += 0.2
        if features.network_latency_ms > 200: risk_score += 0.1
        if features.historical_success_rate < 0.6: risk_score += 0.3
        
        # Sometimes flip the failure status based on risk score
        if risk_score > 0.5:
            should_fail = np.random.random() < risk_score
        elif risk_score < 0.1:
            should_fail = np.random.random() < 0.05  # Very low failure chance for low-risk
        
        features_list.append(features)
        labels.append(should_fail)
    
    return features_list, labels


def main():
    """
    Main function to demonstrate the Integration Failure Prediction system
    """
    print("Initializing Integration Failure Prediction System...")
    
    # Initialize the system
    prediction_system = IntegrationFailurePredictionSystem()
    
    print("\n--- Generating Sample Training Data ---")
    # Generate sample data for training
    features_list, labels = generate_sample_data(2000)
    print(f"Generated {len(features_list)} samples with {sum(labels)} failures (simulated)")
    
    print("\n--- Training the Prediction Model ---")
    # Train the model
    training_metrics = prediction_system.train_predictor(features_list, labels)
    print(f"Training completed with metrics:")
    print(f"  AUC Score: {training_metrics['auc_score']:.3f}")
    print(f"  Accuracy: {training_metrics['accuracy']:.3f}")
    print(f"  Precision: {training_metrics['precision']:.3f}")
    print(f"  Recall: {training_metrics['recall']:.3f}")
    
    print("\n--- Making Predictions on New Integrations ---")
    
    # Example 1: High-risk integration
    high_risk_features = IntegrationFeature(
        source_data_size_mb=3500,  # 3.5GB
        source_record_count=2500000,
        source_complexity_score=0.9,
        source_availability_score=0.6,
        source_connection_stability=0.4,  # Unstable
        dest_data_size_mb=3500,
        dest_record_count=2500000,
        dest_complexity_score=0.8,
        dest_availability_score=0.5,
        dest_connection_stability=0.3,  # Unstable
        transformation_count=15,
        transformation_complexity=0.85,
        custom_script_count=7,
        historical_success_rate=0.4,  # Poor history
        avg_execution_time=1800,  # 30 minutes
        max_execution_time=3600,  # 1 hour
        recent_failure_count=8,  # Many recent failures
        last_failure_days_ago=2,
        system_cpu_utilization=0.92,  # High CPU usage
        system_memory_available_gb=2.5,  # Low memory
        system_disk_space_available_gb=25,  # Limited disk space
        network_latency_ms=250,  # High latency
        hour_of_day=13,  # During business hours
        day_of_week=2,  # Wednesday
        is_weekend=False,
        is_business_hours=True,
        load_frequency_per_day=15  # High frequency
    )
    
    print("\nExample 1: High-risk integration")
    high_risk_prediction = prediction_system.predict_failure(high_risk_features)
    print(f"Failure probability: {high_risk_prediction.failure_probability:.2%}")
    print(f"Risk level: {high_risk_prediction.risk_level.value}")
    print(f"Contributing factors: {len(high_risk_prediction.contributing_factors)}")
    print(f"Recommended actions: {len(high_risk_prediction.recommended_actions)}")
    
    # Example 2: Low-risk integration
    low_risk_features = IntegrationFeature(
        source_data_size_mb=50,  # 50MB
        source_record_count=50000,
        source_complexity_score=0.3,
        source_availability_score=0.95,
        source_connection_stability=0.98,
        dest_data_size_mb=50,
        dest_record_count=50000,
        dest_complexity_score=0.2,
        dest_availability_score=0.9,
        dest_connection_stability=0.95,
        transformation_count=2,
        transformation_complexity=0.2,
        custom_script_count=0,
        historical_success_rate=0.98,  # Great history
        avg_execution_time=60,  # 1 minute
        max_execution_time=120,  # 2 minutes
        recent_failure_count=0,  # No recent failures
        last_failure_days_ago=120,
        system_cpu_utilization=0.35,  # Moderate CPU usage
        system_memory_available_gb=16,  # Good memory
        system_disk_space_available_gb=500,  # Good disk space
        network_latency_ms=15,  # Low latency
        hour_of_day=2,  # Off-peak hours
        day_of_week=6,  # Sunday
        is_weekend=True,
        is_business_hours=False,
        load_frequency_per_day=1  # Low frequency
    )
    
    print("\nExample 2: Low-risk integration")
    low_risk_prediction = prediction_system.predict_failure(low_risk_features)
    print(f"Failure probability: {low_risk_prediction.failure_probability:.2%}")
    print(f"Risk level: {low_risk_prediction.risk_level.value}")
    print(f"Contributing factors: {len(low_risk_prediction.contributing_factors)}")
    print(f"Recommended actions: {len(low_risk_prediction.recommended_actions)}")
    
    # Generate detailed report for the high-risk case
    print("\n" + "="*60)
    print("DETAILED PREDICTION REPORT (High-Risk Case)")
    print("="*60)
    report = prediction_system.generate_prediction_report(high_risk_prediction, high_risk_features)
    print(report)
    
    # Show prediction insights
    print("\n" + "="*60)
    print("PREDICTION INSIGHTS")
    print("="*60)
    insights = prediction_system.get_prediction_insights()
    print(f"Total predictions made: {insights['total_predictions']}")
    print(f"High risk predictions: {insights['high_risk_predictions']}")
    print(f"Critical risk predictions: {insights['critical_risk_predictions']}")
    print(f"Average failure probability: {insights['average_failure_probability']:.2%}")
    print(f"Most common risk factors: {list(insights['most_common_risk_factors'].keys())[:5]}")
    
    # Save the model
    prediction_system.save_prediction_model("integration_failure_model.pkl")
    print(f"\nPrediction model saved to 'integration_failure_model.pkl'")
    
    print("\nIntegration Failure Prediction system successfully implemented!")
    print("The system can predict potential integration failures based on various risk factors.")


if __name__ == "__main__":
    main()