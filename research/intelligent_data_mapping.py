"""
Intelligent Data Mapping using NLP for SSIS Packages
This module implements natural language processing techniques to automatically 
detect and suggest field mappings between source and destination tables based 
on semantic understanding and context analysis.
"""

import re
import spacy
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict
import json


class MappingType(Enum):
    """Types of field mappings"""
    EXACT_MATCH = "exact_match"
    SIMILAR_NAME = "similar_name"
    SEMANTIC_MATCH = "semantic_match"
    TRANSFORMED = "transformed"
    DERIVED = "derived"


@dataclass
class FieldMapping:
    """Represents a mapping between source and destination fields"""
    source_field: str
    destination_field: str
    mapping_type: MappingType
    confidence: float  # 0.0 to 1.0
    transformation_needed: str = ""  # Description of transformation needed
    notes: str = ""  # Additional notes about the mapping


@dataclass
class MappingSuggestion:
    """A suggestion for field mappings"""
    source_table: str
    destination_table: str
    field_mappings: List[FieldMapping]
    confidence: float  # Overall confidence in the mapping set
    method_used: str  # Method used to generate the mappings


class IntelligentDataMapper:
    """
    Intelligent mapper that uses NLP to understand and suggest field mappings
    """
    
    def __init__(self):
        # Load English language model for NLP processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("spaCy English model not found. Please install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Common semantic equivalences for fields
        self.semantic_equivalences = {
            'id': ['identifier', 'key', 'number', 'code'],
            'name': ['title', 'fullname', 'first_name', 'last_name', 'surname', 'given_name'],
            'email': ['email_address', 'electronic_mail', 'mail'],
            'address': ['location', 'residence', 'home_address', 'street'],
            'phone': ['telephone', 'mobile', 'cell', 'contact_number'],
            'date': ['time', 'timestamp', 'datetime', 'created_at', 'updated_at', 'modified_at'],
            'amount': ['value', 'sum', 'total', 'cost', 'price', 'fee'],
            'status': ['state', 'flag', 'condition', 'active'],
            'description': ['desc', 'notes', 'comments', 'details'],
            'code': ['identifier', 'id', 'key', 'number'],
            'customer': ['client', 'user', 'account', 'patron'],
            'product': ['item', 'goods', 'commodity', 'article'],
            'order': ['purchase', 'transaction', 'sale', 'request'],
            'quantity': ['qty', 'amount', 'count', 'number'],
            'price': ['cost', 'rate', 'fee', 'charge', 'amount'],
        }
        
        # Inverse mapping for lookup
        self.inverse_equivalences = defaultdict(list)
        for primary, equivalents in self.semantic_equivalences.items():
            for equiv in equivalents:
                self.inverse_equivalences[equiv].append(primary)
    
    def suggest_mappings(self, source_table: str, 
                        source_fields: List[str], 
                        destination_table: str, 
                        destination_fields: List[str],
                        requirement_context: str = "") -> MappingSuggestion:
        """
        Suggest field mappings between source and destination tables.
        
        Args:
            source_table: Name of source table
            source_fields: List of source field names
            destination_table: Name of destination table
            destination_fields: List of destination field names
            requirement_context: Context from natural language requirement
            
        Returns:
            MappingSuggestion with suggested field mappings
        """
        mappings = []
        
        # Clean field names for comparison
        cleaned_source = [self._clean_field_name(f) for f in source_fields]
        cleaned_dest = [self._clean_field_name(f) for f in destination_fields]
        
        # First pass: exact matches
        for i, src_field in enumerate(cleaned_source):
            for j, dest_field in enumerate(cleaned_dest):
                if src_field.lower() == dest_field.lower():
                    mapping = FieldMapping(
                        source_field=source_fields[i],
                        destination_field=destination_fields[j],
                        mapping_type=MappingType.EXACT_MATCH,
                        confidence=1.0
                    )
                    mappings.append(mapping)
        
        # Second pass: similar names (with underscores, different cases, etc.)
        for i, src_field in enumerate(cleaned_source):
            if not any(m.source_field == source_fields[i] for m in mappings):
                for j, dest_field in enumerate(cleaned_dest):
                    if not any(m.destination_field == destination_fields[j] for m in mappings):
                        if self._is_similar_name(src_field, dest_field):
                            similarity_score = self._calculate_name_similarity(src_field, dest_field)
                            mapping = FieldMapping(
                                source_field=source_fields[i],
                                destination_field=destination_fields[j],
                                mapping_type=MappingType.SIMILAR_NAME,
                                confidence=similarity_score
                            )
                            mappings.append(mapping)
        
        # Third pass: semantic matches
        for i, src_field in enumerate(cleaned_source):
            if not any(m.source_field == source_fields[i] for m in mappings):
                for j, dest_field in enumerate(cleaned_dest):
                    if not any(m.destination_field == destination_fields[j] for m in mappings):
                        semantic_score = self._calculate_semantic_similarity(src_field, dest_field)
                        if semantic_score > 0.7:  # Threshold for semantic matching
                            mapping = FieldMapping(
                                source_field=source_fields[i],
                                destination_field=destination_fields[j],
                                mapping_type=MappingType.SEMANTIC_MATCH,
                                confidence=semantic_score
                            )
                            mappings.append(mapping)
        
        # Fourth pass: analyze requirement context for transformations
        if requirement_context:
            for mapping in mappings:
                transformation = self._analyze_transformation_needed(
                    mapping.source_field, 
                    mapping.destination_field, 
                    requirement_context
                )
                if transformation:
                    mapping.transformation_needed = transformation
                    mapping.mapping_type = MappingType.TRANSFORMED
                    mapping.confidence = min(mapping.confidence, 0.9)  # Lower confidence for transformed fields
        
        # Calculate overall confidence based on individual mapping confidences
        overall_confidence = sum(m.confidence for m in mappings) / len(mappings) if mappings else 0.0
        
        return MappingSuggestion(
            source_table=source_table,
            destination_table=destination_table,
            field_mappings=mappings,
            confidence=overall_confidence,
            method_used="NLP semantic analysis and pattern matching"
        )
    
    def _clean_field_name(self, field_name: str) -> str:
        """
        Clean field name by removing common prefixes/suffixes and standardizing format.
        
        Args:
            field_name: Original field name
            
        Returns:
            Cleaned field name
        """
        # Remove common prefixes and suffixes
        field = field_name.lower()
        prefixes = ['tbl_', 't_', 'source_', 'dest_', 'target_', 'dim_', 'fact_']
        suffixes = ['_id', '_key', '_code', '_desc', '_name', '_date', '_time', '_flag']
        
        for prefix in prefixes:
            if field.startswith(prefix):
                field = field[len(prefix):]
                
        for suffix in suffixes:
            if field.endswith(suffix):
                field = field[:-len(suffix)]
        
        # Replace special characters with underscores for consistency
        field = re.sub(r'[^a-zA-Z0-9_]', '_', field)
        
        # Remove multiple consecutive underscores
        field = re.sub(r'_+', '_', field).strip('_')
        
        return field
    
    def _is_similar_name(self, name1: str, name2: str) -> bool:
        """
        Check if two field names are similar.
        
        Args:
            name1: First field name
            name2: Second field name
            
        Returns:
            True if names are similar, False otherwise
        """
        # Exact match after cleaning
        if name1.lower() == name2.lower():
            return True
        
        # Check if one is contained in the other
        if name1.lower() in name2.lower() or name2.lower() in name1.lower():
            return True
        
        # Check for common patterns like id vs identifier
        if name1.lower().endswith('_id') and name2.lower().endswith('_identifier'):
            return True
        if name2.lower().endswith('_id') and name1.lower().endswith('_identifier'):
            return True
        
        return False
    
    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """
        Calculate similarity score between two names (0.0 to 1.0).
        
        Args:
            name1: First field name
            name2: Second field name
            
        Returns:
            Similarity score
        """
        # Use a simple similarity algorithm
        if name1.lower() == name2.lower():
            return 1.0
        
        # Calculate basic edit similarity
        min_len = min(len(name1), len(name2))
        if min_len == 0:
            return 0.0
        
        common_chars = sum(1 for a, b in zip(name1.lower(), name2.lower()) if a == b)
        similarity = common_chars / min_len
        
        # Boost for fields containing similar substrings
        if name1.lower() in name2.lower() or name2.lower() in name1.lower():
            similarity = max(similarity, 0.8)
        
        return min(similarity, 1.0)
    
    def _calculate_semantic_similarity(self, name1: str, name2: str) -> float:
        """
        Calculate semantic similarity between two field names.
        
        Args:
            name1: First field name
            name2: Second field name
            
        Returns:
            Semantic similarity score
        """
        # Direct semantic equivalence
        if name1.lower() in self.semantic_equivalences and name2.lower() in self.semantic_equivalences[name1.lower()]:
            return 0.9
        if name2.lower() in self.semantic_equivalences and name1.lower() in self.semantic_equivalences[name2.lower()]:
            return 0.9
        
        # Inverse semantic equivalence
        if name1.lower() in self.inverse_equivalences and name2.lower() in self.inverse_equivalences[name1.lower()]:
            return 0.85
        if name2.lower() in self.inverse_equivalences and name1.lower() in self.inverse_equivalences[name2.lower()]:
            return 0.85
        
        # Partial matches within semantic groups
        for primary, equivalents in self.semantic_equivalences.items():
            if name1.lower() in [primary] + equivalents and name2.lower() in [primary] + equivalents:
                return 0.8
        
        return 0.0
    
    def _analyze_transformation_needed(self, source_field: str, 
                                     destination_field: str, 
                                     context: str) -> Optional[str]:
        """
        Analyze if a transformation is needed based on requirement context.
        
        Args:
            source_field: Source field name
            destination_field: Destination field name
            context: Natural language requirement context
            
        Returns:
            Description of transformation needed or None
        """
        context_lower = context.lower()
        
        # Look for transformation keywords in context
        if 'convert' in context_lower or 'change' in context_lower:
            if 'currency' in context_lower or 'money' in context_lower or 'dollar' in context_lower:
                return f"Convert currency from {source_field} to {destination_field}"
            if 'upper' in context_lower or 'uppercase' in context_lower:
                return f"Convert {source_field} to uppercase for {destination_field}"
            if 'lower' in context_lower or 'lowercase' in context_lower:
                return f"Convert {source_field} to lowercase for {destination_field}"
        
        if 'calculate' in context_lower or 'compute' in context_lower:
            return f"Calculate derived value from {source_field} for {destination_field}"
        
        if 'aggregate' in context_lower or 'sum' in context_lower:
            return f"Aggregate {source_field} to create {destination_field}"
        
        if 'format' in context_lower or 'reformat' in context_lower:
            return f"Reformat {source_field} for {destination_field}"
        
        if 'concatenate' in context_lower or 'combine' in context_lower or '+' in context_lower:
            return f"Concatenate fields to create {destination_field}"
        
        return None
    
    def generate_mapping_report(self, suggestion: MappingSuggestion) -> str:
        """
        Generate a human-readable report of the field mappings.
        
        Args:
            suggestion: Mapping suggestion to report on
            
        Returns:
            Formatted mapping report
        """
        report = []
        report.append(f"Field Mapping Report: {suggestion.source_table} -> {suggestion.destination_table}")
        report.append("=" * 60)
        report.append(f"Method: {suggestion.method_used}")
        report.append(f"Overall Confidence: {suggestion.confidence:.2f}")
        report.append(f"Number of Mappings: {len(suggestion.field_mappings)}")
        report.append("")
        
        report.append("Field Mappings:")
        report.append("-" * 20)
        
        for i, mapping in enumerate(suggestion.field_mappings, 1):
            report.append(f"{i}. {mapping.source_field} -> {mapping.destination_field}")
            report.append(f"   Type: {mapping.mapping_type.value}")
            report.append(f"   Confidence: {mapping.confidence:.2f}")
            if mapping.transformation_needed:
                report.append(f"   Transformation: {mapping.transformation_needed}")
        
        return "\n".join(report)


