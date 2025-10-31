"""
Natural Language Transformation System
This module allows users to describe data transformations using natural language 
and converts them into SSIS package components.
"""

import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json


class TransformationType(Enum):
    """Types of data transformations"""
    COLUMN_MAPPING = "column_mapping"
    DATA_CLEANING = "data_cleaning"
    DATA_CONVERSION = "data_conversion"
    CALCULATION = "calculation"
    AGGREGATION = "aggregation"
    JOIN_OPERATION = "join_operation"
    FILTERING = "filtering"
    SORTING = "sorting"
    CONDITIONAL_LOGIC = "conditional_logic"
    LOOKUP = "lookup"
    STRING_MANIPULATION = "string_manipulation"
    DATE_TIME_PROCESSING = "date_time_processing"
    ERROR_HANDLING = "error_handling"


@dataclass
class TransformationInstruction:
    """Represents a parsed transformation instruction"""
    transformation_type: TransformationType
    source_columns: List[str]
    target_columns: List[str]
    transformation_logic: str
    parameters: Dict[str, Any]
    confidence: float  # 0.0 to 1.0
    complexity: str  # "simple", "medium", "complex"


@dataclass
class TransformationPlan:
    """Represents a complete transformation plan"""
    instructions: List[TransformationInstruction]
    source_entities: List[str]
    target_entities: List[str]
    required_components: List[str]
    estimated_complexity: str
    estimated_development_hours: float
    confidence_score: float


