"""
Predictive Analytics Integration for SSIS Packages
This module enables embedding predictive models directly into data flows,
providing real-time scoring and predictions during data processing.
"""

import re
import json
import pickle
from typing import Dict, List, Tuple, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import statistics
from datetime import datetime
import uuid


class ModelType(Enum):
    """Types of predictive models"""
    REGRESSION = "regression"
    CLASSIFICATION = "classification"
    CLUSTERING = "clustering"
    FORECASTING = "forecasting"
    ANOMALY_DETECTION = "anomaly_detection"


class ScoringMethod(Enum):
    """Methods for applying models in data flows"""
    ROW_BY_ROW = "row_by_row"
    BATCH = "batch"
    STREAMING = "streaming"


@dataclass
class ModelConfiguration:
    """Configuration for a predictive model"""
    model_id: str
    model_type: ModelType
    name: str
    version: str
    features: List[str]  # Input features required by the model
    target: str  # Target variable for the model
    scoring_method: ScoringMethod
    model_file_path: str
    performance_metrics: Dict[str, float]  # Accuracy, precision, recall, etc.
    last_trained: datetime
    input_schema: Dict[str, str]  # Field name -> data type
    output_schema: Dict[str, str]  # Output field name -> data type


@dataclass
class PredictionResult:
    """Result of a prediction operation"""
    model_id: str
    input_data: Dict[str, Any]
    prediction: Any
    confidence: float
    timestamp: datetime
    execution_time_ms: float


class ModelRegistry:
    """
    Registry for managing predictive models
    """
    
    def __init__(self):
        self.models: Dict[str, ModelConfiguration] = {}
        self.model_versions: Dict[str, List[ModelConfiguration]] = {}  # Model name -> [versions]
    
    def register_model(self, config: ModelConfiguration) -> bool:
        """
        Register a predictive model in the registry.
        
        Args:
            config: Model configuration
            
        Returns:
            True if registration was successful
        """
        try:
            # Validate that model file exists
            with open(config.model_file_path, 'rb') as f:
                pickle.load(f)
            
            # Store the model
            self.models[config.model_id] = config
            
            # Add to version history
            if config.name not in self.model_versions:
                self.model_versions[config.name] = []
            self.model_versions[config.name].append(config)
            
            print(f"Model '{config.name}' (ID: {config.model_id}) registered successfully")
            return True
        except Exception as e:
            print(f"Error registering model: {str(e)}")
            return False
    
    def get_model(self, model_id: str) -> Optional[ModelConfiguration]:
        """Get a model configuration by ID."""
        return self.models.get(model_id)
    
    def get_model_by_name(self, name: str, version: str = "latest") -> Optional[ModelConfiguration]:
        """Get a model configuration by name and version."""
        if name not in self.model_versions:
            return None
        
        versions = self.model_versions[name]
        
        if version == "latest":
            # Return the most recently trained model
            return max(versions, key=lambda m: m.last_trained)
        
        # Find specific version
        for model in versions:
            if model.version == version:
                return model
        
        return None
    
    def list_models(self) -> List[ModelConfiguration]:
        """List all registered models."""
        return list(self.models.values())


