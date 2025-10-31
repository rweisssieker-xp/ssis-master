"""
Learning Algorithm for Intelligent Data Mapping
This module implements a machine learning algorithm to improve field mapping suggestions 
based on historical mapping decisions and user feedback.
"""

import pickle
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
from collections import defaultdict, Counter
import statistics


@dataclass
class MappingExperience:
    """Represents a past mapping experience with context and outcome"""
    id: str
    source_table: str
    destination_table: str
    source_fields: List[str]
    destination_fields: List[str]
    suggested_mappings: List[Dict[str, Any]]  # List of field mappings (as dictionaries)
    accepted_mappings: List[str]  # List of field mapping IDs that were accepted
    rejected_mappings: List[str]  # List of field mapping IDs that were rejected
    feedback: str  # User feedback on the suggestions
    timestamp: datetime
    context: str  # Requirement context that generated these mappings


class MappingLearningEngine:
    """
    Learning engine that improves mapping suggestions based on historical data and feedback
    """
    
    def __init__(self, model_file: str = None):
        self.experiences: List[MappingExperience] = []
        self.field_equivalence_patterns = defaultdict(lambda: defaultdict(float))  # source_field -> dest_field -> confidence boost
        self.table_context_patterns = defaultdict(lambda: defaultdict(float))  # (source_table, dest_table) -> field_pair -> weight
        self.field_name_patterns = defaultdict(lambda: defaultdict(float))  # (source_name, dest_name) -> boost_factor
        self.transformation_patterns = defaultdict(list)  # source_field_type -> transformations commonly applied
        self.model_file = model_file
        
        # Load existing model if file is provided
        if model_file:
            self.load_model(model_file)
    
    def add_experience(self, experience: MappingExperience):
        """Add a new mapping experience to the learning system"""
        self.experiences.append(experience)
        
        # Update field equivalence patterns based on accepted/rejected mappings
        for mapping_dict in experience.suggested_mappings:
            src_field = mapping_dict.get("source_field", "")
            dest_field = mapping_dict.get("destination_field", "")
            
            # Boost confidence for accepted mappings
            if src_field in [m.split('->')[0].strip() for m in experience.accepted_mappings] and \
               dest_field in [m.split('->')[1].strip() for m in experience.accepted_mappings]:
                # Normalize the field names to capture patterns
                norm_src = self._normalize_field_name(src_field)
                norm_dest = self._normalize_field_name(dest_field)
                self.field_equivalence_patterns[norm_src][norm_dest] += 0.1  # Boost accepted mappings
        
            # Reduce confidence for rejected mappings
            if src_field in [m.split('->')[0].strip() for m in experience.rejected_mappings] and \
               dest_field in [m.split('->')[1].strip() for m in experience.rejected_mappings]:
                norm_src = self._normalize_field_name(src_field)
                norm_dest = self._normalize_field_name(dest_field)
                # Reduce but don't let go below 0
                self.field_equivalence_patterns[norm_src][norm_dest] = max(0, 
                    self.field_equivalence_patterns[norm_src][norm_dest] - 0.05)
    
    def _normalize_field_name(self, field_name: str) -> str:
        """Normalize field name for pattern matching"""
        return field_name.lower().replace('_', '').replace(' ', '')
    
    def update_mapping_confidence(self, source_field: str, destination_field: str, 
                                  original_confidence: float, source_table: str = "", 
                                  dest_table: str = "") -> float:
        """
        Update mapping confidence based on historical patterns
        
        Args:
            source_field: Source field name
            destination_field: Destination field name
            original_confidence: Original confidence score
            source_table: Source table name (optional)
            dest_table: Destination table name (optional)
            
        Returns:
            Adjusted confidence score
        """
        adjustment = 0.0
        
        # Apply field equivalence pattern adjustment
        norm_src = self._normalize_field_name(source_field)
        norm_dest = self._normalize_field_name(destination_field)
        
        if norm_src in self.field_equivalence_patterns:
            if norm_dest in self.field_equivalence_patterns[norm_src]:
                adjustment += self.field_equivalence_patterns[norm_src][norm_dest]
        
        # Apply table context pattern adjustment if table names provided
        if source_table and dest_table:
            table_key = (source_table.lower(), dest_table.lower())
            field_pair_key = (norm_src, norm_dest)
            
            if table_key in self.table_context_patterns:
                if field_pair_key in self.table_context_patterns[table_key]:
                    adjustment += self.table_context_patterns[table_key][field_pair_key]
        
        # Apply field name pattern adjustment
        field_key = (norm_src, norm_dest)
        if field_key in self.field_name_patterns:
            adjustment += self.field_name_patterns[field_key]
        
        # Ensure confidence stays within bounds [0, 1]
        new_confidence = max(0.0, min(1.0, original_confidence + adjustment))
        
        # Don't let high original confidence get reduced too much
        if original_confidence > 0.8 and new_confidence < 0.6:
            new_confidence = max(original_confidence * 0.8, new_confidence)
        
        return new_confidence
    
    def learn_from_feedback(self, source_table: str, source_fields: List[str], 
                          destination_table: str, destination_fields: List[str],
                          accepted_mappings: List[str], rejected_mappings: List[str],
                          context: str = ""):
        """
        Learn from user feedback on mapping suggestions
        
        Args:
            source_table: Source table name
            source_fields: List of source field names
            destination_table: Destination table name
            destination_fields: List of destination field names
            accepted_mappings: List of field mappings that were accepted
            rejected_mappings: List of field mappings that were rejected
            context: Context of the mapping requirement
        """
        # Create a mapping experience record
        experience = MappingExperience(
            id=f"exp_{len(self.experiences) + 1}",
            source_table=source_table,
            destination_table=destination_table,
            source_fields=source_fields,
            destination_fields=destination_fields,
            suggested_mappings=[],  # This would be populated with actual suggestions in a real implementation
            accepted_mappings=accepted_mappings,
            rejected_mappings=rejected_mappings,
            feedback="User feedback processed",
            timestamp=datetime.now(),
            context=context
        )
        
        self.add_experience(experience)
        
        # Update table-level patterns
        table_key = (source_table.lower(), destination_table.lower())
        for src_field in source_fields:
            for dest_field in destination_fields:
                field_pair_key = (self._normalize_field_name(src_field), 
                                 self._normalize_field_name(dest_field))
                
                # Increase weight for accepted mappings
                if f"{src_field} -> {dest_field}" in accepted_mappings:
                    self.table_context_patterns[table_key][field_pair_key] += 0.1
                    # Boost based on field similarity
                    similarity = self._calculate_field_similarity(src_field, dest_field)
                    self.field_name_patterns[field_pair_key] += similarity * 0.05
                elif f"{src_field} -> {dest_field}" in rejected_mappings:
                    # Reduce weight for rejected mappings
                    self.table_context_patterns[table_key][field_pair_key] = max(
                        0, self.table_context_patterns[table_key][field_pair_key] - 0.05
                    )
    
    def _calculate_field_similarity(self, field1: str, field2: str) -> float:
        """Calculate similarity between two field names"""
        # Simple similarity based on common characters
        set1, set2 = set(field1.lower()), set(field2.lower())
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        return intersection / union if union > 0 else 0.0
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights about the learning progress"""
        if not self.experiences:
            return {"message": "No experiences recorded yet"}
        
        insights = {}
        insights["total_experiences"] = len(self.experiences)
        insights["learning_accuracy"] = self._calculate_learning_accuracy()
        
        # Find most common table relationships
        table_pairs = Counter(
            (exp.source_table, exp.destination_table) for exp in self.experiences
        )
        insights["common_table_mappings"] = table_pairs.most_common(5)
        
        # Find most commonly accepted field mappings
        accepted_mappings = []
        for exp in self.experiences:
            for mapping_str in exp.accepted_mappings:
                accepted_mappings.append(mapping_str)
        
        mapping_counts = Counter(accepted_mappings)
        insights["commonly_accepted_mappings"] = mapping_counts.most_common(10)
        
        # Find patterns in field equivalences
        strong_equivalences = {}
        for src_field, dest_fields in self.field_equivalence_patterns.items():
            strong_pairs = {dest: weight for dest, weight in dest_fields.items() if weight > 0.3}
            if strong_pairs:
                strong_equivalences[src_field] = dict(sorted(strong_pairs.items(), 
                                                           key=lambda x: x[1], reverse=True)[:5])
        insights["strong_field_equivalences"] = strong_equivalences
        
        return insights
    
    def _calculate_learning_accuracy(self) -> float:
        """Calculate an overall accuracy score based on the learning"""
        if not self.experiences:
            return 0.0
        
        # Calculate based on accepted vs rejected mappings
        total_accepted = sum(len(exp.accepted_mappings) for exp in self.experiences)
        total_rejected = sum(len(exp.rejected_mappings) for exp in self.experiences)
        
        if total_accepted + total_rejected == 0:
            return 0.0
        
        return total_accepted / (total_accepted + total_rejected)
    
    def save_model(self, filepath: str = None):
        """Save the learning model to a file"""
        model_data = {
            'experiences': [asdict(exp) for exp in self.experiences],
            'field_equivalence_patterns': dict(self.field_equivalence_patterns),
            'table_context_patterns': dict(self.table_context_patterns),
            'field_name_patterns': dict(self.field_name_patterns),
            'transformation_patterns': dict(self.transformation_patterns)
        }
        
        save_path = filepath or self.model_file or 'mapping_learning_model.pkl'
        with open(save_path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        """Load the learning model from a file"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            # Restore experiences
            self.experiences = [
                MappingExperience(
                    id=exp['id'],
                    source_table=exp['source_table'],
                    destination_table=exp['destination_table'],
                    source_fields=exp['source_fields'],
                    destination_fields=exp['destination_fields'],
                    suggested_mappings=exp['suggested_mappings'],
                    accepted_mappings=exp['accepted_mappings'],
                    rejected_mappings=exp['rejected_mappings'],
                    feedback=exp['feedback'],
                    timestamp=datetime.fromisoformat(exp['timestamp']) if isinstance(exp['timestamp'], str) else exp['timestamp'],
                    context=exp['context']
                )
                for exp in model_data['experiences']
            ]
            
            # Restore patterns
            self.field_equivalence_patterns = defaultdict(lambda: defaultdict(float), 
                                                        model_data['field_equivalence_patterns'])
            self.table_context_patterns = defaultdict(lambda: defaultdict(float), 
                                                   model_data['table_context_patterns'])
            self.field_name_patterns = defaultdict(lambda: defaultdict(float), 
                                                 model_data['field_name_patterns'])
            self.transformation_patterns = defaultdict(list, model_data['transformation_patterns'])
            
            print(f"Model loaded from {filepath}")
        except FileNotFoundError:
            print(f"Model file {filepath} not found. Starting with empty model.")
        except Exception as e:
            print(f"Error loading model: {e}")