class NLTransformationParser:
    """
    Parser that understands natural language transformation instructions
    """
    
    def __init__(self):
        # Define transformation patterns
        self.transformation_patterns = {
            TransformationType.COLUMN_MAPPING: [
                r'map\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+to\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'change\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+to\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'rename\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+as\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.DATA_CLEANING: [
                r'clean\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'remove\s+duplicates\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'eliminate\s+nulls?\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'strip\s+whitespace\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.DATA_CONVERSION: [
                r'convert\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+to\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'cast\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+as\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'change\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+type\s+to\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.CALCULATION: [
                r'calculate\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+as\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'compute\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+=\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'add\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+where\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))'
            ],
            TransformationType.AGGREGATION: [
                r'(sum|count|avg|min|max)\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'aggregate\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+by\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'group\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+by\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.JOIN_OPERATION: [
                r'join\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+with\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'merge\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+and\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'combine\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+with\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.FILTERING: [
                r'filter\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+where\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'select\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+where\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'exclude\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+when\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))'
            ],
            TransformationType.SORTING: [
                r'sort\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+by\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'order\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+by\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'arrange\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+by\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.CONDITIONAL_LOGIC: [
                r'if\s+([^.]+?)\s+then\s+([^.]+?)(?=\s*(?:else|and|\.|!|\?|$))',
                r'when\s+([^.]+?)\s+set\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'case\s+([^.]+?)\s+when\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))'
            ],
            TransformationType.LOOKUP: [
                r'lookup\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+in\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'find\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'match\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+against\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.STRING_MANIPULATION: [
                r'(upper|lower|trim|substring|concat|replace)\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'make\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+(uppercase|lowercase)',
                r'extract\s+(substring|part)\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.DATE_TIME_PROCESSING: [
                r'(year|month|day|hour|minute|second)\s+from\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'format\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+as\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))',
                r'calculate\s+(age|difference)\s+between\s+([A-Za-z_][A-Za-z0-9_,\s]+)'
            ],
            TransformationType.ERROR_HANDLING: [
                r'handle\s+errors\s+in\s+([A-Za-z_][A-Za-z0-9_,\s]+)',
                r'on\s+error\s+([^.]+?)(?=\s*(?:continue|stop|\.|!|\?|$))',
                r'if\s+([A-Za-z_][A-Za-z0-9_,\s]+)\s+fails\s+([^.]+?)(?=\s*(?:and|\.|!|\?|$))'
            ]
        }
        
        # Define synonyms and variations
        self.synonyms = {
            'map': ['map', 'assign', 'link', 'associate'],
            'clean': ['clean', 'sanitize', 'purge', 'tidy'],
            'convert': ['convert', 'transform', 'cast', 'change'],
            'calculate': ['calculate', 'compute', 'derive', 'generate'],
            'filter': ['filter', 'select', 'exclude', 'omit'],
            'join': ['join', 'merge', 'combine', 'unite'],
            'sort': ['sort', 'order', 'arrange', 'rank'],
            'lookup': ['lookup', 'find', 'match', 'search'],
            'aggregate': ['sum', 'count', 'avg', 'min', 'max', 'aggregate'],
            'string': ['upper', 'lower', 'trim', 'substring', 'concat', 'replace', 'string'],
            'date': ['year', 'month', 'day', 'hour', 'minute', 'second', 'date'],
            'error': ['error', 'handle', 'catch', 'recover']
        }
    
    def parse_transformation(self, instruction: str) -> List[TransformationInstruction]:
        """
        Parse a natural language transformation instruction.
        
        Args:
            instruction: Natural language instruction
            
        Returns:
            List of transformation instructions
        """
        instructions = []
        instruction_lower = instruction.lower().strip()
        
        # Try to match each transformation type
        for transform_type, patterns in self.transformation_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, instruction_lower)
                for match in matches:
                    instruction_obj = self._create_instruction_from_match(
                        instruction, transform_type, match
                    )
                    if instruction_obj:
                        instructions.append(instruction_obj)
        
        # If no matches found, try more general pattern matching
        if not instructions:
            general_instructions = self._parse_general_instruction(instruction)
            instructions.extend(general_instructions)
        
        return instructions
    
    def _create_instruction_from_match(self, instruction: str, 
                                      transform_type: TransformationType,
                                      match) -> Optional[TransformationInstruction]:
        """Create an instruction object from a regex match"""
        try:
            groups = match.groups()
            
            # Extract source and target columns
            source_columns = []
            target_columns = []
            
            # For most patterns, first group is source, second is target
            if len(groups) >= 2:
                source_columns = [col.strip() for col in groups[0].split(',') if col.strip()]
                target_columns = [col.strip() for col in groups[1].split(',') if col.strip()]
            elif len(groups) == 1:
                source_columns = [col.strip() for col in groups[0].split(',') if col.strip()]
            
            # Create instruction
            instruction_obj = TransformationInstruction(
                transformation_type=transform_type,
                source_columns=source_columns,
                target_columns=target_columns,
                transformation_logic=instruction,
                parameters={
                    'regex_groups': groups,
                    'match_start': match.start(),
                    'match_end': match.end()
                },
                confidence=self._calculate_confidence(transform_type, groups),
                complexity="simple"  # Will be updated later
            )
            
            # Update complexity based on instruction
            instruction_obj.complexity = self._determine_complexity(instruction_obj)
            
            return instruction_obj
            
        except Exception as e:
            # If parsing fails, return None
            return None
    
    def _calculate_confidence(self, transform_type: TransformationType, groups: Tuple) -> float:
        """Calculate confidence based on transformation type and matched groups"""
        base_confidence = 0.8  # Default confidence
        
        # Adjust based on the number of groups matched
        if len(groups) == 1:
            base_confidence = 0.6
        elif len(groups) == 0:
            base_confidence = 0.4
        
        # Adjust based on transformation type specificity
        type_specificity = {
            TransformationType.COLUMN_MAPPING: 0.9,
            TransformationType.DATA_CLEANING: 0.7,
            TransformationType.DATA_CONVERSION: 0.8,
            TransformationType.CALCULATION: 0.9,
            TransformationType.AGGREGATION: 0.8,
            TransformationType.JOIN_OPERATION: 0.7,
            TransformationType.FILTERING: 0.8,
            TransformationType.SORTING: 0.6,
            TransformationType.CONDITIONAL_LOGIC: 0.6,
            TransformationType.LOOKUP: 0.7,
            TransformationType.STRING_MANIPULATION: 0.7,
            TransformationType.DATE_TIME_PROCESSING: 0.7,
            TransformationType.ERROR_HANDLING: 0.6
        }
        
        return base_confidence * type_specificity.get(transform_type, 0.7)
    
    def _determine_complexity(self, instruction: TransformationInstruction) -> str:
        """Determine the complexity of an instruction"""
        # Simple complexity for basic operations
        if instruction.transformation_type in [
            TransformationType.COLUMN_MAPPING,
            TransformationType.DATA_CLEANING,
            TransformationType.DATA_CONVERSION,
            TransformationType.SORTING
        ]:
            return "simple"
        
        # Medium complexity for calculations and transformations
        elif instruction.transformation_type in [
            TransformationType.CALCULATION,
            TransformationType.AGGREGATION,
            TransformationType.FILTERING,
            TransformationType.STRING_MANIPULATION
        ]:
            return "medium"
        
        # Complex for joins, conditionals, and error handling
        elif instruction.transformation_type in [
            TransformationType.JOIN_OPERATION,
            TransformationType.CONDITIONAL_LOGIC,
            TransformationType.LOOKUP,
            TransformationType.ERROR_HANDLING
        ]:
            return "complex"
        
        # Default to medium complexity
        return "medium"
    
    def _parse_general_instruction(self, instruction: str) -> List[TransformationInstruction]:
        """Parse a general instruction by extracting verbs and nouns"""
        instructions = []
        
        # Extract verbs (actions)
        verbs = self._extract_verbs(instruction)
        
        # Extract nouns (entities)
        nouns = self._extract_nouns(instruction)
        
        # If we have both verbs and nouns, guess the transformation type
        if verbs and nouns:
            # Guess transformation type based on the first verb
            first_verb = verbs[0].lower()
            transform_type = self._guess_transformation_type(first_verb)
            
            instruction_obj = TransformationInstruction(
                transformation_type=transform_type,
                source_columns=nouns,
                target_columns=[],
                transformation_logic=instruction,
                parameters={
                    'verbs': verbs,
                    'nouns': nouns
                },
                confidence=0.5,  # Lower confidence for general parsing
                complexity="simple"
            )
            
            instruction_obj.complexity = self._determine_complexity(instruction_obj)
            instructions.append(instruction_obj)
        
        return instructions
    
    def _extract_verbs(self, instruction: str) -> List[str]:
        """Extract verbs from instruction"""
        # Simple verb extraction - in a real system, this would use NLP
        words = instruction.lower().split()
        verbs = []
        
        # Look for known verbs
        for word in words:
            clean_word = word.strip('.,!?;"\'[]{}()')
            if any(clean_word in synonyms for synonyms in self.synonyms.values()):
                verbs.append(clean_word)
        
        return verbs
    
    def _extract_nouns(self, instruction: str) -> List[str]:
        """Extract nouns from instruction"""
        # Simple noun extraction - in a real system, this would use NLP
        words = instruction.lower().split()
        nouns = []
        
        # Look for column/table names (words that look like identifiers)
        for word in words:
            clean_word = word.strip('.,!?;"\'[]{}()')
            if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', clean_word):
                nouns.append(clean_word)
        
        return nouns
    
    def _guess_transformation_type(self, verb: str) -> TransformationType:
        """Guess transformation type based on verb"""
        verb_map = {
            'map': TransformationType.COLUMN_MAPPING,
            'rename': TransformationType.COLUMN_MAPPING,
            'change': TransformationType.COLUMN_MAPPING,
            'clean': TransformationType.DATA_CLEANING,
            'remove': TransformationType.DATA_CLEANING,
            'eliminate': TransformationType.DATA_CLEANING,
            'convert': TransformationType.DATA_CONVERSION,
            'cast': TransformationType.DATA_CONVERSION,
            'calculate': TransformationType.CALCULATION,
            'compute': TransformationType.CALCULATION,
            'sum': TransformationType.AGGREGATION,
            'count': TransformationType.AGGREGATION,
            'avg': TransformationType.AGGREGATION,
            'join': TransformationType.JOIN_OPERATION,
            'merge': TransformationType.JOIN_OPERATION,
            'filter': TransformationType.FILTERING,
            'select': TransformationType.FILTERING,
            'sort': TransformationType.SORTING,
            'order': TransformationType.SORTING,
            'lookup': TransformationType.LOOKUP,
            'find': TransformationType.LOOKUP,
            'upper': TransformationType.STRING_MANIPULATION,
            'lower': TransformationType.STRING_MANIPULATION,
            'trim': TransformationType.STRING_MANIPULATION,
            'handle': TransformationType.ERROR_HANDLING,
            'catch': TransformationType.ERROR_HANDLING
        }
        
        return verb_map.get(verb, TransformationType.DATA_TRANSFORMATION)