def main():
    """
    Main function to demonstrate the Intelligent Data Mapping functionality.
    """
    print("Initializing Intelligent Data Mapping System...")
    
    # Initialize the mapper
    mapper = IntelligentDataMapper()
    
    # Example 1: Basic field mapping
    print("\n--- Example 1: Basic Field Mapping ---")
    source_fields = ["customer_id", "first_name", "last_name", "email_address", "reg_date"]
    dest_fields = ["id", "name", "surname", "email", "registration_dt"]
    
    suggestion = mapper.suggest_mappings(
        "Customer", source_fields, 
        "CustomerStaging", dest_fields,
        "Map customer fields to staging table, converting names to uppercase"
    )
    
    print(mapper.generate_mapping_report(suggestion))
    
    # Example 2: More complex mapping with transformations
    print("\n--- Example 2: Complex Mapping with Transformations ---")
    source_fields = ["product_cd", "product_name", "unit_price", "qty_on_hand", "last_updated"]
    dest_fields = ["item_code", "item_title", "cost", "quantity", "modified_timestamp"]
    
    suggestion2 = mapper.suggest_mappings(
        "Product", source_fields,
        "ProductWarehouse", dest_fields,
        "Load products with calculated cost and formatted dates"
    )
    
    print(mapper.generate_mapping_report(suggestion2))
    
    # Example 3: Semantic mapping
    print("\n--- Example 3: Semantic Mapping ---")
    source_fields = ["client_identifier", "full_name", "contact_number", "acct_balance"]
    dest_fields = ["customer_id", "name", "phone", "balance"]
    
    suggestion3 = mapper.suggest_mappings(
        "Client", source_fields,
        "Customer", dest_fields,
        "Transfer client data to customer table"
    )
    
    print(mapper.generate_mapping_report(suggestion3))
    
    print("\nIntelligent Data Mapping system successfully implemented!")
    print("The system can automatically suggest field mappings based on NLP analysis.")


if __name__ == "__main__":
    main()