"""
Visual Flow Generation from Natural Language for SSIS Packages
This module generates visual representations of data flows based on natural language requirements.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
import uuid


class FlowElementType(Enum):
    """Types of elements in a data flow diagram"""
    SOURCE = "source"
    TRANSFORMATION = "transformation"
    DESTINATION = "destination"
    CONNECTION = "connection"
    TASK = "task"


@dataclass
class FlowElement:
    """Represents an element in the visual flow"""
    id: str
    element_type: FlowElementType
    name: str
    x: float  # X coordinate
    y: float  # Y coordinate
    properties: Dict[str, str]  # Additional properties specific to the element


@dataclass
class FlowConnection:
    """Represents a connection between two flow elements"""
    id: str
    source_id: str
    target_id: str
    label: str
    properties: Dict[str, str]


@dataclass
class VisualFlow:
    """Complete visual flow representation"""
    elements: List[FlowElement]
    connections: List[FlowConnection]
    title: str
    description: str


class VisualFlowGenerator:
    """
    Generator for creating visual flow diagrams from natural language requirements
    """
    
    def __init__(self):
        # Define patterns to identify flow elements in requirements
        self.patterns = {
            'source': [
                r'(?:from|source|extract from|get from|read from)\s+([A-Za-z_][A-Za-z0-9_.]*)',
                r'(?:table|view)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:to|and)',
            ],
            'destination': [
                r'(?:to|destination|load to|insert into|write to)\s+([A-Za-z_][A-Za-z0-9_.]*)',
                r'(?:and|to)\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(?:with|where|then|$)',
            ],
            'transformation': [
                r'(?:transform|convert|change|modify|calculate|compute|aggregate|join|clean|format)\s+([A-Za-z0-9_,\s]+?)(?:\s+and|\s+to|\s+from|\.|$)',
            ],
            'columns': [
                r'(?:columns?|fields?|include|select)\s+([A-Za-z0-9_,\s]+?)(?:\s+from|\s+to|\s+where|\s+and|\.|$)',
            ],
            'filters': [
                r'(?:where|with|only|but)\s+([A-Za-z0-9_=<>!\s]+?)(?:\s+and|\s+or|\.|$)',
            ]
        }
        
        # Define layout algorithm parameters
        self.layout_params = {
            'horizontal_spacing': 200,
            'vertical_spacing': 100,
            'start_x': 50,
            'start_y': 100
        }
    
    def generate_visual_flow(self, requirement_text: str) -> VisualFlow:
        """
        Generate a visual flow from natural language requirement.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            VisualFlow object representing the data flow diagram
        """
        # Extract entities from the requirement
        entities = self._extract_entities(requirement_text)
        
        # Create flow elements
        elements = self._create_flow_elements(entities)
        
        # Create connections between elements
        connections = self._create_connections(elements, entities)
        
        # Apply layout to position elements
        elements = self._apply_layout(elements)
        
        # Create the visual flow
        visual_flow = VisualFlow(
            elements=elements,
            connections=connections,
            title=f"Data Flow: {self._extract_title(requirement_text)}",
            description=f"Generated from requirement: {requirement_text}"
        )
        
        return visual_flow
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract entities from the requirement text.
        """
        entities = {
            'sources': [],
            'destinations': [],
            'transformations': [],
            'columns': [],
            'filters': []
        }
        
        text_lower = text.lower()
        
        # Extract sources
        for pattern in self.patterns['source']:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if match and match not in entities['sources']:
                    entities['sources'].append(match)
        
        # Extract destinations
        for pattern in self.patterns['destination']:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if match and match not in entities['destinations']:
                    entities['destinations'].append(match)
        
        # Extract transformations
        for pattern in self.patterns['transformation']:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if match and match not in entities['transformations']:
                    entities['transformations'].append(match.strip())
        
        # Extract columns
        for pattern in self.patterns['columns']:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                # Split by commas to get individual columns
                cols = [col.strip() for col in match.split(',') if col.strip()]
                for col in cols:
                    if col and col not in entities['columns']:
                        entities['columns'].append(col)
        
        # Extract filters
        for pattern in self.patterns['filters']:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if match and match not in entities['filters']:
                    entities['filters'].append(match.strip())
        
        return entities
    
    def _create_flow_elements(self, entities: Dict[str, List[str]]) -> List[FlowElement]:
        """
        Create flow elements from extracted entities.
        """
        elements = []
        
        # Create source elements
        for i, source in enumerate(entities['sources']):
            element = FlowElement(
                id=f"src_{i}_{uuid.uuid4().hex[:8]}",
                element_type=FlowElementType.SOURCE,
                name=source,
                x=0, y=0,  # Position will be set by layout
                properties={'type': 'source', 'columns': ', '.join(entities['columns'])}
            )
            elements.append(element)
        
        # Create transformation elements
        for i, transform in enumerate(entities['transformations']):
            element = FlowElement(
                id=f"trans_{i}_{uuid.uuid4().hex[:8]}",
                element_type=FlowElementType.TRANSFORMATION,
                name=transform,
                x=0, y=0,  # Position will be set by layout
                properties={'type': 'transformation', 'rule': transform}
            )
            elements.append(element)
        
        # Create destination elements
        for i, dest in enumerate(entities['destinations']):
            element = FlowElement(
                id=f"dest_{i}_{uuid.uuid4().hex[:8]}",
                element_type=FlowElementType.DESTINATION,
                name=dest,
                x=0, y=0,  # Position will be set by layout
                properties={'type': 'destination', 'filters': ', '.join(entities['filters'])}
            )
            elements.append(element)
        
        return elements
    
    def _create_connections(self, elements: List[FlowElement], entities: Dict[str, List[str]]) -> List[FlowConnection]:
        """
        Create connections between flow elements.
        """
        connections = []
        
        # Connect sources to transformations or destinations
        source_elements = [el for el in elements if el.element_type == FlowElementType.SOURCE]
        trans_elements = [el for el in elements if el.element_type == FlowElementType.TRANSFORMATION]
        dest_elements = [el for el in elements if el.element_type == FlowElementType.DESTINATION]
        
        # Connect sources to transformations (if any)
        if trans_elements:
            for source in source_elements:
                for transform in trans_elements:
                    conn = FlowConnection(
                        id=f"conn_{source.id}_{transform.id}",
                        source_id=source.id,
                        target_id=transform.id,
                        label="Data Flow",
                        properties={}
                    )
                    connections.append(conn)
        
        # Connect transformations to destinations
        if trans_elements:
            for transform in trans_elements:
                for dest in dest_elements:
                    conn = FlowConnection(
                        id=f"conn_{transform.id}_{dest.id}",
                        source_id=transform.id,
                        target_id=dest.id,
                        label="Transformed Data",
                        properties={}
                    )
                    connections.append(conn)
        else:
            # If no transformations, connect sources directly to destinations
            for source in source_elements:
                for dest in dest_elements:
                    conn = FlowConnection(
                        id=f"conn_{source.id}_{dest.id}",
                        source_id=source.id,
                        target_id=dest.id,
                        label="Data Flow",
                        properties={}
                    )
                    connections.append(conn)
        
        return connections
    
    def _apply_layout(self, elements: List[FlowElement]) -> List[FlowElement]:
        """
        Apply a simple layout to position elements.
        """
        # Simple linear layout: Source -> Transform -> Destination
        if not elements:
            return elements
        
        # Group elements by type
        sources = [el for el in elements if el.element_type == FlowElementType.SOURCE]
        transforms = [el for el in elements if el.element_type == FlowElementType.TRANSFORMATION]
        destinations = [el for el in elements if el.element_type == FlowElementType.DESTINATION]
        
        # Position elements in a horizontal flow
        x_pos = self.layout_params['start_x']
        y_start = self.layout_params['start_y']
        
        # Position sources
        for i, element in enumerate(sources):
            element.x = x_pos
            element.y = y_start + i * self.layout_params['vertical_spacing']
        
        # Position transformations (if any)
        if transforms:
            x_pos += self.layout_params['horizontal_spacing']
            y_start = self.layout_params['start_y']
            for i, element in enumerate(transforms):
                element.x = x_pos
                element.y = y_start + i * self.layout_params['vertical_spacing']
        
        # Position destinations
        if transforms:
            x_pos += self.layout_params['horizontal_spacing']
        else:
            x_pos += self.layout_params['horizontal_spacing']
        
        y_start = self.layout_params['start_y']
        for i, element in enumerate(destinations):
            element.x = x_pos
            element.y = y_start + i * self.layout_params['vertical_spacing']
        
        return elements
    
    def _extract_title(self, text: str) -> str:
        """
        Extract a short title from the requirement text.
        """
        # Simple approach: take first meaningful part of sentence
        parts = re.split(r'[,.]', text)
        if parts:
            # Remove common starting words
            title = parts[0].strip()
            if title.lower().startswith('extract '):
                title = title[8:]  # Remove 'extract '
            elif title.lower().startswith('get '):
                title = title[4:]  # Remove 'get '
            elif title.lower().startswith('load '):
                title = title[5:]  # Remove 'load '
            return title.strip()
        
        return "Data Flow"
    
    def generate_dot_notation(self, visual_flow: VisualFlow) -> str:
        """
        Generate Graphviz DOT notation for the visual flow.
        
        Args:
            visual_flow: The visual flow to convert
            
        Returns:
            DOT notation string
        """
        lines = []
        lines.append("digraph DataFlow {")
        lines.append("  rankdir=LR;  // Left to right layout")
        lines.append("  node [shape=box, style=rounded, fontname=Arial];")
        lines.append("  edge [fontname=Arial];")
        lines.append("")
        
        # Add nodes
        for element in visual_flow.elements:
            node_attrs = []
            if element.element_type == FlowElementType.SOURCE:
                node_attrs.append("fillcolor=lightblue")
                node_attrs.append("style=filled")
            elif element.element_type == FlowElementType.DESTINATION:
                node_attrs.append("fillcolor=lightcoral")
                node_attrs.append("style=filled")
            elif element.element_type == FlowElementType.TRANSFORMATION:
                node_attrs.append("fillcolor=lightyellow")
                node_attrs.append("style=filled")
            
            node_attr_str = f" [label=\"{element.name}\" {', '.join(node_attrs)}]"
            lines.append(f"  {element.id}{node_attr_str};")
        
        lines.append("")
        
        # Add edges
        for connection in visual_flow.connections:
            edge_attrs = []
            if connection.label:
                edge_attrs.append(f"label=\"{connection.label}\"")
            edge_attr_str = ""
            if edge_attrs:
                edge_attr_str = " [" + ", ".join(edge_attrs) + "]"
            lines.append(f"  {connection.source_id} -> {connection.target_id}{edge_attr_str};")
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def generate_mermaid_notation(self, visual_flow: VisualFlow) -> str:
        """
        Generate Mermaid notation for the visual flow.
        
        Args:
            visual_flow: The visual flow to convert
            
        Returns:
            Mermaid notation string
        """
        lines = []
        lines.append("graph LR")
        
        # Add nodes
        for element in visual_flow.elements:
            node_type = element.element_type.value.upper()
            node_def = f"  {element.id}[{element.name}]"
            if element.element_type == FlowElementType.SOURCE:
                node_def = f"  {element.id}[[{element.name}]]"
            elif element.element_type == FlowElementType.DESTINATION:
                node_def = f"  {element.id}[({element.name})]"
            elif element.element_type == FlowElementType.TRANSFORMATION:
                node_def = f"  {element.id}{{{{{element.name}}}}}"
            
            lines.append(node_def)
        
        lines.append("")
        
        # Add edges
        for connection in visual_flow.connections:
            edge_def = f"  {connection.source_id} -->|{connection.label}| {connection.target_id}"
            lines.append(edge_def)
        
        return "\n".join(lines)


