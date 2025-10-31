"""
Natural Language Querying System for SSIS
This module allows users to describe data transformations and operations using natural language.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json


class QueryType(Enum):
    """Types of natural language queries"""
    DATA_EXTRACTION = "data_extraction"
    DATA_TRANSFORMATION = "data_transformation"
    DATA_LOADING = "data_loading"
    DATA_VALIDATION = "data_validation"
    CONTROL_FLOW = "control_flow"
    REPORTING = "reporting"


@dataclass
class ParsedQuery:
    """Represents a parsed natural language query"""
    query_type: QueryType
    entities: Dict[str, Any]  # Extracted entities like tables, columns, etc.
    actions: List[str]  # Actions to perform
    conditions: List[str]  # Conditions/filters
    transformations: List[str]  # Transformations to apply
    source: str  # Source of the data
    destination: str  # Destination for the data
    original_query: str  # Original query string


class NLQueryParser:
    """
    Parser for natural language queries about data operations
    """
    
    def __init__(self):
        # Define patterns for different aspects of queries
        self.patterns = {
            'extraction': [
                r'extract.*from.*to',
                r'get.*from.*to',
                r'pull.*from.*to',
                r'read.*from.*to',
                r'load.*from.*to'
            ],
            'transformation': [
                r'convert.*to',
                r'change.*to',
                r'modify.*to',
                r'transform.*to',
                r'calculate.*as',
                r'aggregate.*by',
                r'join.*with',
                r'lookup.*in'
            ],
            'loading': [
                r'load.*into',
                r'insert.*into',
                r'upload.*to',
                r'copy.*to',
                r'move.*to'
            ],
            'validation': [
                r'validate.*data',
                r'check.*for',
                r'verify.*is',
                r'audit.*for'
            ],
            'control_flow': [
                r'schedule.*to',
                r'run.*every',
                r'execute.*when',
                r'process.*after'
            ]
        }
        
        # Define patterns for entities
        self.entity_patterns = {
            'table': r'[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)?',  # May include schema
            'column': r'[A-Za-z_][A-Za-z0-9_]*',
            'database': r'[A-Za-z_][A-Za-z0-9_]*',
            'condition': r'(?:where|with|having)\s+[^.!?]+?(?=\s*(?:and|or|\.|!|\?|$))',
            'value': r'\'[^\']*\'|"[^"]*"|\d+(?:\.\d+)?|TRUE|FALSE|null',
            'transformation': r'calculate|aggregate|sum|count|avg|min|max|concat|upper|lower|replace|substring'
        }
    
    def parse_query(self, query: str) -> Optional[ParsedQuery]:
        """
        Parse a natural language query and extract its components.
        
        Args:
            query: Natural language query string
            
        Returns:
            ParsedQuery object with extracted components, or None if parsing fails
        """
        query_lower = query.lower().strip()
        
        # Determine query type based on patterns
        query_type = self._determine_query_type(query_lower)
        
        # Extract entities
        entities = self._extract_entities(query)
        
        # Extract conditions
        conditions = self._extract_conditions(query_lower)
        
        # Extract transformations
        transformations = self._extract_transformations(query_lower)
        
        # Extract actions
        actions = self._extract_actions(query_lower)
        
        # Determine source and destination
        source, destination = self._extract_source_destination(query)
        
        return ParsedQuery(
            query_type=query_type,
            entities=entities,
            actions=actions,
            conditions=conditions,
            transformations=transformations,
            source=source,
            destination=destination,
            original_query=query
        )
    
    def _determine_query_type(self, query_lower: str) -> QueryType:
        """Determine the type of query based on patterns"""
        for query_type, type_patterns in self.patterns.items():
            for pattern in type_patterns:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    # Convert string to enum value
                    for qt in QueryType:
                        if qt.value.replace('_', ' ') in query_type.value.replace('_', ' ') or \
                           query_type.value.replace('_', ' ') in qt.value.replace('_', ' '):
                            return qt
        
        # Default to DATA_EXTRACTION if no specific pattern matches
        return QueryType.DATA_EXTRACTION
    
    def _extract_entities(self, query: str) -> Dict[str, List[str]]:
        """Extract entities like tables, columns, etc. from the query"""
        entities = {
            'tables': [],
            'columns': [],
            'databases': [],
            'values': []
        }
        
        # Extract table names
        table_matches = re.findall(self.entity_patterns['table'], query)
        for match in table_matches:
            if '.' in match:  # Likely schema.table format
                parts = match.split('.')
                if len(parts) == 2:
                    entities['databases'].append(parts[0])
                    entities['tables'].append(match)
                else:
                    entities['tables'].append(match)
            else:
                entities['tables'].append(match)
        
        # Extract values (strings, numbers)
        value_matches = re.findall(self.entity_patterns['value'], query)
        entities['values'] = value_matches
        
        # Remove duplicates while preserving order
        for key in entities:
            seen = set()
            unique_list = []
            for item in entities[key]:
                if item not in seen:
                    seen.add(item)
                    unique_list.append(item)
            entities[key] = unique_list
        
        return entities
    
    def _extract_conditions(self, query_lower: str) -> List[str]:
        """Extract conditions/filters from the query"""
        conditions = []
        
        condition_matches = re.findall(self.entity_patterns['condition'], query_lower)
        for match in condition_matches:
            # Clean up the condition
            clean_condition = match.strip()
            if clean_condition.lower().startswith('where '):
                clean_condition = clean_condition[6:]  # Remove 'where '
            elif clean_condition.lower().startswith('with '):
                clean_condition = clean_condition[5:]  # Remove 'with '
            elif clean_condition.lower().startswith('having '):
                clean_condition = clean_condition[7:]  # Remove 'having '
            
            conditions.append(clean_condition.strip())
        
        return conditions
    
    def _extract_transformations(self, query_lower: str) -> List[str]:
        """Extract transformations from the query"""
        transformations = []
        
        for trans_pattern in self.entity_patterns['transformation'].split('|'):
            if trans_pattern in query_lower:
                transformations.append(trans_pattern)
        
        # Look for specific transformation patterns
        transform_matches = re.findall(r'(calculate|aggregate|sum|count|avg|min|max)\s+([^,.\n]+)', query_lower)
        for action, target in transform_matches:
            transformations.append(f"{action} {target}")
        
        return transformations
    
    def _extract_actions(self, query_lower: str) -> List[str]:
        """Extract actions from the query"""
        actions = []
        
        # Find action verbs
        action_patterns = [
            r'(extract|get|pull|read|load|move|copy|transfer)',
            r'(transform|convert|change|modify|calculate|aggregate|join)',
            r'(validate|check|verify|audit)',
            r'(insert|upload|add|write)'
        ]
        
        for pattern in action_patterns:
            matches = re.findall(pattern, query_lower)
            actions.extend(matches)
        
        return list(set(actions))  # Remove duplicates
    
    def _extract_source_destination(self, query: str) -> Tuple[str, str]:
        """Extract source and destination from the query"""
        source = ""
        destination = ""
        
        # Look for "from X to Y" pattern
        from_to_match = re.search(r'from\s+([^.]+?)(?:\s+to\s+([^.]+)|\.|$)', query, re.IGNORECASE)
        if from_to_match:
            source = from_to_match.group(1).strip()
            
            # Check if there's also a destination
            if from_to_match.group(2):
                destination = from_to_match.group(2).strip()
        
        # If no "from X to Y" pattern, look for "from X" and "to Y" separately
        if not source:
            from_match = re.search(r'from\s+([^\s,.;]+)', query, re.IGNORECASE)
            if from_match:
                source = from_match.group(1).strip()
        
        if not destination:
            to_match = re.search(r'to\s+([^\s,.;]+)', query, re.IGNORECASE)
            if to_match:
                destination = to_match.group(1).strip()
        
        return source, destination


class NLQueryProcessor:
    """
    Processor that handles natural language queries and converts them to operations
    """
    
    def __init__(self):
        self.parser = NLQueryParser()
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a natural language query and return a structured representation
        that can be used to generate SSIS components.
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary with structured query information
        """
        parsed_query = self.parser.parse_query(query)
        
        if not parsed_query:
            return {
                'success': False,
                'error': 'Could not parse the query',
                'original_query': query
            }
        
        # Create structured representation
        structured_query = {
            'success': True,
            'query_type': parsed_query.query_type.value,
            'entities': parsed_query.entities,
            'actions': parsed_query.actions,
            'conditions': parsed_query.conditions,
            'transformations': parsed_query.transformations,
            'source': parsed_query.source,
            'destination': parsed_query.destination,
            'original_query': parsed_query.original_query,
            'ssis_components': self._generate_ssis_components(parsed_query)
        }
        
        return structured_query
    
    def _generate_ssis_components(self, parsed_query: ParsedQuery) -> List[Dict[str, Any]]:
        """
        Generate suggested SSIS components based on the parsed query.
        """
        components = []
        
        # Add connection managers
        if parsed_query.source:
            components.append({
                'type': 'ConnectionManager',
                'subtype': 'OLEDB',
                'name': f'CONN_Source_{parsed_query.source.replace(" ", "_")}',
                'description': f'Connection to source: {parsed_query.source}'
            })
        
        if parsed_query.destination:
            components.append({
                'type': 'ConnectionManager',
                'subtype': 'OLEDB', 
                'name': f'CONN_Destination_{parsed_query.destination.replace(" ", "_")}',
                'description': f'Connection to destination: {parsed_query.destination}'
            })
        
        # Add data flow task if both source and destination exist
        if parsed_query.source and parsed_query.destination:
            components.append({
                'type': 'DataFlowTask',
                'name': f'DFT_{parsed_query.source.replace(" ", "_")}_To_{parsed_query.destination.replace(" ", "_")}',
                'description': f'Data flow from {parsed_query.source} to {parsed_query.destination}'
            })
            
            # Add source component
            components.append({
                'type': 'SourceComponent',
                'name': f'SRC_{parsed_query.source.replace(" ", "_")}',
                'description': f'Source component for {parsed_query.source}'
            })
            
            # Add destination component
            components.append({
                'type': 'DestinationComponent',
                'name': f'DEST_{parsed_query.destination.replace(" ", "_")}',
                'description': f'Destination component for {parsed_query.destination}'
            })
        
        # Add transformations
        if parsed_query.transformations:
            for i, transformation in enumerate(parsed_query.transformations):
                components.append({
                    'type': 'Transformation',
                    'name': f'TRANS_{transformation.replace(" ", "_")}_{i+1}',
                    'description': f'Transformation: {transformation}'
                })
        
        # Add conditional logic if conditions exist
        if parsed_query.conditions:
            components.append({
                'type': 'ConditionalSplit',
                'name': 'COND_Filter',
                'description': f'Filter based on conditions: {", ".join(parsed_query.conditions)}'
            })
        
        # Add SQL task if it's a control flow operation
        if parsed_query.query_type == QueryType.CONTROL_FLOW:
            components.append({
                'type': 'SQLTask',
                'name': 'T_ControlFlow',
                'description': 'Control flow task based on query'
            })
        
        return components
    
    def suggest_improvements(self, query: str) -> List[str]:
        """
        Suggest improvements to the natural language query.
        
        Args:
            query: Original query string
            
        Returns:
            List of suggestions for improving the query
        """
        suggestions = []
        parsed_query = self.parser.parse_query(query)
        
        if not parsed_query:
            suggestions.append("The query could not be parsed. Please use clear, specific language.")
            return suggestions
        
        # Check if query has both source and destination
        if not parsed_query.source:
            suggestions.append("Specify a source in your query (e.g., 'from TableName')")
        
        if not parsed_query.destination:
            suggestions.append("Specify a destination in your query (e.g., 'to TableName')")
        
        # Check if query is specific enough
        if len(query.split()) < 4:
            suggestions.append("Your query is quite brief. Adding more details will help generate better components.")
        
        # Check if query has conditions but no clear action
        if parsed_query.conditions and not any(action in ['filter', 'validate', 'check'] for action in parsed_query.actions):
            suggestions.append("Consider specifying what to do with the filtered data.")
        
        return suggestions