class TransformationPlanner:
    """
    Planner that creates complete transformation plans from instructions
    """
    
    def __init__(self):
        self.parser = NLTransformationParser()
    
    def create_transformation_plan(self, instructions: List[str]) -> TransformationPlan:
        """
        Create a complete transformation plan from a list of instructions.
        
        Args:
            instructions: List of natural language transformation instructions
            
        Returns:
            TransformationPlan with all instructions and components
        """
        all_instructions = []
        source_entities = set()
        target_entities = set()
        required_components = set()
        
        # Parse each instruction
        for instruction_text in instructions:
            instructions = self.parser.parse_transformation(instruction_text)
            all_instructions.extend(instructions)
            
            # Collect entities
            for instruction in instructions:
                source_entities.update(instruction.source_columns)
                target_entities.update(instruction.target_columns)
                required_components.add(self._map_to_component_type(instruction.transformation_type))
        
        # Calculate plan metrics
        estimated_complexity = self._estimate_plan_complexity(all_instructions)
        estimated_hours = self._estimate_development_hours(all_instructions)
        confidence_score = self._calculate_plan_confidence(all_instructions)
        
        return TransformationPlan(
            instructions=all_instructions,
            source_entities=list(source_entities),
            target_entities=list(target_entities),
            required_components=list(required_components),
            estimated_complexity=estimated_complexity,
            estimated_development_hours=estimated_hours,
            confidence_score=confidence_score
        )
    
    def _map_to_component_type(self, transformation_type: TransformationType) -> str:
        """Map transformation type to SSIS component type"""
        mapping = {
            TransformationType.COLUMN_MAPPING: "Derived Column Transform",
            TransformationType.DATA_CLEANING: "Data Cleansing Transform",
            TransformationType.DATA_CONVERSION: "Data Conversion Transform",
            TransformationType.CALCULATION: "Derived Column Transform",
            TransformationType.AGGREGATION: "Aggregate Transform",
            TransformationType.JOIN_OPERATION: "Merge Join Transform",
            TransformationType.FILTERING: "Conditional Split Transform",
            TransformationType.SORTING: "Sort Transform",
            TransformationType.CONDITIONAL_LOGIC: "Conditional Split Transform",
            TransformationType.LOOKUP: "Lookup Transform",
            TransformationType.STRING_MANIPULATION: "Derived Column Transform",
            TransformationType.DATE_TIME_PROCESSING: "Derived Column Transform",
            TransformationType.ERROR_HANDLING: "Event Handler"
        }
        
        return mapping.get(transformation_type, "Custom Transform")
    
    def _estimate_plan_complexity(self, instructions: List[TransformationInstruction]) -> str:
        """Estimate overall plan complexity"""
        if not instructions:
            return "simple"
        
        # Count complexity levels
        simple_count = sum(1 for inst in instructions if inst.complexity == "simple")
        medium_count = sum(1 for inst in instructions if inst.complexity == "medium")
        complex_count = sum(1 for inst in instructions if inst.complexity == "complex")
        
        # Determine overall complexity
        if complex_count > 2 or (complex_count > 0 and len(instructions) > 5):
            return "complex"
        elif medium_count > 3 or (medium_count > 0 and len(instructions) > 7):
            return "medium"
        else:
            return "simple"
    
    def _estimate_development_hours(self, instructions: List[TransformationInstruction]) -> float:
        """Estimate development hours for the plan"""
        if not instructions:
            return 1.0  # Minimum hours
        
        # Hours per complexity level
        complexity_hours = {
            "simple": 1.0,
            "medium": 2.5,
            "complex": 5.0
        }
        
        # Calculate total hours
        total_hours = 0.0
        for instruction in instructions:
            total_hours += complexity_hours.get(instruction.complexity, 2.5)
        
        # Apply diminishing returns for multiple instructions
        if len(instructions) > 1:
            total_hours = total_hours * 0.8  # 20% reduction for batching
        
        return max(1.0, total_hours)  # Minimum 1 hour
    
    def _calculate_plan_confidence(self, instructions: List[TransformationInstruction]) -> float:
        """Calculate overall plan confidence"""
        if not instructions:
            return 0.0
        
        # Average of instruction confidences
        total_confidence = sum(inst.confidence for inst in instructions)
        avg_confidence = total_confidence / len(instructions)
        
        # Adjust for plan completeness
        completeness_factor = min(1.0, len(instructions) / 10)  # 10+ instructions = 100% completeness
        
        return (avg_confidence + completeness_factor) / 2