class IntelligentMappingLearner:
    """
    Main system for learning and improving mapping suggestions
    """
    
    def __init__(self, model_file: str = None):
        self.learning_engine = MappingLearningEngine(model_file)
    
    def adapt_mapping_confidence(self, source_field: str, destination_field: str, 
                               original_confidence: float, source_table: str = "", 
                               dest_table: str = "") -> float:
        """
        Adapt mapping confidence based on learned patterns
        
        Args:
            source_field: Source field name
            destination_field: Destination field name
            original_confidence: Original confidence score
            source_table: Source table name (optional)
            dest_table: Destination table name (optional)
            
        Returns:
            Adjusted confidence score
        """
        return self.learning_engine.update_mapping_confidence(
            source_field, destination_field, original_confidence, 
            source_table, dest_table
        )
    
    def process_feedback(self, source_table: str, source_fields: List[str], 
                        destination_table: str, destination_fields: List[str],
                        accepted_mappings: List[str], rejected_mappings: List[str],
                        context: str = ""):
        """
        Process user feedback to improve future mappings
        
        Args:
            source_table: Source table name
            source_fields: List of source field names
            destination_table: Destination table name
            destination_fields: List of destination field names
            accepted_mappings: List of field mappings that were accepted
            rejected_mappings: List of field mappings that were rejected
            context: Context of the mapping requirement
        """
        self.learning_engine.learn_from_feedback(
            source_table, source_fields, destination_table, destination_fields,
            accepted_mappings, rejected_mappings, context
        )
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Get insights about the learning progress"""
        return self.learning_engine.get_learning_insights()
    
    def save_learning_model(self, filepath: str = None):
        """Save the learning model"""
        self.learning_engine.save_model(filepath)
    
    def load_learning_model(self, filepath: str):
        """Load the learning model"""
        self.learning_engine.load_model(filepath)


def main():
    """
    Main function to demonstrate the Learning Algorithm for Intelligent Data Mapping
    """
    print("Initializing Learning Algorithm for Intelligent Data Mapping...")
    
    # Initialize the learning system
    learner = IntelligentMappingLearner()
    
    print("\n--- Initial State ---")
    insights = learner.get_learning_insights()
    print(f"Learning Insights: {insights}")
    
    # Simulate some user feedback to train the system
    print("\n--- Processing User Feedback ---")
    
    # Feedback 1: User accepts certain mappings
    learner.process_feedback(
        source_table="Customer",
        source_fields=["cust_id", "first_name", "last_name", "email_addr"],
        destination_table="CustomerStaging",
        destination_fields=["customer_id", "name", "surname", "email"],
        accepted_mappings=["cust_id -> customer_id", "email_addr -> email"],
        rejected_mappings=["first_name -> name", "last_name -> surname"],
        context="Map customer fields with name transformation"
    )
    
    print("Feedback 1 processed: 'cust_id -> customer_id' and 'email_addr -> email' accepted")
    print("Feedback 1 processed: 'first_name -> name' and 'last_name -> surname' rejected")
    
    # Feedback 2: Different mapping scenario
    learner.process_feedback(
        source_table="Orders",
        source_fields=["order_id", "order_date", "order_amount"],
        destination_table="Sales",
        destination_fields=["sale_id", "date", "total"],
        accepted_mappings=["order_id -> sale_id", "order_amount -> total"],
        rejected_mappings=["order_date -> date"],
        context="Map order fields to sales with amount transformation"
    )
    
    print("Feedback 2 processed: 'order_id -> sale_id' and 'order_amount -> total' accepted")
    print("Feedback 2 processed: 'order_date -> date' rejected")
    
    # Get updated insights after learning
    print("\n--- Learning Insights After Feedback ---")
    insights = learner.get_learning_insights()
    print(f"Total experiences: {insights.get('total_experiences', 0)}")
    print(f"Learning accuracy: {insights.get('learning_accuracy', 0):.2f}")
    print(f"Common table mappings: {insights.get('common_table_mappings', [])}")
    print(f"Commonly accepted mappings: {insights.get('commonly_accepted_mappings', [])[:3]}")  # Show top 3
    
    # Demonstrate how the learning affects confidence adjustment
    print("\n--- Confidence Adjustment Demonstration ---")
    original_confidence = 0.6
    
    # Before learning, the system would only use original confidence
    print(f"Original confidence for 'cust_id -> customer_id': {original_confidence}")
    
    # After learning, confidence should be adjusted based on user acceptance
    adjusted_confidence = learner.adapt_mapping_confidence(
        "cust_id", "customer_id", original_confidence, "Customer", "CustomerStaging"
    )
    print(f"Adjusted confidence after learning: {adjusted_confidence:.2f}")
    
    # Test a rejected mapping
    adjusted_confidence_rejected = learner.adapt_mapping_confidence(
        "first_name", "name", original_confidence, "Customer", "CustomerStaging"
    )
    print(f"Adjusted confidence for rejected mapping (first_name -> name): {adjusted_confidence_rejected:.2f}")
    
    # Save the learning model
    learner.save_learning_model("mapping_learning_model.pkl")
    print("\nLearning model saved to 'mapping_learning_model.pkl'")
    
    print("\nLearning Algorithm for Intelligent Data Mapping successfully implemented!")
    print("The system can now learn from user feedback to improve field mapping suggestions.")


if __name__ == "__main__":
    main()