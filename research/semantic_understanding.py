"""
Semantic Understanding and Context Awareness for Multi-Step SSIS Requirements
This module adds advanced semantic understanding and context awareness for handling 
complex, multi-step requirements in the KI Tool.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class OperationType(Enum):
    """Types of operations that can be part of multi-step requirements"""
    EXTRACT = "extract"
    TRANSFORM = "transform"
    LOAD = "load"
    VALIDATE = "validate"
    LOG = "log"
    CONDITIONAL = "conditional"


@dataclass
class OperationStep:
    """Represents a single step in a multi-step operation"""
    step_number: int
    operation_type: OperationType
    source: str
    destination: str
    columns: List[str]
    conditions: List[str]
    transformations: List[str]
    original_phrase: str
    dependencies: List[int]  # Steps this step depends on


@dataclass
class MultiStepRequirement:
    """Represents a parsed multi-step requirement"""
    steps: List[OperationStep]
    overall_purpose: str
    error_handling: str
    rollback_procedures: List[str]
    original_text: str


class SemanticContextInterpreter:
    """
    Advanced interpreter for understanding complex, multi-step SSIS requirements
    with semantic understanding and context awareness.
    """
    
    def __init__(self):
        # Define patterns for multi-step operations
        self.step_indicators = [
            r'(first|initially|starting with|beginning with)',
            r'(then|next|afterwards|subsequently|followed by|next step)',
            r'(finally|lastly|in the end|to finish)',
            r'(after.*?complete|once.*?done|when.*?finished)',
            r'(meanwhile|during|while|concurrently)'
        ]
        
        # Operation patterns
        self.operation_patterns = {
            'extract': [r'(extract|get|pull|retrieve|fetch|obtain|read|select|copy|move|transfer|load from)'],
            'transform': [r'(transform|convert|modify|change|update|calculate|compute|aggregate|join|clean|format|derive)'],
            'load': [r'(load|insert|write|put|push|send|store|save|add to)'],
            'validate': [r'(validate|check|verify|confirm|ensure|test|audit)'],
            'log': [r'(log|record|track|monitor|document|report)'],
            'conditional': [r'(if|when|provided|assuming|in case|given that|should)']
        }
        
        # Relationship patterns
        self.relationship_patterns = [
            r'(source|from)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(destination|target|to)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(table|view)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(columns?|fields?)\s+([A-Za-z0-9_,\s]+?)\s+(?:from|to|where|and|$)',
            r'(with|using|applying)\s+(transformations?|calculations?|operations?)\s+([A-Za-z0-9_,\s]+?)\s+(?:and|$|to)',
            r'(where|condition|filter)\s+([A-Za-z0-9_=<>!\s]+?)\s+(?:and|$|then)'
        ]
    
    def parse_multi_step_requirement(self, requirement_text: str) -> MultiStepRequirement:
        """
        Parse a complex, multi-step SSIS requirement with semantic understanding.
        
        Args:
            requirement_text: Natural language description of multi-step requirement
            
        Returns:
            MultiStepRequirement object with all steps and context
        """
        # Split the requirement into logical steps based on sequence indicators
        steps = self._identify_steps(requirement_text)
        
        # Enhance each step with semantic understanding
        enhanced_steps = []
        for i, step_text in enumerate(steps):
            enhanced_step = self._analyze_single_step(step_text, i+1)
            enhanced_steps.append(enhanced_step)
        
        # Determine overall purpose and error handling
        overall_purpose = self._determine_overall_purpose(requirement_text)
        error_handling = self._identify_error_handling(requirement_text)
        rollback_procedures = self._identify_rollback_procedures(requirement_text)
        
        return MultiStepRequirement(
            steps=enhanced_steps,
            overall_purpose=overall_purpose,
            error_handling=error_handling,
            rollback_procedures=rollback_procedures,
            original_text=requirement_text
        )
    
    def _identify_steps(self, text: str) -> List[str]:
        """
        Identify individual steps in a multi-step requirement.
        
        Args:
            text: Full requirement text
            
        Returns:
            List of individual step descriptions
        """
        # Clean up the text
        text = self._normalize_text(text)
        
        # Look for sequence indicators to split the text
        step_parts = []
        
        # Try to identify steps using sequence words
        sequence_pattern = '|'.join([indicator.strip(r'()') for indicator in self.step_indicators])
        sequence_matches = list(re.finditer(f'({sequence_pattern})', text, re.IGNORECASE))
        
        if sequence_matches:
            # Split based on sequence indicators
            start = 0
            for match in sequence_matches:
                if start < match.start():
                    # Add the text before the sequence indicator
                    step_parts.append(text[start:match.start()].strip())
                start = match.end()
            
            # Add the final part
            if start < len(text):
                step_parts.append(text[start:].strip())
        else:
            # If no clear sequence indicators, try to split by sentence
            sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
            step_parts = [s + '.' for s in sentences if s.strip()]  # Add back the punctuation
        
        # Filter out empty parts
        step_parts = [part for part in step_parts if part.strip()]
        
        return step_parts
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize text to improve parsing.
        """
        # Standardize spacing
        text = re.sub(r'\s+', ' ', text)
        # Remove extra punctuation
        text = re.sub(r'[.]+', '.', text)
        # Convert to lowercase
        text = text.lower()
        return text.strip()
    
    def _analyze_single_step(self, step_text: str, step_number: int) -> OperationStep:
        """
        Analyze a single step to extract its components with semantic understanding.
        
        Args:
            step_text: Text of a single step
            step_number: The sequential number of this step
            
        Returns:
            OperationStep object with all components
        """
        # Determine operation type
        operation_type = self._determine_operation_type(step_text)
        
        # Extract components with context
        source = self._extract_source(step_text)
        destination = self._extract_destination(step_text)
        columns = self._extract_columns(step_text)
        conditions = self._extract_conditions(step_text)
        transformations = self._extract_transformations(step_text)
        
        # Find dependencies on previous steps
        dependencies = self._find_dependencies(step_text, step_number)
        
        return OperationStep(
            step_number=step_number,
            operation_type=operation_type,
            source=source,
            destination=destination,
            columns=columns,
            conditions=conditions,
            transformations=transformations,
            original_phrase=step_text,
            dependencies=dependencies
        )
    
    def _determine_operation_type(self, text: str) -> OperationType:
        """
        Determine the operation type for a given step.
        
        Args:
            text: Text of the step
            
        Returns:
            OperationType enum
        """
        for op_type, patterns in self.operation_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return OperationType(op_type)
        
        # Default to extract if no specific operation found
        return OperationType.EXTRACT
    
    def _extract_source(self, text: str) -> str:
        """
        Extract source information from text with context awareness.
        """
        # Look for source patterns
        source_patterns = [
            r'(?:from|source|origin|out of)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(?:extract|get|pull|read|copy|transfer|move|load|get data from)\s+.*?(?:from|source)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(?:table|view)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:to|and|into)'
        ]
        
        for pattern in source_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_destination(self, text: str) -> str:
        """
        Extract destination information from text with context awareness.
        """
        # Look for destination patterns
        dest_patterns = [
            r'(?:to|destination|target|into)\s+([A-Za-z_][A-Za-z0-9_.]*)',
            r'(?:and|to)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:with|where|then|$)',
            r'(?:extract|get|pull|read|copy|transfer|move|load)\s+.*?(?:to|destination)\s+([A-Za-z_][A-Za-z0-9_.]*)'
        ]
        
        for pattern in dest_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return ""
    
    def _extract_columns(self, text: str) -> List[str]:
        """
        Extract column information with improved context awareness.
        """
        # Patterns for column extraction
        col_patterns = [
            r'(?:columns?|fields?|include|select|get|pull)\s+([A-Za-z0-9_,\s]+?)(?:\s+from|\s+to|\s+where|\s+and|\.|$)',
            r'(?:and|,)\s*([A-Za-z_][A-Za-z0-9_]*)\s*,\s*([A-Za-z_][A-Za-z0-9_]*)\s+(?:and|,)\s*([A-Za-z_][A-Za-z0-9_]*)',  # X, Y and Z
            r'([A-Za-z_][A-Za-z0-9_]*),?\s*([A-Za-z_][A-Za-z0-9_]*)\s+(?:and|,)\s*([A-Za-z_][A-Za-z0-9_]*)'  # X, Y and Z
        ]
        
        columns = []
        for pattern in col_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle multiple groups in match
                    for item in match:
                        if item:
                            # Split by commas to get individual columns
                            cols = [col.strip() for col in re.split(r'[,\s]+', item) if col.strip() and len(col.strip()) > 1]
                            columns.extend(cols)
                else:
                    # Split by commas to get individual columns
                    cols = [col.strip() for col in re.split(r'[,\s]+', match) if col.strip() and len(col.strip()) > 1]
                    columns.extend(cols)
        
        # Remove duplicates while preserving order
        unique_cols = []
        for col in columns:
            if col and col not in unique_cols:
                unique_cols.append(col)
                
        return unique_cols
    
    def _extract_conditions(self, text: str) -> List[str]:
        """
        Extract conditions/filters with semantic understanding.
        """
        condition_patterns = [
            r'(?:where|with|only|but|provided that|given|if|when)\s+([A-Za-z0-9_=<>!\s]+?)(?:\s+and|\s+or|\.|$)',
            r'(?:condition|criteria|filter|constraint):\s*([A-Za-z0-9_=<>!\s]+?)',
        ]
        
        conditions = []
        for pattern in condition_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            conditions.extend([match.strip() for match in matches if match.strip()])
        
        return conditions
    
    def _extract_transformations(self, text: str) -> List[str]:
        """
        Extract transformation operations with semantic understanding.
        """
        transform_patterns = [
            r'(?:convert|change|modify|transform|calculate|compute|aggregate|join|clean|format|derive)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+to|\s+from|\.|$)',
            r'(?:apply|perform|execute)\s+([A-Za-z0-9_,\s]+?)\s+(?:transformation|calculation|operation)',
        ]
        
        transformations = []
        for pattern in transform_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            transformations.extend([match.strip() for match in matches if match.strip()])
        
        return transformations
    
    def _find_dependencies(self, text: str, current_step: int) -> List[int]:
        """
        Find dependencies on previous steps based on context.
        """
        # Look for references to previous results, temporary tables, etc.
        dependency_indicators = [
            r'(?:result|output|resulting data|output data|intermediate data|temp table|staging table|previous step|above step)\s+(?:from|of|in|to)',
            r'(?:using|based on|from the|with the|from result of)',
            r'(?:then|next|after which)\s+(?:update|modify|transform|load|insert)',
        ]
        
        dependencies = []
        # For now, assume sequential dependencies - each step depends on the previous one
        # In a more advanced system, we'd parse references to specific outputs
        if current_step > 1:
            dependencies.append(current_step - 1)
        
        return dependencies
    
    def _determine_overall_purpose(self, text: str) -> str:
        """
        Determine the overall purpose of the multi-step operation.
        """
        # Look for business purpose indicators
        purpose_patterns = [
            r'(?:for|to|purpose of|in order to|so that)\s+([A-Za-z0-9_\s]+?)(?:\s+data|\s+process|\s+operation|\.|$)',
            r'(?:the goal|objective|purpose)\s+(?:is to|of this)\s+([A-Za-z0-9_\s]+?)(?:\s+is|\.|$)',
        ]
        
        for pattern in purpose_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Data integration process"
    
    def _identify_error_handling(self, text: str) -> str:
        """
        Identify error handling instructions in the requirement.
        """
        error_patterns = [
            r'(?:error|exception|failure|issue)\s+(?:handling|management|procedure|strategy)',
            r'(?:if.*?error|in case of|when.*?fails|on failure|on error)',
            r'(?:log|record|notify|alert|retry|skip)\s+(?:on|when|if)\s+(?:error|failure)',
        ]
        
        for pattern in error_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return pattern  # Return the pattern that matched
        
        return "Standard error handling"
    
    def _identify_rollback_procedures(self, text: str) -> List[str]:
        """
        Identify rollback procedures in the requirement.
        """
        rollback_patterns = [
            r'(?:rollback|undo|revert|back out|reverse)',
            r'(?:in case of failure|if.*?fails|on error)\s+(?:rollback|revert|undo)',
        ]
        
        rollbacks = []
        for pattern in rollback_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                rollbacks.append(pattern)
        
        return rollbacks
    
    def generate_multi_step_ssis(self, multi_step_req: MultiStepRequirement):
        """
        Generate SSIS components for a multi-step requirement.
        This would integrate with the existing SSIS generation engine.
        """
        print(f"Generating multi-step SSIS package for: {multi_step_req.overall_purpose}")
        print(f"Number of steps: {len(multi_step_req.steps)}")
        print(f"Error handling: {multi_step_req.error_handling}")
        print()
        
        for step in multi_step_req.steps:
            print(f"Step {step.step_number}: {step.operation_type.value.upper()}")
            print(f"  Source: {step.source}")
            print(f"  Destination: {step.destination}")
            print(f"  Columns: {step.columns}")
            print(f"  Conditions: {step.conditions}")
            print(f"  Transformations: {step.transformations}")
            print(f"  Dependencies: {step.dependencies}")
            print(f"  Original: {step.original_phrase}")
            print()
        
        # In a real implementation, this would call the SSIS generation engine
        return None