class NaturalLanguageTransformationSystem:
    """
    Main system for natural language transformation processing
    """
    
    def __init__(self):
        self.planner = TransformationPlanner()
    
    def process_transformation_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a natural language transformation request.
        
        Args:
            request: Dictionary with transformation request details
            
        Returns:
            Dictionary with structured transformation plan
        """
        # Extract request details
        instructions = request.get("instructions", [])
        if isinstance(instructions, str):
            # If single instruction provided as string, convert to list
            instructions = [instructions]
        
        source_system = request.get("source_system", "Unknown")
        target_system = request.get("target_system", "Unknown")
        
        # Create transformation plan
        plan = self.planner.create_transformation_plan(instructions)
        
        # Create response
        response = {
            "success": True,
            "plan": {
                "total_instructions": len(plan.instructions),
                "source_entities": plan.source_entities,
                "target_entities": plan.target_entities,
                "required_components": plan.required_components,
                "estimated_complexity": plan.estimated_complexity,
                "estimated_development_hours": plan.estimated_development_hours,
                "confidence_score": plan.confidence_score,
                "instructions": []
            },
            "source_system": source_system,
            "target_system": target_system
        }
        
        # Add instruction details
        for i, instruction in enumerate(plan.instructions):
            instruction_detail = {
                "index": i + 1,
                "type": instruction.transformation_type.value,
                "source_columns": instruction.source_columns,
                "target_columns": instruction.target_columns,
                "logic": instruction.transformation_logic,
                "complexity": instruction.complexity,
                "confidence": instruction.confidence,
                "parameters": instruction.parameters
            }
            response["plan"]["instructions"].append(instruction_detail)
        
        return response
    
    def suggest_transformation_improvements(self, instructions: List[str]) -> List[str]:
        """
        Suggest improvements to transformation instructions.
        
        Args:
            instructions: List of transformation instructions
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        for instruction in instructions:
            instruction_lower = instruction.lower()
            
            # Check for common issues
            if len(instruction.split()) < 3:
                suggestions.append(f"Instruction is very brief: '{instruction}'. Add more details for better results.")
            
            # Check if source/target are specified
            if "from" not in instruction_lower and "to" not in instruction_lower:
                suggestions.append(f"Specify source and target in instruction: '{instruction}' (e.g., 'map column1 to column2').")
            
            # Check for ambiguous terms
            ambiguous_terms = ["it", "them", "they", "these"]
            if any(term in instruction_lower.split() for term in ambiguous_terms):
                suggestions.append(f"Avoid ambiguous terms in: '{instruction}'. Use specific column/table names.")
        
        return suggestions
    
    def generate_transformation_examples(self) -> List[Dict[str, Any]]:
        """
        Generate examples of transformation instructions.
        
        Returns:
            List of example instructions with descriptions
        """
        examples = [
            {
                "instruction": "Map CustomerID to ClientID and FirstName to GivenName",
                "description": "Column mapping transformation",
                "type": "column_mapping",
                "complexity": "simple"
            },
            {
                "instruction": "Clean email addresses by removing leading/trailing spaces and converting to lowercase",
                "description": "Data cleaning transformation",
                "type": "data_cleaning",
                "complexity": "medium"
            },
            {
                "instruction": "Convert Price column from string to decimal with 2 decimal places",
                "description": "Data conversion transformation",
                "type": "data_conversion",
                "complexity": "medium"
            },
            {
                "instruction": "Calculate TotalAmount as Quantity * UnitPrice",
                "description": "Calculation transformation",
                "type": "calculation",
                "complexity": "simple"
            },
            {
                "instruction": "Aggregate sales data by summing Amount for each CustomerID",
                "description": "Aggregation transformation",
                "type": "aggregation",
                "complexity": "medium"
            },
            {
                "instruction": "Join Customer table with Order table on CustomerID",
                "description": "Join operation transformation",
                "type": "join_operation",
                "complexity": "complexity"
            },
            {
                "instruction": "Filter records where Status equals 'Active'",
                "description": "Filtering transformation",
                "type": "filtering",
                "complexity": "simple"
            },
            {
                "instruction": "Sort Customer records by LastName ascending",
                "description": "Sorting transformation",
                "type": "sorting",
                "complexity": "simple"
            },
            {
                "instruction": "If Age is null then set to 0, else keep current value",
                "description": "Conditional logic transformation",
                "type": "conditional_logic",
                "complexity": "medium"
            },
            {
                "instruction": "Lookup CountryName from Country table using CountryCode",
                "description": "Lookup transformation",
                "type": "lookup",
                "complexity": "medium"
            },
            {
                "instruction": "Convert FirstName to uppercase",
                "description": "String manipulation transformation",
                "type": "string_manipulation",
                "complexity": "simple"
            },
            {
                "instruction": "Extract year from BirthDate column",
                "description": "Date/time processing transformation",
                "type": "date_time_processing",
                "complexity": "simple"
            },
            {
                "instruction": "Handle errors by redirecting rows to error output",
                "description": "Error handling transformation",
                "type": "error_handling",
                "complexity": "medium"
            }
        ]
        
        return examples


