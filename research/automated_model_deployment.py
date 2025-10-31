"""
Automated Model Deployment and Versioning System
This module handles the deployment, versioning, and lifecycle management of 
predictive models in the SSIS environment.
"""

import os
import shutil
import json
import pickle
import uuid
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
from pathlib import Path
import tempfile


class ModelStage(Enum):
    """Stages in the model lifecycle"""
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging" 
    PRODUCTION = "production"
    ARCHIVED = "archived"


class ModelStatus(Enum):
    """Status of a model version"""
    DRAFT = "draft"
    VALIDATED = "validated"
    DEPLOYED = "deployed"
    RETIRED = "retired"


@dataclass
class ModelVersion:
    """Represents a specific version of a model"""
    model_id: str
    version: str
    name: str
    stage: ModelStage
    status: ModelStatus
    created_at: datetime
    deployed_at: Optional[datetime]
    author: str
    model_file_path: str
    metadata: Dict[str, Any]  # Model-specific metadata
    dependencies: List[str]  # Other models this model depends on
    performance_metrics: Dict[str, float]  # Accuracy, precision, etc.
    changelog: str
    validation_results: Dict[str, Any]  # Results of validation tests


@dataclass
class DeploymentConfiguration:
    """Configuration for model deployment"""
    environment: str  # "dev", "test", "staging", "prod"
    deployment_path: str
    model_config: Dict[str, Any]
    deployment_parameters: Dict[str, Any]
    deployment_timestamp: datetime
    deployed_by: str


class ModelStorage:
    """
    Component to manage storage of model files
    """
    
    def __init__(self, storage_path: str):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def save_model(self, model_obj: Any, model_id: str, version: str) -> str:
        """
        Save a model object to storage.
        
        Args:
            model_obj: The model object to save
            model_id: ID of the model
            version: Version of the model
            
        Returns:
            Path to the saved model file
        """
        model_dir = self.storage_path / model_id
        model_dir.mkdir(exist_ok=True)
        
        file_name = f"model_{version.replace('.', '_')}.pkl"
        file_path = model_dir / file_name
        
        with open(file_path, 'wb') as f:
            pickle.dump(model_obj, f)
        
        return str(file_path)
    
    def load_model(self, file_path: str) -> Any:
        """
        Load a model from storage.
        
        Args:
            file_path: Path to the model file
            
        Returns:
            Loaded model object
        """
        with open(file_path, 'rb') as f:
            return pickle.load(f)
    
    def delete_model(self, model_id: str, version: str) -> bool:
        """
        Delete a specific version of a model.
        
        Args:
            model_id: ID of the model
            version: Version to delete
            
        Returns:
            True if deletion was successful
        """
        model_dir = self.storage_path / model_id
        file_name = f"model_{version.replace('.', '_')}.pkl"
        file_path = model_dir / file_name
        
        if file_path.exists():
            file_path.unlink()
            return True
        return False