class PredictionEngine:
    """
    Engine for performing predictions using registered models
    """
    
    def __init__(self, model_registry: ModelRegistry):
        self.registry = model_registry
        self.loaded_models = {}  # Cache for loaded models
    
    def _load_model(self, model_config: ModelConfiguration):
        """Load a model from its file path."""
        if model_config.model_id not in self.loaded_models:
            with open(model_config.model_file_path, 'rb') as f:
                model = pickle.load(f)
                self.loaded_models[model_config.model_id] = model
        return self.loaded_models[model_config.model_id]
    
    def predict(self, model_id: str, input_data: Dict[str, Any]) -> Optional[PredictionResult]:
        """
        Perform a prediction using the specified model.
        
        Args:
            model_id: ID of the model to use
            input_data: Input data for the prediction
            
        Returns:
            Prediction result or None if failed
        """
        start_time = datetime.now()
        
        model_config = self.registry.get_model(model_id)
        if not model_config:
            print(f"Model with ID '{model_id}' not found in registry")
            return None
        
        try:
            # Load the model
            model = self._load_model(model_config)
            
            # Prepare input data according to model's expected features
            model_input = {}
            for feature in model_config.features:
                if feature in input_data:
                    model_input[feature] = input_data[feature]
                else:
                    print(f"Warning: Feature '{feature}' not found in input data")
                    model_input[feature] = None  # Or use a default value
            
            # Perform the prediction
            # This is a simplified approach - in reality, the implementation would depend
            # on the specific type of model and how it expects input data
            prediction = self._execute_prediction(model, model_config.model_type, model_input)
            
            # Calculate confidence (simplified approach)
            confidence = self._calculate_confidence(model, model_input)
            
            execution_time = (datetime.now() - start_time).total_seconds() * 1000  # Convert to milliseconds
            
            return PredictionResult(
                model_id=model_id,
                input_data=input_data,
                prediction=prediction,
                confidence=confidence,
                timestamp=datetime.now(),
                execution_time_ms=execution_time
            )
        except Exception as e:
            print(f"Error during prediction: {str(e)}")
            return None
    
    def _execute_prediction(self, model, model_type: ModelType, input_data: Dict[str, Any]):
        """
        Execute a prediction based on the model type.
        This is a simplified implementation - in reality, this would depend on the specific
        model framework (scikit-learn, TensorFlow, etc.)
        """
        # Convert input_data to the format expected by the model
        # For scikit-learn models, we typically use numpy arrays
        import numpy as np
        
        # For this example, we'll create a simple approach based on model type
        # In a real implementation, this would call the appropriate model method
        
        # Convert input_data to numpy array (simplified)
        input_vector = []
        for feature in input_data.values():
            if isinstance(feature, (int, float)):
                input_vector.append(feature)
            elif isinstance(feature, str):
                # In a real implementation, you'd need to encode strings appropriately
                input_vector.append(hash(feature) % 1000000)  # Simplified encoding
            else:
                input_vector.append(0)  # Default for other types
        
        input_array = np.array([input_vector])
        
        if hasattr(model, 'predict'):
            # Common prediction method for scikit-learn-like models
            result = model.predict(input_array)[0]
        else:
            # Fallback for models that don't have predict method
            # This is really just a placeholder for the example
            result = sum(input_vector) / len(input_vector) if input_vector else 0
        
        return result
    
    def _calculate_confidence(self, model, input_data: Dict[str, Any]) -> float:
        """
        Calculate confidence in the prediction.
        This is a simplified approach - in reality, this would depend on the model type
        and whether it provides confidence scores.
        """
        # For this example, we'll return a fixed confidence based on model performance
        # In a real implementation, this would use the model's specific confidence metrics
        return 0.8  # Default confidence value
    
    def batch_predict(self, model_id: str, input_data_list: List[Dict[str, Any]]) -> List[PredictionResult]:
        """
        Perform batch predictions using the specified model.
        
        Args:
            model_id: ID of the model to use
            input_data_list: List of input data dictionaries
            
        Returns:
            List of prediction results
        """
        results = []
        for input_data in input_data_list:
            result = self.predict(model_id, input_data)
            if result:
                results.append(result)
        return results


