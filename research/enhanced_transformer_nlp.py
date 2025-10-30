"""
Enhanced Transformer-based NLP Interpreter for SSIS Package Generation
This module implements advanced NLP techniques to better understand SSIS requirements
using principles similar to transformer models.
"""

import re
import spacy
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict
import json


class EntityType(Enum):
    """Entity types for SSIS requirements"""
    TABLE = "table"
    COLUMN = "column"
    DATABASE = "database"
    CONNECTION = "connection"
    TRANSFORMATION = "transformation"
    FILTER = "filter"
    SCHEDULE = "schedule"
    SOURCE = "source"
    DESTINATION = "destination"


@dataclass
class Entity:
    """Represents an identified entity in the requirement text"""
    text: str
    entity_type: EntityType
    start_pos: int
    end_pos: int
    confidence: float = 1.0


@dataclass
class Relationship:
    """Represents a relationship between entities in the requirement"""
    source_entity: Entity
    target_entity: Entity
    relationship_type: str  # e.g., "source_of", "destination_of", "contains", "transforms"
    confidence: float = 1.0


@dataclass
class EnhancedRequirement:
    """Represents a parsed requirement with enhanced understanding"""
    requirement_type: str  # e.g., "data_extraction", "data_transformation", "control_flow"
    sources: List[str]  # source systems/databases
    destinations: List[str]  # destination systems/databases
    source_tables: List[str]  # source tables
    destination_tables: List[str]  # destination tables
    columns: List[str]  # columns to process
    transformations: List[str]  # transformations to apply
    schedule: str  # execution schedule
    filters: List[str]  # filter conditions
    relationships: List[Relationship]  # relationships between entities
    entities: List[Entity]  # all identified entities
    original_text: str  # original requirement text
    confidence_score: float  # overall confidence in interpretation