class NaturalLanguageQuerySystem:
    """
    Main system for natural language querying of data operations
    """
    
    def __init__(self):
        self.processor = NLQueryProcessor()
    
    def query(self, natural_language: str) -> Dict[str, Any]:
        """
        Process a natural language query and return structured results.
        
        Args:
            natural_language: Natural language query about data operations
            
        Returns:
            Dictionary with structured results and suggested SSIS components
        """
        return self.processor.process_query(natural_language)
    
    def get_suggestions(self, query: str) -> List[str]:
        """
        Get suggestions to improve the natural language query.
        
        Args:
            query: Query string to analyze
            
        Returns:
            List of suggestions
        """
        return self.processor.suggest_improvements(query)
    
    def generate_query_examples(self) -> List[str]:
        """
        Generate examples of valid queries.
        
        Returns:
            List of example queries
        """
        examples = [
            "Extract customer data from Customer table to CustomerStaging table where status is active",
            "Load sales data from Sales table to DataWarehouse, aggregating daily totals",
            "Move orders from Orders to Archive table if order date is older than 1 year",
            "Transform currency values from USD to EUR in the Payments table",
            "Validate email format in Customer table and report invalid entries",
            "Calculate monthly revenue totals from Sales table grouped by region"
        ]
        return examples


# Example usage and testing
if __name__ == "__main__":
    print("Natural Language Querying System for SSIS")
    print("=" * 45)
    
    # Initialize the system
    nlq_system = NaturalLanguageQuerySystem()
    
    # Test queries
    test_queries = [
        "Extract customer data from Customer table to CustomerStaging table where status is active",
        "Load sales data from Sales table to DataWarehouse, aggregating daily totals",
        "Move orders from Orders to Archive table if order date is older than 1 year",
        "Transform currency values from USD to EUR in the Payments table",
        "Validate email format in Customer table and report invalid entries",
        "Calculate monthly revenue totals from Sales table grouped by region"
    ]
    
    print("\nProcessing test queries:")
    print("-" * 30)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nQuery {i}: {query}")
        
        # Process the query
        result = nlq_system.query(query)
        
        if result['success']:
            print(f"  Type: {result['query_type']}")
            print(f"  Source: {result['source']}")
            print(f"  Destination: {result['destination']}")
            print(f"  Actions: {result['actions']}")
            print(f"  Conditions: {result['conditions']}")
            print(f"  Transformations: {result['transformations']}")
            print(f"  SSIS Components suggested: {len(result['ssis_components'])}")
            
            # Show first few components
            for j, component in enumerate(result['ssis_components'][:3]):
                print(f"    {j+1}. {component['type']}: {component['name']}")
            
            if len(result['ssis_components']) > 3:
                print(f"    ... and {len(result['ssis_components']) - 3} more")
        else:
            print(f"  Error: {result['error']}")
        
        # Show suggestions
        suggestions = nlq_system.get_suggestions(query)
        if suggestions:
            print(f"  Suggestions: {', '.join(suggestions)}")
    
    print(f"\nExample queries for reference:")
    examples = nlq_system.generate_query_examples()
    for i, example in enumerate(examples, 1):
        print(f"  {i}. {example}")
    
    print(f"\nNatural Language Querying system successfully implemented!")
    print("Users can now describe data operations in natural language and get SSIS component suggestions.")