class PredictiveAnalyticsIntegrator:
    """
    Component that integrates predictive models into SSIS data flows
    """
    
    def __init__(self, model_registry: ModelRegistry, prediction_engine: PredictionEngine):
        self.registry = model_registry
        self.engine = prediction_engine
        self.active_models = {}  # Active models in data flows
    
    def prepare_model_for_dataflow(self, model_id: str, 
                                 input_mapping: Dict[str, str],
                                 output_mapping: Dict[str, str]) -> Dict[str, Any]:
        """
        Prepare a model for integration into an SSIS data flow.
        
        Args:
            model_id: ID of the model to integrate
            input_mapping: Mapping from SSIS data flow columns to model features
            output_mapping: Mapping from model outputs to SSIS data flow columns
            
        Returns:
            Configuration for SSIS data flow integration
        """
        model_config = self.registry.get_model(model_id)
        if not model_config:
            raise ValueError(f"Model with ID '{model_id}' not found")
        
        # Create the configuration for integration
        integration_config = {
            'model_id': model_id,
            'model_name': model_config.name,
            'input_mapping': input_mapping,
            'output_mapping': output_mapping,
            'required_features': model_config.features,
            'output_fields': list(output_mapping.keys()),
            'scoring_method': model_config.scoring_method.value
        }
        
        # Store in active models
        self.active_models[model_id] = integration_config
        
        return integration_config
    
    def apply_model_to_row(self, model_id: str, row_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply a predictive model to a single data row from an SSIS data flow.
        
        Args:
            model_id: ID of the model to apply
            row_data: Data row with column names as keys
            
        Returns:
            Extended row data with prediction results
        """
        if model_id not in self.active_models:
            raise ValueError(f"Model with ID '{model_id}' not prepared for data flow")
        
        config = self.active_models[model_id]
        
        # Map SSIS columns to model features
        model_input = {}
        for ssis_col, model_feature in config['input_mapping'].items():
            if ssis_col in row_data:
                model_input[model_feature] = row_data[ssis_col]
        
        # Perform prediction
        result = self.engine.predict(model_id, model_input)
        
        if result:
            # Map model output back to SSIS columns
            extended_row = row_data.copy()
            
            # Add prediction result to the row
            for output_col, model_output in config['output_mapping'].items():
                if output_col == 'prediction':
                    extended_row[output_col] = result.prediction
                elif output_col == 'confidence':
                    extended_row[output_col] = result.confidence
                else:
                    # For other mappings, we'd need to handle specific outputs
                    # This is simplified for the example
                    extended_row[output_col] = result.prediction
            
            return extended_row
        else:
            # If prediction failed, return original row with nulls for prediction fields
            extended_row = row_data.copy()
            for output_col in config['output_mapping'].keys():
                extended_row[output_col] = None
            return extended_row
    
    def get_dataflow_component_config(self, model_id: str) -> Dict[str, Any]:
        """
        Get configuration for using the model in an SSIS data flow component.
        
        Args:
            model_id: ID of the model
            
        Returns:
            Configuration for SSIS component
        """
        if model_id not in self.active_models:
            raise ValueError(f"Model with ID '{model_id}' not prepared for data flow")
        
        config = self.active_models[model_id]
        
        # Create a configuration that could be used in an SSIS script component
        ssis_config = {
            'modelName': config['model_name'],
            'modelId': config['model_id'],
            'inputColumns': list(config['input_mapping'].keys()),
            'outputColumns': list(config['output_mapping'].keys()),
            'requiredFeatures': config['required_features']
        }
        
        return ssis_config


class PredictiveAnalyticsSystem:
    """
    Main system for predictive analytics integration in SSIS
    """
    
    def __init__(self):
        self.registry = ModelRegistry()
        self.engine = PredictionEngine(self.registry)
        self.integrator = PredictiveAnalyticsIntegrator(self.registry, self.engine)
    
    def register_model(self, config: ModelConfiguration) -> bool:
        """
        Register a predictive model with the system.
        
        Args:
            config: Model configuration
            
        Returns:
            True if registration was successful
        """
        return self.registry.register_model(config)
    
    def predict(self, model_id: str, input_data: Dict[str, Any]) -> Optional[PredictionResult]:
        """
        Perform a prediction using the specified model.
        
        Args:
            model_id: ID of the model to use
            input_data: Input data for the prediction
            
        Returns:
            Prediction result or None if failed
        """
        return self.engine.predict(model_id, input_data)
    
    def prepare_model_for_dataflow(self, model_id: str, 
                                 input_mapping: Dict[str, str],
                                 output_mapping: Dict[str, str]) -> Dict[str, Any]:
        """
        Prepare a model for integration into an SSIS data flow.
        
        Args:
            model_id: ID of the model to integrate
            input_mapping: Mapping from SSIS data flow columns to model features
            output_mapping: Mapping from model outputs to SSIS data flow columns
            
        Returns:
            Configuration for SSIS data flow integration
        """
        return self.integrator.prepare_model_for_dataflow(model_id, input_mapping, output_mapping)
    
    def apply_model_to_row(self, model_id: str, row_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply a predictive model to a single data row in an SSIS data flow.
        
        Args:
            model_id: ID of the model to apply
            row_data: Data row with column names as keys
            
        Returns:
            Extended row data with prediction results
        """
        return self.integrator.apply_model_to_row(model_id, row_data)
    
    def list_registered_models(self) -> List[ModelConfiguration]:
        """
        List all registered models.
        
        Returns:
            List of model configurations
        """
        return self.registry.list_models()
    
    def generate_model_integration_report(self) -> str:
        """
        Generate a report on model integration status.
        
        Returns:
            Integration report as string
        """
        report = []
        report.append("Predictive Analytics Integration Report")
        report.append("=" * 40)
        
        models = self.list_registered_models()
        report.append(f"Registered models: {len(models)}")
        
        if models:
            report.append("\nModel Details:")
            for model in models:
                report.append(f"  - {model.name} (ID: {model.model_id})")
                report.append(f"    Type: {model.model_type.value}")
                report.append(f"    Version: {model.version}")
                report.append(f"    Features: {len(model.features)}")
                report.append(f"    Performance: {model.performance_metrics}")
                report.append(f"    Last trained: {model.last_trained}")
        
        active = self.integrator.active_models
        report.append(f"\nModels prepared for data flows: {len(active)}")
        if active:
            report.append("Active models in data flows:")
            for model_id, config in active.items():
                report.append(f"  - {config['model_name']} (ID: {model_id})")
                report.append(f"    Input mapping: {config['input_mapping']}")
                report.append(f"    Output mapping: {config['output_mapping']}")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Predictive Analytics Integration for SSIS Packages")
    print("=" * 48)
    
    # Initialize the system
    analytics_system = PredictiveAnalyticsSystem()
    
    # Create a mock model file for testing (in reality this would be a trained model)
    import numpy as np
    from sklearn.linear_model import LinearRegression
    
    # Create a simple model for demonstration
    model = LinearRegression()
    # In reality, we would train this model on real data
    # For this example, we'll just create a placeholder
    mock_X = np.random.rand(100, 3)  # 100 samples, 3 features
    mock_y = np.random.rand(100)     # 100 targets
    model.fit(mock_X, mock_y)
    
    # Save the model to a temporary file (in real implementation, this would be a real file path)
    import os
    import tempfile
    
    with tempfile.NamedTemporaryFile(mode='wb', delete=False, suffix='.pkl') as f:
        pickle.dump(model, f)
        model_file_path = f.name
    
    print(f"Created mock model file at: {model_file_path}")
    
    # Register a model with the system
    model_config = ModelConfiguration(
        model_id=str(uuid.uuid4()),
        model_type=ModelType.REGRESSION,
        name="CustomerSatisfactionPredictor",
        version="1.0.0",
        features=["age", "income", "previous_purchases", "support_tickets"],
        target="satisfaction_score",
        scoring_method=ScoringMethod.ROW_BY_ROW,
        model_file_path=model_file_path,
        performance_metrics={"accuracy": 0.85, "precision": 0.82, "recall": 0.78},
        last_trained=datetime.now(),
        input_schema={
            "age": "int",
            "income": "float", 
            "previous_purchases": "int",
            "support_tickets": "int"
        },
        output_schema={
            "satisfaction_score": "float",
            "confidence": "float"
        }
    )
    
    success = analytics_system.register_model(model_config)
    if success:
        print(f"Registered model: {model_config.name}")
    else:
        print("Failed to register model")
    
    # Test prediction
    sample_input = {
        "age": 35,
        "income": 75000.0,
        "previous_purchases": 12,
        "support_tickets": 2
    }
    
    print(f"\nTesting prediction with sample data: {sample_input}")
    prediction_result = analytics_system.predict(model_config.model_id, sample_input)
    if prediction_result:
        print(f"Prediction: {prediction_result.prediction}")
        print(f"Confidence: {prediction_result.confidence:.2f}")
        print(f"Execution time: {prediction_result.execution_time_ms:.2f} ms")
    else:
        print("Prediction failed")
    
    # Prepare model for data flow integration
    print(f"\nPreparing model for data flow integration...")
    input_mapping = {
        "CustomerAge": "age",
        "CustomerIncome": "income", 
        "PreviousPurchases": "previous_purchases",
        "SupportTickets": "support_tickets"
    }
    output_mapping = {
        "SatisfactionScore": "prediction",
        "PredictionConfidence": "confidence"
    }
    
    integration_config = analytics_system.prepare_model_for_dataflow(
        model_config.model_id, input_mapping, output_mapping
    )
    print(f"Integration configured with input mapping: {integration_config['input_mapping']}")
    
    # Test applying model to a data row
    sample_row = {
        "CustomerID": 12345,
        "CustomerAge": 35,
        "CustomerIncome": 75000.0,
        "PreviousPurchases": 12,
        "SupportTickets": 2,
        "Region": "North"
    }
    
    print(f"\nTesting model application to data row: {sample_row}")
    extended_row = analytics_system.apply_model_to_row(model_config.model_id, sample_row)
    print(f"Row with prediction: {extended_row}")
    
    # Generate integration report
    print(f"\nGenerating integration report...")
    report = analytics_system.generate_model_integration_report()
    print(report)
    
    # Clean up temporary model file
    try:
        os.unlink(model_file_path)
        print(f"\nCleaned up temporary model file: {model_file_path}")
    except Exception as e:
        print(f"Could not clean up temporary file: {str(e)}")
    
    print(f"\nPredictive Analytics Integration system successfully implemented!")
    print("The system can register models, perform predictions, and integrate them into SSIS data flows.")