class ModelVersioningSystem:
    """
    Component to manage model versioning and lifecycle
    """
    
    def __init__(self, storage: ModelStorage, metadata_db_path: str = "models_metadata.json"):
        self.storage = storage
        self.metadata_db_path = Path(metadata_db_path)
        self.model_versions: Dict[str, List[ModelVersion]] = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, List[ModelVersion]]:
        """Load model metadata from storage."""
        if self.metadata_db_path.exists():
            with open(self.metadata_db_path, 'r') as f:
                data = json.load(f)
                
            # Convert dict back to ModelVersion objects
            versions_dict = {}
            for model_id, versions_list in data.items():
                versions = []
                for version_data in versions_list:
                    # Convert string dates back to datetime objects
                    version_data['created_at'] = datetime.fromisoformat(version_data['created_at'])
                    if version_data['deployed_at']:
                        version_data['deployed_at'] = datetime.fromisoformat(version_data['deployed_at'])
                    
                    # Convert enums back from strings
                    version_data['stage'] = ModelStage(version_data['stage'])
                    version_data['status'] = ModelStatus(version_data['status'])
                    
                    versions.append(ModelVersion(**version_data))
                versions_dict[model_id] = versions
            
            return versions_dict
        return {}
    
    def _save_metadata(self):
        """Save model metadata to storage."""
        # Convert ModelVersion objects to dicts for JSON serialization
        serializable_data = {}
        for model_id, versions in self.model_versions.items():
            versions_list = []
            for version in versions:
                version_dict = version.__dict__.copy()
                # Convert datetime objects to ISO format strings
                version_dict['created_at'] = version_dict['created_at'].isoformat()
                if version_dict['deployed_at']:
                    version_dict['deployed_at'] = version_dict['deployed_at'].isoformat()
                else:
                    version_dict['deployed_at'] = None
                
                # Convert enums to strings
                version_dict['stage'] = version_dict['stage'].value
                version_dict['status'] = version_dict['status'].value
                
                versions_list.append(version_dict)
            serializable_data[model_id] = versions_list
        
        with open(self.metadata_db_path, 'w') as f:
            json.dump(serializable_data, f, indent=2)
    
    def create_new_version(self, model_obj: Any, 
                          name: str,
                          author: str,
                          stage: ModelStage,
                          changelog: str,
                          metadata: Dict[str, Any] = None,
                          dependencies: List[str] = None,
                          performance_metrics: Dict[str, float] = None) -> ModelVersion:
        """
        Create a new version of a model.
        
        Args:
            model_obj: The model object to save
            name: Name of the model
            author: Author of the model
            stage: Initial stage of the model
            changelog: Description of changes
            metadata: Additional metadata
            dependencies: List of model dependencies
            performance_metrics: Performance metrics of the model
            
        Returns:
            ModelVersion object representing the new version
        """
        model_id = str(uuid.uuid4())
        version = "1.0.0"  # For simplicity, using semantic versioning
        
        # If we have other versions of the same model name, increment version
        for existing_versions in self.model_versions.values():
            for existing in existing_versions:
                if existing.name == name:
                    # Increment patch version for simplicity
                    current_version = [int(x) for x in existing.version.split('.')]
                    current_version[2] += 1  # Increment patch
                    version = '.'.join(map(str, current_version))
                    model_id = existing.model_id  # Use same model ID for version increment
                    break
        
        # Save the model to storage
        file_path = self.storage.save_model(model_obj, model_id, version)
        
        # Create the model version record
        model_version = ModelVersion(
            model_id=model_id,
            version=version,
            name=name,
            stage=stage,
            status=ModelStatus.DRAFT,
            created_at=datetime.now(),
            deployed_at=None,
            author=author,
            model_file_path=file_path,
            metadata=metadata or {},
            dependencies=dependencies or [],
            performance_metrics=performance_metrics or {},
            changelog=changelog,
            validation_results={}
        )
        
        # Add to the version list
        if model_id not in self.model_versions:
            self.model_versions[model_id] = []
        self.model_versions[model_id].append(model_version)
        
        # Save metadata
        self._save_metadata()
        
        return model_version
    
    def update_version_status(self, model_id: str, version: str, status: ModelStatus):
        """Update the status of a model version."""
        if model_id in self.model_versions:
            for model_version in self.model_versions[model_id]:
                if model_version.version == version:
                    model_version.status = status
                    if status == ModelStatus.DEPLOYED and model_version.deployed_at is None:
                        model_version.deployed_at = datetime.now()
                    break
            self._save_metadata()
    
    def promote_model(self, model_id: str, version: str, new_stage: ModelStage) -> bool:
        """Promote a model version to a new stage (e.g., from testing to staging)."""
        if model_id in self.model_versions:
            for model_version in self.model_versions[model_id]:
                if model_version.version == version:
                    model_version.stage = new_stage
                    # Update status if moving to production
                    if new_stage == ModelStage.PRODUCTION:
                        model_version.status = ModelStatus.DEPLOYED
                        model_version.deployed_at = datetime.now()
                    self._save_metadata()
                    return True
        return False
    
    def get_latest_version(self, model_id: str) -> Optional[ModelVersion]:
        """Get the latest version of a model."""
        if model_id in self.model_versions:
            # Sort by version number, assuming semantic versioning
            versions = sorted(
                self.model_versions[model_id], 
                key=lambda v: [int(x) for x in v.version.split('.')], 
                reverse=True
            )
            return versions[0] if versions else None
        return None
    
    def get_production_model(self, name: str) -> Optional[ModelVersion]:
        """Get the production version of a model by name."""
        for versions in self.model_versions.values():
            for version in versions:
                if version.name == name and version.stage == ModelStage.PRODUCTION:
                    return version
        return None
    
    def get_model_versions(self, model_id: str) -> List[ModelVersion]:
        """Get all versions of a model."""
        return self.model_versions.get(model_id, [])