# Example usage and testing
if __name__ == "__main__":
    print("Natural Language Transformation System")
    print("=" * 42)
    
    # Initialize the system
    transformation_system = NaturalLanguageTransformationSystem()
    
    # Test transformation requests
    test_requests = [
        {
            "instructions": [
                "Map CustomerID to ClientID and FirstName to GivenName",
                "Clean email addresses by removing leading/trailing spaces and converting to lowercase",
                "Convert Price column from string to decimal with 2 decimal places"
            ],
            "source_system": "CustomerDatabase",
            "target_system": "DataWarehouse"
        },
        {
            "instructions": [
                "Calculate TotalAmount as Quantity * UnitPrice",
                "Aggregate sales data by summing Amount for each CustomerID",
                "Join Customer table with Order table on CustomerID"
            ],
            "source_system": "SalesDatabase",
            "target_system": "AnalyticsDatabase"
        },
        {
            "instructions": [
                "Filter records where Status equals 'Active'",
                "Sort Customer records by LastName ascending",
                "If Age is null then set to 0, else keep current value"
            ],
            "source_system": "MasterData",
            "target_system": "ReportingSystem"
        },
        {
            "instructions": [
                "Lookup CountryName from Country table using CountryCode",
                "Convert FirstName to uppercase",
                "Extract year from BirthDate column",
                "Handle errors by redirecting rows to error output"
            ],
            "source_system": "SourceSystem",
            "target_system": "TargetSystem"
        }
    ]
    
    print("\nProcessing transformation requests:")
    print("-" * 35)
    
    for i, request in enumerate(test_requests, 1):
        print(f"\nRequest {i}:")
        print(f"  Source: {request['source_system']} -> Target: {request['target_system']}")
        print(f"  Instructions: {len(request['instructions'])}")
        for j, instruction in enumerate(request['instructions']):
            print(f"    {j+1}. {instruction}")
        
        # Process the request
        response = transformation_system.process_transformation_request(request)
        
        if response["success"]:
            plan = response["plan"]
            print(f"  Plan Details:")
            print(f"    Total Instructions: {plan['total_instructions']}")
            print(f"    Complexity: {plan['estimated_complexity']}")
            print(f"    Est. Hours: {plan['estimated_development_hours']:.1f}")
            print(f"    Confidence: {plan['confidence_score']:.2f}")
            print(f"    Components: {', '.join(plan['required_components'][:3])}...")
            
            # Show first few instructions
            print(f"    Instructions:")
            for instruction in plan["instructions"][:3]:
                print(f"      - {instruction['type']}: {instruction['logic'][:40]}...")
            
            # Show suggestions for this request
            suggestions = transformation_system.suggest_transformation_improvements(request['instructions'])
            if suggestions:
                print(f"    Suggestions: {len(suggestions)}")
                for suggestion in suggestions[:2]:
                    print(f"      - {suggestion}")
        else:
            print(f"  Failed to process request")
    
    print(f"\nExample transformation instructions:")
    examples = transformation_system.generate_transformation_examples()
    for i, example in enumerate(examples[:5], 1):  # Show first 5 examples
        print(f"  {i}. {example['instruction']}")
        print(f"     Type: {example['type']}")
        print(f"     Complexity: {example['complexity']}")
        print(f"     Description: {example['description']}")
        print("")
    
    print(f"Natural Language Transformation system successfully implemented!")
    print("Users can now describe complex data transformations in natural language.")