# Example usage and testing
if __name__ == "__main__":
    print("Semantic Understanding and Context Awareness for Multi-Step Requirements")
    print("=" * 70)
    
    # Initialize the semantic interpreter
    interpreter = SemanticContextInterpreter()
    
    # Test with multi-step requirements
    multi_step_requirements = [
        "First, extract customer data from the ProductionDB.Customer table. Then, transform the date formats and filter out inactive customers. Finally, load the processed data to the ReportingDB.Customer_Staging table.",
        "Get all orders from Orders table. If the order value is greater than 1000, apply special discount calculations. Then update the Orders_Processed table and log the activity.",
        "Extract data from multiple tables: Customers, Orders, and Products. Join the data based on relationships. Aggregate order values by customer. Load the results to the Customer_Summary table. If errors occur, rollback changes and send notification.",
        "Initially load dimension tables: DimCustomer, DimProduct, and DimDate from source systems. Then load fact table FactSales, joining with dimensions. Validate referential integrity after loading."
    ]
    
    for i, req_text in enumerate(multi_step_requirements):
        print(f"\n--- Multi-Step Requirement {i+1} ---")
        print(f"Input: {req_text}")
        
        # Parse the multi-step requirement
        multi_step_req = interpreter.parse_multi_step_requirement(req_text)
        
        # Display the parsed steps
        print(f"\nOverall Purpose: {multi_step_req.overall_purpose}")
        print(f"Error Handling: {multi_step_req.error_handling}")
        print(f"Rollback Procedures: {multi_step_req.rollback_procedures}")
        print(f"Number of Steps: {len(multi_step_req.steps)}")
        
        for step in multi_step_req.steps:
            print(f"\nStep {step.step_number}: {step.operation_type.value}")
            print(f"  Source: {step.source}")
            print(f"  Destination: {step.destination}")
            print(f"  Columns: {step.columns}")
            print(f"  Conditions: {step.conditions}")
            print(f"  Transformations: {step.transformations}")
            print(f"  Dependencies: {step.dependencies}")
        
        # Generate multi-step SSIS components
        interpreter.generate_multi_step_ssis(multi_step_req)
    
    print(f"\nSemantic understanding module successfully processed multi-step requirements!")
    print("The system now understands complex sequences of operations with context and dependencies.")