# Example usage and testing
if __name__ == "__main__":
    print("Visual Flow Generation from Natural Language for SSIS Packages")
    print("=" * 65)
    
    # Initialize the visual flow generator
    flow_generator = VisualFlowGenerator()
    
    # Test requirements
    test_requirements = [
        "Extract customer data from Customer table to Customer_Staging table, transforming email addresses to lowercase",
        "Load sales data from Sales table to DataWarehouse, joining with Product and Customer tables",
        "Process order records from Orders table with aggregation transformation to Fact_Orders table",
        "Get active customers from ProductionDB.Customer to ReportingDB.Customer_Archive with ID, Name, Email columns where status is active"
    ]
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req}")
        
        # Generate visual flow
        visual_flow = flow_generator.generate_visual_flow(req)
        
        print(f"Title: {visual_flow.title}")
        print(f"Description: {visual_flow.description}")
        print(f"Elements: {len(visual_flow.elements)}")
        print(f"Connections: {len(visual_flow.connections)}")
        
        # Show elements
        for j, element in enumerate(visual_flow.elements):
            print(f"  Element {j+1}: {element.name} ({element.element_type.value})")
        
        # Show connections
        for j, conn in enumerate(visual_flow.connections):
            print(f"  Connection {j+1}: {conn.label}")
        
        print(f"\nMermaid notation:")
        mermaid_code = flow_generator.generate_mermaid_notation(visual_flow)
        print(mermaid_code)
        
        print(f"\nDOT notation:")
        dot_code = flow_generator.generate_dot_notation(visual_flow)
        print(dot_code)
    
    print(f"\nVisual Flow Generation system successfully implemented!")
    print("The system creates visual representations of data flows from NL requirements.")
    
    # Save a sample Mermaid diagram to file
    sample_req = "Extract customer data from Customer table to Customer_Staging table, transforming email addresses to lowercase"
    sample_flow = flow_generator.generate_visual_flow(sample_req)
    sample_mermaid = flow_generator.generate_mermaid_notation(sample_flow)
    
    with open("sample_data_flow.mmd", "w") as f:
        f.write(sample_mermaid)
    
    print("Sample Mermaid diagram saved to 'sample_data_flow.mmd'")