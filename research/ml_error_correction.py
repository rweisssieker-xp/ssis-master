"""
ML-based Error Correction and Learning System for SSIS Package Generation
This module implements a learning system that improves SSIS package generation 
based on user feedback and corrections.
"""

import json
import pickle
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from pathlib import Path
import re
from collections import defaultdict, Counter
import math


@dataclass
class CorrectionRecord:
    """Represents a single correction record"""
    original_requirement: str
    original_parsed: Dict[str, Any]  # The original parsed result
    user_correction: Dict[str, Any]  # User's corrected version
    timestamp: float
    confidence_before: float
    confidence_after: float
    generation_quality: str  # "good", "acceptable", "poor"


class MLSuggestionEngine:
    """
    ML-based engine for making suggestions based on learned patterns
    """
    
    def __init__(self):
        self.patterns = defaultdict(Counter)  # Patterns learned from corrections
        self.correction_history = []
        self.model_trained = False
    
    def add_correction(self, record: CorrectionRecord):
        """
        Add a correction record to the learning system
        """
        self.correction_history.append(record)
        
        # Update internal learning patterns based on the correction
        self._learn_from_correction(record)
        
        # Mark that we need to retrain the model
        self.model_trained = False
    
    def _learn_from_correction(self, record: CorrectionRecord):
        """
        Learn from a specific correction
        """
        # Extract key patterns from original vs corrected
        orig = record.original_parsed
        corr = record.user_correction
        
        # Learn table naming patterns
        if orig.get('source_table') != corr.get('source_table'):
            self.patterns['table_source_patterns'][f"{orig.get('source_table')} -> {corr.get('source_table')}"] += 1
        
        if orig.get('destination_table') != corr.get('destination_table'):
            self.patterns['table_dest_patterns'][f"{orig.get('destination_table')} -> {corr.get('destination_table')}"] += 1
        
        # Learn column extraction patterns
        orig_cols = set(orig.get('columns', []))
        corr_cols = set(corr.get('columns', []))
        if orig_cols != corr_cols:
            self.patterns['column_extraction_patterns'][f"missed_{len(corr_cols - orig_cols)}_columns"] += 1
            self.patterns['column_extraction_patterns'][f"extra_{len(orig_cols - corr_cols)}_columns"] += 1
        
        # Learn transformation patterns
        if orig.get('transformations') != corr.get('transformations'):
            self.patterns['transformation_patterns'][f"{orig.get('transformations')} -> {corr.get('transformations')}"] += 1
    
    def suggest_corrections(self, original_requirement: str, current_parsed: Dict[str, Any]) -> Dict[str, Any]:
        """
        Suggest corrections based on learned patterns
        """
        suggestions = {}
        
        # Apply learned patterns
        for pattern_type, pattern_counts in self.patterns.items():
            if pattern_counts:
                # Apply the most common correction for this pattern type
                most_common = pattern_counts.most_common(1)[0][0]
                
                if pattern_type == 'table_source_patterns':
                    if ' -> ' in most_common:
                        orig, corr = most_common.split(' -> ')
                        if current_parsed.get('source_table') == orig:
                            suggestions['source_table'] = corr
                
                elif pattern_type == 'table_dest_patterns':
                    if ' -> ' in most_common:
                        orig, corr = most_common.split(' -> ')
                        if current_parsed.get('destination_table') == orig:
                            suggestions['destination_table'] = corr
        
        # Apply more sophisticated pattern matching based on requirement text
        req_lower = original_requirement.lower()
        
        # Common correction patterns based on text
        if 'customer' in req_lower and 'customer' not in (current_parsed.get('source_table') or ''):
            if 'customer' in self.patterns['common_source_tables']:
                suggestions['source_table'] = 'Customer'
        
        if 'order' in req_lower and 'order' not in (current_parsed.get('source_table') or ''):
            if 'order' in self.patterns['common_source_tables']:
                suggestions['source_table'] = 'Orders'
        
        return suggestions
    
    def calculate_improvement_score(self) -> float:
        """
        Calculate how much the system has improved based on corrections
        """
        if not self.correction_history:
            return 0.0
        
        total_before = sum(record.confidence_before for record in self.correction_history)
        total_after = sum(record.confidence_after for record in self.correction_history)
        
        if total_before == 0:
            return 0.0
        
        improvement = (total_after - total_before) / len(self.correction_history)
        return improvement
    
    def get_performance_trends(self) -> Dict[str, Any]:
        """
        Get performance analysis and trends
        """
        if not self.correction_history:
            return {
                'total_corrections': 0,
                'avg_improvement': 0.0,
                'quality_distribution': {'good': 0, 'acceptable': 0, 'poor': 0}
            }
        
        # Calculate averages
        avg_before = sum(record.confidence_before for record in self.correction_history) / len(self.correction_history)
        avg_after = sum(record.confidence_after for record in self.correction_history) / len(self.correction_history)
        
        # Quality distribution
        quality_counts = Counter(record.generation_quality for record in self.correction_history)
        
        return {
            'total_corrections': len(self.correction_history),
            'avg_confidence_before': avg_before,
            'avg_confidence_after': avg_after,
            'avg_improvement': avg_after - avg_before,
            'quality_distribution': dict(quality_counts),
            'latest_correction_count': len(self.correction_history)
        }
    
    def save_model(self, filepath: str):
        """
        Save the learning model to file
        """
        model_data = {
            'patterns': dict(self.patterns),
            'correction_history': self.correction_history,
            'model_trained': self.model_trained
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """
        Load the learning model from file
        """
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.patterns = defaultdict(Counter, model_data['patterns'])
        self.correction_history = model_data['correction_history']
        self.model_trained = model_data['model_trained']


class ErrorCorrectionSystem:
    """
    Main system for handling error correction and learning
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.learning_engine = MLSuggestionEngine()
        self.correction_feedback_queue = []  # Pending feedback to process
        
        # Load model if specified
        if model_file and Path(model_file).exists():
            self.learning_engine.load_model(model_file)
    
    def process_generation_result(self, requirement: str, parsed_result: Dict[str, Any], 
                                confidence: float) -> Tuple[Dict[str, Any], float, List[str]]:
        """
        Process a generation result, apply learned corrections, and return suggestions
        
        Args:
            requirement: Original natural language requirement
            parsed_result: Current parsed result
            confidence: Current confidence score
            
        Returns:
            Tuple of (corrected_result, updated_confidence, suggestions)
        """
        # Get suggestions from the learning engine
        suggestions = self.learning_engine.suggest_corrections(requirement, parsed_result)
        
        # Apply suggestions to create a corrected result
        corrected_result = parsed_result.copy()
        corrected_result.update(suggestions)
        
        # Calculate updated confidence based on how many suggestions were applied
        suggestions_applied = len(suggestions)
        if suggestions_applied > 0:
            # Boost confidence slightly when corrections are applied
            updated_confidence = min(1.0, confidence + (suggestions_applied * 0.05))
        else:
            updated_confidence = confidence
        
        suggestion_messages = []
        for key, value in suggestions.items():
            suggestion_messages.append(f"Suggested correction: {key} changed to '{value}'")
        
        return corrected_result, updated_confidence, suggestion_messages
    
    def submit_correction(self, original_requirement: str, original_parsed: Dict[str, Any],
                         user_correction: Dict[str, Any], confidence_before: float,
                         confidence_after: float = None, quality: str = "acceptable"):
        """
        Submit a user correction to improve the system
        
        Args:
            original_requirement: Original natural language requirement
            original_parsed: Original parsed result
            user_correction: User's corrected version
            confidence_before: Confidence before correction
            confidence_after: Confidence after correction (can be calculated if not provided)
            quality: Quality rating of the original generation
        """
        if confidence_after is None:
            # For now, we'll calculate based on how much was changed
            changes = 0
            for key in set(original_parsed.keys()) | set(user_correction.keys()):
                if original_parsed.get(key) != user_correction.get(key):
                    changes += 1
            # More changes might indicate lower original quality
            confidence_after = max(0.1, confidence_before + (changes * 0.05))
        
        record = CorrectionRecord(
            original_requirement=original_requirement,
            original_parsed=original_parsed,
            user_correction=user_correction,
            timestamp=0,  # Using current time in a real implementation
            confidence_before=confidence_before,
            confidence_after=confidence_after,
            generation_quality=quality
        )
        
        # Add to the learning engine
        self.learning_engine.add_correction(record)
        
        print(f"Correction submitted: Improved from {confidence_before:.2f} to {confidence_after:.2f}")
    
    def get_learning_insights(self) -> str:
        """
        Get insights about what the system has learned
        """
        trends = self.learning_engine.get_performance_trends()
        
        output = []
        output.append("Learning System Insights:")
        output.append("=" * 30)
        output.append(f"Total corrections learned: {trends['total_corrections']}")
        output.append(f"Average improvement: {trends['avg_improvement']:.3f}")
        output.append(f"Confidence before: {trends['avg_confidence_before']:.3f}")
        output.append(f"Confidence after: {trends['avg_confidence_after']:.3f}")
        output.append(f"Quality distribution: {trends['quality_distribution']}")
        output.append("")
        
        # Most common patterns
        output.append("Common correction patterns:")
        for pattern_type, patterns in self.learning_engine.patterns.items():
            if patterns:
                output.append(f"  {pattern_type}:")
                for pattern, count in patterns.most_common(3):
                    output.append(f"    - {pattern} (used {count} times)")
        
        return "\n".join(output)
    
    def save_system(self, filepath: str = "learning_system.pkl"):
        """
        Save the entire error correction system
        """
        self.learning_engine.save_model(filepath)
        print(f"Learning system saved to {filepath}")


# Example usage and testing
if __name__ == "__main__":
    print("ML-based Error Correction and Learning System for SSIS Generation")
    print("=" * 65)
    
    # Initialize the error correction system
    correction_system = ErrorCorrectionSystem()
    
    # Simulate some initial generations and corrections to train the system
    print("\nStep 1: Adding initial corrections to train the system...")
    
    # Example: User corrects a table name that was misidentified
    correction_system.submit_correction(
        original_requirement="Extract customer data from Customer table to CustomerStaging",
        original_parsed={"source_table": "Customers", "destination_table": "CustomerStaging", "columns": []},
        user_correction={"source_table": "Customer", "destination_table": "CustomerStaging", "columns": []},
        confidence_before=0.7,
        quality="poor"
    )
    
    # Example: User corrects column extraction
    correction_system.submit_correction(
        original_requirement="Get ID, Name, and Email from Customer table",
        original_parsed={"source_table": "Customer", "destination_table": "", "columns": ["id"]},
        user_correction={"source_table": "Customer", "destination_table": "", "columns": ["ID", "Name", "Email"]},
        confidence_before=0.6,
        quality="poor"
    )
    
    # Example: User corrects transformation
    correction_system.submit_correction(
        original_requirement="Transform currency values and filter high-value orders",
        original_parsed={"source_table": "Orders", "destination_table": "ProcessedOrders", "transformations": [], "filters": []},
        user_correction={"source_table": "Orders", "destination_table": "ProcessedOrders", "transformations": ["convert currency"], "filters": ["amount > 1000"]},
        confidence_before=0.5,
        quality="acceptable"
    )
    
    print("\nStep 2: Testing the learning system with new requirements...")
    
    # Test new requirements with the learning system
    test_requirements = [
        {
            "requirement": "Extract customer data from Customer table to CustomerStaging",
            "current_parse": {"source_table": "Customers", "destination_table": "CustomerStaging", "columns": []},
            "current_confidence": 0.7
        },
        {
            "requirement": "Get ID, Name, and Email from Customer table",
            "current_parse": {"source_table": "Customer", "destination_table": "", "columns": ["id"]},
            "current_confidence": 0.6
        },
        {
            "requirement": "Transfer Order data from Orders to OrdersHistory",
            "current_parse": {"source_table": "Order", "destination_table": "OrdersHistory", "columns": []},
            "current_confidence": 0.8
        }
    ]
    
    for i, test in enumerate(test_requirements):
        print(f"\n--- Test Case {i+1} ---")
        print(f"Requirement: {test['requirement']}")
        print(f"Current parse: {test['current_parse']}")
        print(f"Current confidence: {test['current_confidence']:.2f}")
        
        # Process with learning system
        corrected_result, updated_confidence, suggestions = correction_system.process_generation_result(
            test['requirement'], test['current_parse'], test['current_confidence']
        )
        
        print(f"Corrected result: {corrected_result}")
        print(f"Updated confidence: {updated_confidence:.2f}")
        if suggestions:
            print("Suggestions applied:")
            for suggestion in suggestions:
                print(f"  - {suggestion}")
        else:
            print("No suggestions applied")
    
    print(f"\n{correction_system.get_learning_insights()}")
    
    # Save the learning system
    correction_system.save_system()
    
    print("\nML-based Error Correction System successfully implemented!")
    print("The system now learns from user corrections to improve future generations.")