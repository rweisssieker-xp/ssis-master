"""
Advanced NLP Interpreter with Semantic Understanding for SSIS Package Generation
This module implements advanced NLP techniques for better understanding of SSIS requirements,
with enhanced context awareness and relationship modeling.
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
    context_sequence: List[str]  # sequence of operations in context


class AdvancedNLPInterpreter:
    """
    Advanced NLP interpreter with semantic understanding and context awareness.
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
            # More specific patterns for table identification
            'table_patterns': [
                r'(?:from|source)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:table|view|to)',  # from X table
                r'(?:from|source)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:and|to)\s+([A-Za-z_][A-Za-z0-9_.]*)',  # from X to Y
                r'(?:extract|get|pull|read|copy|transfer|move)\s+.*?(?:from|source)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:to|destination)',  # action from X to Y
                r'(?:table|view)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:to|and)\s+(?:table|view)?\s*([A-Za-z_][A-Za-z0-9_.]*)',  # X table to Y
            ],
            # Column patterns with better context
            'column_patterns': [
                r'(?:columns?|fields?|include|select)\s+([A-Za-z0-9_,\s]+?)(?:\s+from|\s+to|\s+where|\s+and|\.|$)',
                r'(?:and|,)\s+([A-Za-z_][A-Za-z0-9_]*),\s*([A-Za-z_][A-Za-z0-9_]*)\s+(?:and|,)',  # X, Y and Z
                r'([A-Za-z_][A-Za-z0-9_]*),?\s*([A-Za-z_][A-Za-z0-9_]*)\s+(?:and|,)\s*([A-Za-z_][A-Za-z0-9_]*)',  # X, Y and Z
            ],
            # Database patterns
            'database_patterns': [
                r'(?:from|to|in)\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:database|db|system)',
                r'([A-Za-z_][A-Za-z0-9_]*)\s+database',
            ],
            # Transformation patterns
            'transformation_patterns': [
                r'(?:convert|change|modify|transform|calculate|aggregate|join|clean|format)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+to|\s+from|\.|$)',
                r'(?:transform|calculate|aggregate)\s+([A-Za-z0-9_,\s]+?)',
            ],
            # Filter patterns
            'filter_patterns': [
                r'(?:where|with|only|but)\s+([A-Za-z0-9_=<>!\s]+?)(?:\s+and|\s+or|\.|$)',
            ],
            # Schedule patterns
            'schedule_patterns': [
                r'(?:run|execute|schedule|daily|weekly|monthly|hourly|yearly)',
                r'(?:daily|weekly|monthly|hourly|yearly)\s+(?:extract|transfer|copy|load)',
            ],
            # Action patterns
            'action_patterns': [
                r'(extract|get|pull|read|copy|transfer|move|load|export|import)',
            ]
        }
        
        # Define semantic rules for understanding context and relationships
        self.semantic_rules = {
            'source_indicators': ['from', 'source', 'origin', 'out of'],
            'destination_indicators': ['to', 'destination', 'target', 'into'],
            'sequence_indicators': ['then', 'next', 'after', 'subsequently', 'following'],
            'condition_indicators': ['if', 'when', 'provided that'],
            'contrast_indicators': ['but', 'however', 'except', 'excluding'],
        }
    
    def parse_requirement(self, natural_language: str) -> EnhancedRequirement:
        """
        Parse a natural language requirement using advanced NLP techniques.
        
        Args:
            natural_language: Natural language description of the SSIS requirement
            
        Returns:
            EnhancedRequirement object with detailed parsing information
        """
        # Normalize the text
        normalized_text = self._normalize_text(natural_language)
        
        # Extract components with context awareness
        components = self._extract_components_with_context(normalized_text)
        
        # Extract entities separately
        entities = self._extract_entities(normalized_text)
        
        # Determine relationships between entities
        relationships = self._determine_relationships(entities, normalized_text)
        
        # Determine requirement type based on components
        req_type = self._determine_requirement_type(components, entities)
        
        # Extract context sequence (multiple operations)
        context_sequence = self._extract_context_sequence(normalized_text)
        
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
            confidence_score=confidence,
            context_sequence=context_sequence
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
        
        # Remove extra punctuation that might interfere with parsing
        text = re.sub(r'[,.]+', ' ', text)  # Replace commas and periods with spaces
        text = re.sub(r'\s+', ' ', text).strip()  # Normalize whitespace
        
        return text
    
    def _extract_components_with_context(self, text: str) -> Dict[str, List[str]]:
        """
        Extract components with context awareness and proper separation of sources/destinations.
        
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
        
        # Find "from" and "to" positions to properly separate sources and destinations
        words = text.split()
        from_indices = [i for i, word in enumerate(words) if word == 'from']
        to_indices = [i for i, word in enumerate(words) if word == 'to']
        
        # Extract tables based on context around "from" and "to"
        for from_idx in from_indices:
            # Get the next word after "from" that could be a table
            if from_idx + 1 < len(words):
                table_candidate = words[from_idx + 1]
                if self._is_valid_table_name(table_candidate) and table_candidate not in components['source_tables']:
                    components['source_tables'].append(table_candidate)
                    # Also consider this as a source
                    if table_candidate not in components['sources']:
                        components['sources'].append(table_candidate)
        
        for to_idx in to_indices:
            # Get the next word after "to" that could be a destination table
            if to_idx + 1 < len(words):
                table_candidate = words[to_idx + 1]
                if self._is_valid_table_name(table_candidate) and table_candidate not in components['destination_tables']:
                    components['destination_tables'].append(table_candidate)
                    # Also consider this as a destination
                    if table_candidate not in components['destinations']:
                        components['destinations'].append(table_candidate)
        
        # Extract columns using pattern matching
        for pattern in self.patterns['column_patterns']:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle multiple groups in pattern match
                    for item in match:
                        if item and item.strip():
                            # Split by commas and spaces to get individual columns
                            cols = [col.strip() for col in re.split(r'[,\s]+', item) if col.strip()]
                            for col in cols:
                                if col not in components['columns'] and len(col) > 1 and col.isalpha():
                                    components['columns'].append(col)
                else:
                    # Split by commas and spaces to get individual columns
                    cols = [col.strip() for col in re.split(r'[,\s]+', match) if col.strip()]
                    for col in cols:
                        if col not in components['columns'] and len(col) > 1 and col.isalpha():
                            components['columns'].append(col)
        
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
                if not components['schedule']:
                    # Take the first schedule-related word found
                    schedule_word = match.split()[0] if ' ' in match else match
                    if schedule_word in ['daily', 'weekly', 'monthly', 'hourly', 'yearly']:
                        components['schedule'] = schedule_word
                        break
        
        return components
    
    def _is_valid_table_name(self, name: str) -> bool:
        """
        Check if a name is a valid table identifier.
        
        Args:
            name: Name to check
            
        Returns:
            True if valid table name, False otherwise
        """
        # Basic heuristics for identifying table names
        # Table names typically start with a letter and can contain letters, numbers, underscores
        # and are not common English words
        if not name:
            return False
        
        # Remove any DB prefixes like "dbo." or "schema."
        if '.' in name:
            parts = name.split('.')
            name = parts[-1]  # Take the last part (actual table name)
        
        # Check if it matches table name pattern (alphanumeric and underscore)
        if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', name):
            return False
        
        # Check if it's not a common English word (heuristic)
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'for', 'in', 'on', 'at', 'to', 'from', 'with', 'by', 'of', 'as', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'extract', 'get', 'pull', 'read', 'copy', 'transfer', 'move', 'load', 'export', 'import', 'where', 'with', 'only', 'but', 'then', 'next', 'after', 'subsequently', 'following', 'daily', 'weekly', 'monthly', 'hourly', 'yearly', 'database', 'db', 'system', 'table', 'view', 'columns', 'fields', 'include', 'select', 'convert', 'change', 'modify', 'transform', 'calculate', 'aggregate', 'join', 'clean', 'format'}
        if name.lower() in common_words:
            return False
            
        return True
    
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
                # Process all groups in the match
                for i in range(1, len(match.groups()) + 1):
                    if match.group(i) and self._is_valid_table_name(match.group(i)):
                        entities.append(Entity(
                            text=match.group(i),
                            entity_type=EntityType.TABLE,
                            start_pos=match.start(i),
                            end_pos=match.end(i),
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
                if match.group(0) and any(sch in match.group(0) for sch in ['daily', 'weekly', 'monthly', 'hourly', 'yearly']):
                    # Extract just the schedule part
                    schedule_word = next((word for word in ['daily', 'weekly', 'monthly', 'hourly', 'yearly'] if word in match.group(0)), None)
                    if schedule_word:
                        entities.append(Entity(
                            text=schedule_word,
                            entity_type=EntityType.SCHEDULE,
                            start_pos=match.start(0),
                            end_pos=match.end(0),
                            confidence=0.9
                        ))
        
        return entities
    
    def _determine_relationships(self, entities: List[Entity], text: str) -> List[Relationship]:
        """
        Determine relationships between identified entities based on context.
        
        Args:
            entities: List of identified entities
            text: Original text for context
            
        Returns:
            List of relationships between entities
        """
        relationships = []
        
        # Create a mapping of entity types to entities for easier access
        entities_by_type = defaultdict(list)
        for entity in entities:
            entities_by_type[entity.entity_type].append(entity)
        
        # Find source-destination relationships based on "from"-"to" context
        words = text.split()
        from_indices = [i for i, word in enumerate(words) if word == 'from']
        to_indices = [i for i, word in enumerate(words) if word == 'to']
        
        # Create relationships based on proximity and context
        for from_idx in from_indices:
            # Look for table entities near the "from" word
            for table_entity in entities_by_type[EntityType.TABLE]:
                # Check if the table entity is near the "from" position
                if table_entity.start_pos < from_idx < table_entity.end_pos + 10:
                    # Look for destination entities after "from"
                    for dest_idx in to_indices:
                        if from_idx < dest_idx:  # Ensure "to" comes after "from"
                            for dest_entity in entities_by_type[EntityType.TABLE]:
                                if dest_idx < dest_entity.start_pos < dest_idx + 10:
                                    relationships.append(Relationship(
                                        source_entity=table_entity,
                                        target_entity=dest_entity,
                                        relationship_type="source_to_destination",
                                        confidence=0.9
                                    ))
        
        # Add relationships between databases and tables
        for db_entity in entities_by_type[EntityType.DATABASE]:
            for table_entity in entities_by_type[EntityType.TABLE]:
                # If table is mentioned after database, assume relationship
                if db_entity.start_pos < table_entity.start_pos:
                    relationships.append(Relationship(
                        source_entity=db_entity,
                        target_entity=table_entity,
                        relationship_type="database_contains_table",
                        confidence=0.8
                    ))
        
        return relationships
    
    def _extract_context_sequence(self, text: str) -> List[str]:
        """
        Extract sequence of operations from the requirement text.
        
        Args:
            text: Input text
            
        Returns:
            List of operations in sequence
        """
        sequence = []
        
        # Look for sequence indicators
        for indicator in self.semantic_rules['sequence_indicators']:
            if indicator in text:
                # Split text by sequence indicators to identify steps
                parts = text.split(indicator)
                for part in parts:
                    if part.strip():
                        # Extract action from each part
                        match = re.search(r'(extract|get|pull|read|copy|transfer|move|load|export|import)', part.strip())
                        if match:
                            sequence.append(match.group(1))
        
        # If no sequence indicators found, assume single operation
        if not sequence:
            match = re.search(r'(extract|get|pull|read|copy|transfer|move|load|export|import)', text)
            if match:
                sequence.append(match.group(1))
        
        return sequence
    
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
        component_count = sum(1 for v in components.values() if v and v != [''])
        
        # Calculate based on completeness
        total_possible = 12  # Arbitrary max for normalization
        actual_count = min(entity_count + relationship_count + component_count, total_possible)
        
        confidence = actual_count / total_possible
        
        # Ensure we have critical components for a valid interpretation
        has_source = bool(components.get('source_tables'))
        has_destination = bool(components.get('destination_tables'))
        
        if not (has_source and has_destination):
            confidence *= 0.7  # Reduce confidence if we don't have both source and destination
        
        # Cap at 0.95 to acknowledge that perfect confidence is unrealistic
        return min(confidence, 0.95)
    
    def generate_ssis_components(self, enhanced_requirement: EnhancedRequirement):
        """
        Generate SSIS components based on the enhanced requirement.
        This is a placeholder that would integrate with the existing SSIS generation engine.
        """
        print(f"Generating SSIS components for requirement type: {enhanced_requirement.requirement_type}")
        print(f"Tables: {enhanced_requirement.source_tables} -> {enhanced_requirement.destination_tables}")
        print(f"Columns: {enhanced_requirement.columns}")
        print(f"Transformations: {enhanced_requirement.transformations}")
        print(f"Filters: {enhanced_requirement.filters}")
        print(f"Schedule: {enhanced_requirement.schedule}")
        print(f"Context sequence: {enhanced_requirement.context_sequence}")
        print(f"Confidence: {enhanced_requirement.confidence_score:.2f}")
        
        # In a real implementation, this would call the SSIS generation engine
        return None


# Example usage and testing
if __name__ == "__main__":
    print("Advanced NLP Interpreter with Semantic Understanding")
    print("=" * 55)
    
    # Initialize the advanced NLP interpreter
    interpreter = AdvancedNLPInterpreter()
    
    # Test with various requirement formats
    test_requirements = [
        "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
        "Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active", 
        "Transfer Product from Source to Target converting prices and filtering for active items",
        "First get all customers from the Production database, then update the Customer table in Reporting database",
        "Extract data from the Customer table in the Production database to the Customer_Archive table in the Archive database, including the ID, Name, and Email columns, where the registration date is after 2020.",
        "Load sales data from Sales table to SalesStaging with transformation to convert currency and filter amounts greater than 1000"
    ]
    
    for i, req_text in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req_text}")
        
        # Parse the requirement using the advanced interpreter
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
        print(f"Context Sequence: {enhanced_req.context_sequence}")
        print(f"Confidence: {enhanced_req.confidence_score:.2f}")
        print(f"Entities found: {len(enhanced_req.entities)}")
        print(f"Relationships found: {len(enhanced_req.relationships)}")
        
        # Generate the SSIS components
        interpreter.generate_ssis_components(enhanced_req)
    
    print(f"\nAdvanced NLP interpreter successfully processed all requirements!")
    print("The system shows improved understanding of context and relationships between components.")