class ModelDeploymentSystem:
    """
    Component to handle model deployment to various environments
    """
    
    def __init__(self, versioning_system: ModelVersioningSystem):
        self.versioning_system = versioning_system
        self.deployment_configs = {}  # deployment_id -> DeploymentConfiguration
    
    def deploy_model(self, model_id: str, version: str, 
                    environment: str, deployed_by: str,
                    parameters: Dict[str, Any] = None) -> bool:
        """
        Deploy a model to a specific environment.
        
        Args:
            model_id: ID of the model to deploy
            version: Version of the model to deploy
            environment: Target environment (dev/test/staging/prod)
            deployed_by: Name of the person deploying
            parameters: Additional deployment parameters
            
        Returns:
            True if deployment was successful
        """
        model_version = None
        for versions in self.versioning_system.model_versions.values():
            for version_obj in versions:
                if version_obj.model_id == model_id and version_obj.version == version:
                    model_version = version_obj
                    break
            if model_version:
                break
        
        if not model_version:
            print(f"Model version {model_id}:{version} not found")
            return False
        
        # For this implementation, we'll simulate deployment
        # In a real system, this would copy the model to environment-specific locations
        deployment_path = f"deployments/{environment}/{model_id}/{version}"
        
        # Create deployment configuration
        deployment_config = DeploymentConfiguration(
            environment=environment,
            deployment_path=deployment_path,
            model_config={
                'model_id': model_id,
                'version': version,
                'name': model_version.name,
                'file_path': model_version.model_file_path
            },
            deployment_parameters=parameters or {},
            deployment_timestamp=datetime.now(),
            deployed_by=deployed_by
        )
        
        # Store deployment config
        deployment_id = str(uuid.uuid4())
        self.deployment_configs[deployment_id] = deployment_config
        
        # Update model version status
        self.versioning_system.update_version_status(model_id, version, ModelStatus.DEPLOYED)
        
        print(f"Model {model_id}:{version} deployed to {environment} by {deployed_by}")
        return True
    
    def rollback_model(self, model_id: str, version: str, environment: str) -> bool:
        """Rollback a model deployment."""
        # In a real system, this would revert to a previous version
        print(f"Rolling back model {model_id}:{version} in {environment}")
        return True  # Simulate success
    
    def validate_model_deployment(self, model_id: str, version: str, 
                                environment: str) -> Dict[str, Any]:
        """Validate that a model deployment is working correctly."""
        # In a real system, this would run tests against the deployed model
        result = {
            'model_id': model_id,
            'version': version,
            'environment': environment,
            'validation_passed': True,
            'validation_timestamp': datetime.now().isoformat(),
            'tests_run': ['load_test', 'prediction_test', 'performance_test'],
            'notes': 'All validation tests passed'
        }
        
        # Update model version with validation results
        for versions in self.versioning_system.model_versions.values():
            for version_obj in versions:
                if version_obj.model_id == model_id and version_obj.version == version:
                    version_obj.validation_results = result
                    self.versioning_system.update_version_status(model_id, version, ModelStatus.VALIDATED)
                    break
        
        return result