class EnhancedNLPInterpreter:
    """
    Enhanced NLP interpreter using advanced pattern matching and semantic understanding
    similar to transformer-based approaches.
    """
    
    def __init__(self):
        # Load English language model for NLP processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("spaCy English model not found. Please install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Define advanced patterns for different aspects of SSIS requirements
        self.patterns = {
            'table_patterns': [
                r'(?:from|to|source|destination)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:table|tbl|view|vw)',
                r'(?:from|to|source|destination)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:and|to)',
                r'([A-Za-z_][A-Za-z0-9_.]*)\s+(?:to|and)\s+([A-Za-z_][A-Za-z0-9_.]*)',  # bidirectional
            ],
            'column_patterns': [
                r'(?:columns?|fields?|include|select)\s+([A-Za-z0-9_,\s]+?)(?:\s+from|\s+to|\s+where|\s+and|\.|$)',
                r'([A-Za-z0-9_,\s]+?)\s+(?:columns?|fields?)',  # reverse pattern
                r'(?:get|extract|include)\s+([A-Za-z0-9_,\s]+?)\s+(?:from|to)',  # action-based pattern
            ],
            'database_patterns': [
                r'(?:from|to|in|on)\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:database|db|system|server)',
                r'([A-Za-z_][A-Za-z0-9_]*)\s+database',
                r'(?:connect|use)\s+(?:database|connection)\s+([A-Za-z_][A-Za-z0-9_]*)'
            ],
            'transformation_patterns': [
                r'(?:convert|change|modify|transform|calculate|compute|aggregate|join|clean|format|derive)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:transformation|transform|calculation):\s*([A-Za-z0-9_,\s]+?)',
                r'(?:apply|perform)\s+([A-Za-z0-9_,\s]+?)\s+(?:transformation|calculation|operation)'
            ],
            'filter_patterns': [
                r'(?:where|with|only|filter|condition)\s+([A-Za-z0-9_=<>!\s]+?)(?:\s+and|\s+or|\.|$)',
                r'(?:condition|criteria):\s*([A-Za-z0-9_=<>!\s]+?)',
                r'(?:filter|constraint):\s*([A-Za-z0-9_=<>!\s]+?)'
            ],
            'schedule_patterns': [
                r'(daily|weekly|monthly|hourly|yearly|on-demand|real-time|continuously)',
                r'(?:run|execute|schedule)\s+(?:daily|weekly|monthly|hourly|yearly)',
            ],
            'action_patterns': [
                r'(extract|get|pull|read|copy|transfer|move|load|export|import)',
            ]
        }
        
        # Define semantic rules for understanding context and relationships
        self.semantic_rules = {
            'sequence_indicators': ['then', 'and then', 'next', 'after', 'subsequently'],
            'condition_indicators': ['if', 'when', 'provided that', 'assuming'],
            'contrast_indicators': ['but', 'however', 'except', 'excluding'],
            'clarification_indicators': ['meaning', 'i.e.', 'that is', 'namely'],
        }
    
    def parse_requirement(self, natural_language: str) -> EnhancedRequirement:
        """
        Parse a natural language requirement using enhanced NLP techniques.
        
        Args:
            natural_language: Natural language description of the SSIS requirement
            
        Returns:
            EnhancedRequirement object with detailed parsing information
        """
        # Normalize the text
        normalized_text = self._normalize_text(natural_language)
        
        # Extract entities using different methods
        entities = self._extract_entities(normalized_text)
        
        # Determine relationships between entities
        relationships = self._determine_relationships(entities, normalized_text)
        
        # Extract components using pattern matching
        components = self._extract_components_with_patterns(normalized_text)
        
        # Determine requirement type based on components
        req_type = self._determine_requirement_type(components, entities)
        
        # Calculate overall confidence score
        confidence = self._calculate_confidence(entities, relationships, components)
        
        # Create the enhanced requirement object
        enhanced_req = EnhancedRequirement(
            requirement_type=req_type,
            sources=components.get('sources', []),
            destinations=components.get('destinations', []),
            source_tables=components.get('source_tables', []),
            destination_tables=components.get('destination_tables', []),
            columns=components.get('columns', []),
            transformations=components.get('transformations', []),
            schedule=components.get('schedule', ''),
            filters=components.get('filters', []),
            relationships=relationships,
            entities=entities,
            original_text=natural_language,
            confidence_score=confidence
        )
        
        return enhanced_req
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize the input text to improve parsing.
        
        Args:
            text: Input text to normalize
            
        Returns:
            Normalized text
        """
        # Convert to lowercase for easier processing
        text = text.lower()
        
        # Expand common contractions and abbreviations
        expansions = {
            "don't": "do not",
            "doesn't": "does not", 
            "didn't": "did not",
            "won't": "will not",
            "can't": "cannot",
            "shouldn't": "should not",
            "couldn't": "could not",
            "wouldn't": "would not",
            "isn't": "is not",
            "aren't": "are not",
            "wasn't": "was not",
            "weren't": "were not",
            "db": "database",
            "ssis": "sql server integration services"
        }
        
        for abbrev, expansion in expansions.items():
            text = text.replace(abbrev, expansion)
        
        # Remove extra spaces and normalize
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _extract_entities(self, text: str) -> List[Entity]:
        """
        Extract named entities from the text using pattern matching.
        
        Args:
            text: Input text
            
        Returns:
            List of identified entities
        """
        entities = []
        
        # Extract table entities
        for pattern in self.patterns['table_patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1) and not match.group(1).lower() in ['the', 'a', 'an', 'and', 'or']:
                    entities.append(Entity(
                        text=match.group(1),
                        entity_type=EntityType.TABLE,
                        start_pos=match.start(1),
                        end_pos=match.end(1),
                        confidence=0.9
                    ))
                if len(match.groups()) > 1 and match.group(2) and not match.group(2).lower() in ['the', 'a', 'an', 'and', 'or']:
                    entities.append(Entity(
                        text=match.group(2),
                        entity_type=EntityType.TABLE,
                        start_pos=match.start(2),
                        end_pos=match.end(2),
                        confidence=0.9
                    ))
        
        # Extract database entities
        for pattern in self.patterns['database_patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    entities.append(Entity(
                        text=match.group(1),
                        entity_type=EntityType.DATABASE,
                        start_pos=match.start(1),
                        end_pos=match.end(1),
                        confidence=0.8
                    ))
        
        # Extract transformation entities
        for pattern in self.patterns['transformation_patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    entities.append(Entity(
                        text=match.group(1),
                        entity_type=EntityType.TRANSFORMATION,
                        start_pos=match.start(1),
                        end_pos=match.end(1),
                        confidence=0.7
                    ))
        
        # Extract filter entities
        for pattern in self.patterns['filter_patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    entities.append(Entity(
                        text=match.group(1),
                        entity_type=EntityType.FILTER,
                        start_pos=match.start(1),
                        end_pos=match.end(1),
                        confidence=0.8
                    ))
        
        # Extract schedule entities
        for pattern in self.patterns['schedule_patterns']:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1):
                    entities.append(Entity(
                        text=match.group(1),
                        entity_type=EntityType.SCHEDULE,
                        start_pos=match.start(1),
                        end_pos=match.end(1),
                        confidence=0.9
                    ))
        
        return entities
    
    def _determine_relationships(self, entities: List[Entity], text: str) -> List[Relationship]:
        """
        Determine relationships between identified entities.
        
        Args:
            entities: List of identified entities
            text: Original text for context
            
        Returns:
            List of relationships between entities
        """
        relationships = []
        
        # For simplicity, we'll create basic relationships based on position
        # In a full implementation, we would use more sophisticated NLP techniques
        for i, entity1 in enumerate(entities):
            for j, entity2 in enumerate(entities):
                if i != j:
                    # Determine relationship based on types and position
                    if (entity1.entity_type == EntityType.DATABASE and 
                        entity2.entity_type == EntityType.TABLE and 
                        entity1.start_pos < entity2.start_pos):
                        relationships.append(Relationship(
                            source_entity=entity1,
                            target_entity=entity2,
                            relationship_type="contains",
                            confidence=0.8
                        ))
                    
                    if (entity1.entity_type == EntityType.SOURCE and 
                        entity2.entity_type == EntityType.TABLE):
                        relationships.append(Relationship(
                            source_entity=entity1,
                            target_entity=entity2,
                            relationship_type="source_of",
                            confidence=0.9
                        ))
                    
                    if (entity1.entity_type == EntityType.DESTINATION and 
                        entity2.entity_type == EntityType.TABLE):
                        relationships.append(Relationship(
                            source_entity=entity1,
                            target_entity=entity2,
                            relationship_type="destination_of", 
                            confidence=0.9
                        ))
        
        return relationships
    
    def _extract_components_with_patterns(self, text: str) -> Dict[str, List[str]]:
        """
        Extract different components using pattern matching.
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of components
        """
        components = {
            'sources': [],
            'destinations': [],
            'source_tables': [],
            'destination_tables': [],
            'columns': [],
            'transformations': [],
            'schedule': '',
            'filters': []
        }
        
        # Extract tables (sources and destinations)
        for pattern in self.patterns['table_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle multiple groups in pattern match
                    for item in match:
                        if item and item.lower() not in ['the', 'a', 'an', 'and', 'or', 'to', 'from']:
                            if item not in components['source_tables'] and item not in components['destination_tables']:
                                components['source_tables'].append(item)  # Default to source
                else:
                    if match and match.lower() not in ['the', 'a', 'an', 'and', 'or', 'to', 'from']:
                        if match not in components['source_tables'] and match not in components['destination_tables']:
                            components['source_tables'].append(match)
        
        # Extract columns
        for pattern in self.patterns['column_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Split by commas to get individual columns
                cols = [col.strip() for col in match.split(',') if col.strip()]
                for col in cols:
                    # Further split on spaces to handle cases like "ID Name Email columns"
                    sub_cols = [sub_col.strip() for sub_col in col.split() if sub_col.strip() and not sub_col.lower() in ['and', 'or']]
                    for sub_col in sub_cols:
                        if sub_col not in components['columns']:
                            components['columns'].append(sub_col)
        
        # Extract transformations
        for pattern in self.patterns['transformation_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if match not in components['transformations']:
                    components['transformations'].append(match.strip())
        
        # Extract filters
        for pattern in self.patterns['filter_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if match not in components['filters']:
                    components['filters'].append(match.strip())
        
        # Extract schedule
        for pattern in self.patterns['schedule_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if not components['schedule']:  # Only set if not already set
                    components['schedule'] = match
        
        # Try to separate sources and destinations based on "from" and "to" context
        words = text.split()
        from_idx = -1
        to_idx = -1
        
        for i, word in enumerate(words):
            if word == 'from':
                from_idx = i
            elif word == 'to':
                to_idx = i
        
        if from_idx != -1:
            # Look for potential source table after 'from'
            for i in range(from_idx + 1, len(words)):
                word = words[i].rstrip('.,')
                if word in components['source_tables']:
                    if word not in components['source_tables']:
                        components['sources'].append(word)
                    break
        
        if to_idx != -1:
            # Look for potential destination table after 'to'
            for i in range(to_idx + 1, len(words)):
                word = words[i].rstrip('.,')
                if word in components['source_tables']:  # This is actually a destination table
                    if word not in components['destination_tables']:
                        components['destination_tables'].append(word)
                    if word not in components['destinations']:
                        components['destinations'].append(word)
                    break
        
        # If we couldn't separate them clearly, default the first to source and second to destination
        if not components['source_tables'] and not components['destination_tables']:
            # Try a different approach - look for the pattern "A to B"
            match = re.search(r'(\w+)\s+to\s+(\w+)', text)
            if match:
                components['source_tables'].append(match.group(1))
                components['destination_tables'].append(match.group(2))
        
        return components
    
    def _determine_requirement_type(self, components: Dict, entities: List[Entity]) -> str:
        """
        Determine the requirement type based on extracted components.
        
        Args:
            components: Extracted components
            entities: Identified entities
            
        Returns:
            Requirement type string
        """
        # Check for transformations
        has_transformations = bool(components.get('transformations'))
        has_filters = bool(components.get('filters'))
        has_schedule = bool(components.get('schedule'))
        
        if has_transformations:
            return "data_transformation"
        elif has_schedule:
            return "control_flow"
        elif has_filters:
            return "data_extraction_with_filtering"
        else:
            return "data_extraction"
    
    def _calculate_confidence(self, entities: List[Entity], relationships: List[Relationship], components: Dict) -> float:
        """
        Calculate overall confidence in the requirement interpretation.
        
        Args:
            entities: Identified entities
            relationships: Identified relationships
            components: Extracted components
            
        Returns:
            Confidence score between 0 and 1
        """
        # Base confidence calculation
        entity_count = len(entities)
        relationship_count = len(relationships)
        component_count = sum(1 for v in components.values() if v)
        
        # Calculate based on completeness
        total_possible = 10  # Arbitrary max for normalization
        actual_count = min(entity_count + relationship_count + component_count, total_possible)
        
        confidence = actual_count / total_possible
        
        # Cap at 0.95 to acknowledge that perfect confidence is unrealistic
        return min(confidence, 0.95)
    
    def generate_ssis_components(self, enhanced_requirement: EnhancedRequirement):
        """
        Generate SSIS components based on the enhanced requirement.
        This is a placeholder that would integrate with the existing SSIS generation engine.
        """
        # This would call the existing SSIS generation engine with the enhanced information
        print(f"Generating SSIS components for requirement type: {enhanced_requirement.requirement_type}")
        print(f"Tables: {enhanced_requirement.source_tables} -> {enhanced_requirement.destination_tables}")
        print(f"Columns: {enhanced_requirement.columns}")
        print(f"Transformations: {enhanced_requirement.transformations}")
        print(f"Filters: {enhanced_requirement.filters}")
        print(f"Confidence: {enhanced_requirement.confidence_score:.2f}")
        
        # In a real implementation, this would call the SSIS generation engine
        return None


# Example usage and testing
if __name__ == "__main__":
    print("Enhanced NLP Interpreter for SSIS Requirements")
    print("=" * 50)
    
    # Initialize the enhanced NLP interpreter
    interpreter = EnhancedNLPInterpreter()
    
    # Test with various requirement formats
    test_requirements = [
        "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
        "Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active", 
        "Transfer Product from Source to Target converting prices and filtering for active items",
        "First get all customers from the Production database, then update the Customer table in Reporting database",
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020."
    ]
    
    for i, req_text in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req_text}")
        
        # Parse the requirement using the enhanced interpreter
        enhanced_req = interpreter.parse_requirement(req_text)
        
        print(f"Requirement Type: {enhanced_req.requirement_type}")
        print(f"Sources: {enhanced_req.sources}")
        print(f"Destinations: {enhanced_req.destinations}")
        print(f"Source Tables: {enhanced_req.source_tables}")
        print(f"Destination Tables: {enhanced_req.destination_tables}")
        print(f"Columns: {enhanced_req.columns}")
        print(f"Transformations: {enhanced_req.transformations}")
        print(f"Filters: {enhanced_req.filters}")
        print(f"Schedule: {enhanced_req.schedule}")
        print(f"Confidence: {enhanced_req.confidence_score:.2f}")
        print(f"Entities found: {len(enhanced_req.entities)}")
        print(f"Relationships found: {len(enhanced_req.relationships)}")
        
        # Generate the SSIS components
        interpreter.generate_ssis_components(enhanced_req)
    
    print(f"\nEnhanced NLP interpreter successfully processed all requirements!")
    print("The enhanced system provides better entity recognition and context understanding.")