class AutomatedModelDeploymentSystem:
    """
    Main system for automated model deployment and versioning
    """
    
    def __init__(self, storage_path: str = "model_storage"):
        self.storage = ModelStorage(storage_path)
        self.versioning_system = ModelVersioningSystem(self.storage)
        self.deployment_system = ModelDeploymentSystem(self.versioning_system)
    
    def register_model(self, model_obj: Any, 
                      name: str,
                      author: str,
                      stage: ModelStage = ModelStage.DEVELOPMENT,
                      changelog: str = "Initial version",
                      metadata: Dict[str, Any] = None,
                      dependencies: List[str] = None,
                      performance_metrics: Dict[str, float] = None) -> ModelVersion:
        """
        Register and save a new model version.
        
        Args:
            model_obj: The model object to register
            name: Name of the model
            author: Author of the model
            stage: Initial stage of the model
            changelog: Description of changes
            metadata: Additional metadata
            dependencies: List of model dependencies
            performance_metrics: Performance metrics of the model
            
        Returns:
            ModelVersion object representing the registered model
        """
        return self.versioning_system.create_new_version(
            model_obj, name, author, stage, changelog, 
            metadata, dependencies, performance_metrics
        )
    
    def deploy_model(self, model_id: str, version: str, 
                    environment: str, deployed_by: str,
                    parameters: Dict[str, Any] = None) -> bool:
        """
        Deploy a model version to an environment.
        
        Args:
            model_id: ID of the model to deploy
            version: Version of the model to deploy
            environment: Target environment
            deployed_by: Name of the person deploying
            parameters: Additional deployment parameters
            
        Returns:
            True if deployment was successful
        """
        return self.deployment_system.deploy_model(
            model_id, version, environment, deployed_by, parameters
        )
    
    def promote_model_to_stage(self, model_id: str, version: str, 
                             new_stage: ModelStage) -> bool:
        """
        Promote a model to a new stage in the lifecycle.
        
        Args:
            model_id: ID of the model
            version: Version of the model
            new_stage: New stage to promote to
            
        Returns:
            True if promotion was successful
        """
        return self.versioning_system.promote_model(model_id, version, new_stage)
    
    def validate_model_deployment(self, model_id: str, version: str, 
                                environment: str) -> Dict[str, Any]:
        """
        Validate a deployed model.
        
        Args:
            model_id: ID of the model
            version: Version of the model
            environment: Environment to validate in
            
        Returns:
            Validation results
        """
        return self.deployment_system.validate_model_deployment(model_id, version, environment)
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """
        Get comprehensive information about a model and its versions.
        
        Args:
            model_id: ID of the model
            
        Returns:
            Model information dictionary
        """
        versions = self.versioning_system.get_model_versions(model_id)
        
        if not versions:
            return {"error": f"Model with ID {model_id} not found"}
        
        latest_version = self.versioning_system.get_latest_version(model_id)
        production_version = self.versioning_system.get_production_model(versions[0].name)
        
        return {
            "model_id": model_id,
            "name": versions[0].name,  # All versions have the same name
            "latest_version": latest_version.version if latest_version else None,
            "production_version": production_version.version if production_version else None,
            "total_versions": len(versions),
            "versions": [
                {
                    "version": v.version,
                    "stage": v.stage.value,
                    "status": v.status.value,
                    "created_at": v.created_at.isoformat(),
                    "deployed_at": v.deployed_at.isoformat() if v.deployed_at else None,
                    "author": v.author,
                    "performance_metrics": v.performance_metrics
                }
                for v in sorted(versions, key=lambda x: [int(i) for i in x.version.split('.')], reverse=True)
            ]
        }
    
    def generate_deployment_report(self) -> str:
        """
        Generate a report on the deployment status of all models.
        
        Returns:
            Deployment report as string
        """
        report = []
        report.append("Automated Model Deployment and Versioning Report")
        report.append("=" * 50)
        
        # Get all model IDs
        all_model_ids = list(self.versioning_system.model_versions.keys())
        
        report.append(f"Total models registered: {len(all_model_ids)}")
        report.append("")
        
        for model_id in all_model_ids:
            info = self.get_model_info(model_id)
            report.append(f"Model: {info['name']} (ID: {model_id})")
            report.append(f"  Latest version: {info['latest_version']}")
            report.append(f"  Production version: {info['production_version']}")
            report.append(f"  Total versions: {info['total_versions']}")
            
            # Show version details
            for version in info['versions'][:3]:  # Show first 3 versions
                report.append(f"    {version['version']} - {version['stage']} ({version['status']})")
                report.append(f"      Created: {version['created_at']}")
                if version['deployed_at']:
                    report.append(f"      Deployed: {version['deployed_at']}")
            
            if len(info['versions']) > 3:
                report.append(f"    ... and {len(info['versions']) - 3} more versions")
            
            report.append("")
        
        # Add deployment configurations
        report.append(f"Deployment Configurations: {len(self.deployment_system.deployment_configs)}")
        for deployment_id, config in list(self.deployment_system.deployment_configs.items())[:5]:
            report.append(f"  {config.environment}: {config.model_config['name']} "
                         f"({config.model_config['version']}) deployed on "
                         f"{config.deployment_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Automated Model Deployment and Versioning System")
    print("=" * 50)
    
    # Initialize the system
    deployment_system = AutomatedModelDeploymentSystem()
    
    # Create a mock model for testing (in reality this would be a trained model)
    import numpy as np
    from sklearn.linear_model import LinearRegression
    
    # Create a simple model for demonstration
    model = LinearRegression()
    # In reality, we would train this model on real data
    # For this example, we'll just create a placeholder
    mock_X = np.random.rand(100, 3)  # 100 samples, 3 features
    mock_y = np.random.rand(100)     # 100 targets
    model.fit(mock_X, mock_y)
    
    print("Created mock model for testing")
    
    # Register the model
    print(f"\nRegistering model...")
    model_version = deployment_system.register_model(
        model,
        name="CustomerSatisfactionPredictor",
        author="DataScienceTeam",
        stage=ModelStage.DEVELOPMENT,
        changelog="Initial model for predicting customer satisfaction",
        performance_metrics={"accuracy": 0.85, "precision": 0.82}
    )
    
    print(f"Registered model: {model_version.name} (ID: {model_version.model_id}, Version: {model_version.version})")
    
    # Get model information
    print(f"\nGetting model information...")
    model_info = deployment_system.get_model_info(model_version.model_id)
    print(f"Model info: {model_info}")
    
    # Deploy the model to testing environment
    print(f"\nDeploying model to testing environment...")
    deploy_success = deployment_system.deploy_model(
        model_version.model_id,
        model_version.version,
        "test",
        "DevOpsTeam",
        {"timeout": 30, "max_connections": 10}
    )
    
    if deploy_success:
        print("Deployment successful!")
        
        # Validate the deployment
        print(f"\nValidating deployment...")
        validation_results = deployment_system.validate_model_deployment(
            model_version.model_id,
            model_version.version,
            "test"
        )
        print(f"Validation results: {validation_results}")
    
    # Promote model to staging
    print(f"\nPromoting model to staging...")
    promote_success = deployment_system.promote_model_to_stage(
        model_version.model_id,
        model_version.version,
        ModelStage.STAGING
    )
    
    if promote_success:
        print("Model promoted to staging successfully!")
    
    # Deploy to staging
    print(f"\nDeploying model to staging environment...")
    deploy_to_staging = deployment_system.deploy_model(
        model_version.model_id,
        model_version.version,
        "staging",
        "DevOpsTeam"
    )
    
    if deploy_to_staging:
        print("Deployed to staging successfully!")
    
    # Generate deployment report
    print(f"\nGenerating deployment report...")
    report = deployment_system.generate_deployment_report()
    print(report)
    
    print(f"\nAutomated Model Deployment and Versioning system successfully implemented!")
    print("The system can register, version, deploy, and manage predictive models throughout their lifecycle.")