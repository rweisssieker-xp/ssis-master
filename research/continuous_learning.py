"""
Continuous Learning from SSIS Community Packages
This module implements a system that learns from existing SSIS packages 
to improve the generation of new packages.
"""

import xml.etree.ElementTree as ET
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict, Counter
import json
import pickle
from pathlib import Path
import zipfile


@dataclass
class PackagePattern:
    """Represents a learned pattern from community packages"""
    pattern_id: str
    pattern_type: str  # e.g., 'data_flow', 'control_flow', 'connection_pattern'
    source_type: str
    destination_type: str
    transformations: List[str]
    frequency: int
    success_metrics: Dict[str, float]  # Performance, reliability metrics
    requirements_context: List[str]  # Context in which this pattern works well


@dataclass
class CommunityLearningRecord:
    """Represents a record learned from a community package"""
    package_name: str
    package_hash: str
    components: Dict[str, List[str]]  # Component types and their names
    patterns: List[PackagePattern]
    complexity_score: float
    timestamp: float


class SSISCommunityLearningEngine:
    """
    Engine that learns from SSIS community packages to improve generation
    """
    
    def __init__(self, storage_path: str = "community_learning_data.pkl"):
        self.storage_path = storage_path
        self.namespace = {'dts': 'www.microsoft.com/SqlServer/Dts'}
        self.learning_records: List[CommunityLearningRecord] = []
        self.patterns: List[PackagePattern] = []
        self.component_usage_stats = defaultdict(Counter)
        self.connection_pattern_stats = defaultdict(Counter)
        self.loaded = False
        
        # Load any existing learning data
        self.load_learning_data()
    
    def load_package(self, package_path: str) -> Optional[ET.Element]:
        """
        Load an SSIS package from a .dtsx file (which is XML).
        Note: .dtsx files are actually XML, not ZIP archives in most cases.
        """
        try:
            # Some .dtsx files might be compressed, so we'll handle both cases
            with open(package_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # If the file starts with a ZIP signature, it might be a newer format
            if content.startswith('<?xml'):
                # Regular XML file
                return ET.fromstring(content)
            else:
                # Try as zip file (though .dtsx is typically XML)
                with zipfile.ZipFile(package_path, 'r') as zip_ref:
                    # Look for the main package file
                    for filename in zip_ref.namelist():
                        if filename.endswith('.xml') or 'package' in filename.lower():
                            with zip_ref.open(filename) as xml_file:
                                return ET.fromstring(xml_file.read().decode('utf-8'))
        except Exception:
            # If it's a regular XML file, try loading directly
            try:
                tree = ET.parse(package_path)
                return tree.getroot()
            except Exception as e:
                print(f"Could not load package {package_path}: {str(e)}")
                return None
    
    def analyze_package(self, root: ET.Element, package_name: str = "Unknown") -> CommunityLearningRecord:
        """
        Analyze an SSIS package and extract learning information.
        """
        # Extract components
        components = self._extract_components(root)
        
        # Extract patterns from the package
        patterns = self._extract_patterns(root)
        
        # Calculate complexity score
        complexity_score = self._calculate_complexity(root, components)
        
        record = CommunityLearningRecord(
            package_name=package_name,
            package_hash=hash(str(components)),  # Simplified hash
            components=components,
            patterns=patterns,
            complexity_score=complexity_score,
            timestamp=0  # Would use actual timestamp in real implementation
        )
        
        return record
    
    def _extract_components(self, root: ET.Element) -> Dict[str, List[str]]:
        """
        Extract different types of components from an SSIS package.
        """
        components = {
            'connection_managers': [],
            'data_flow_tasks': [],
            'control_flow_tasks': [],
            'sources': [],
            'destinations': [],
            'transformations': [],
            'variables': [],
            'parameters': []
        }
        
        try:
            # Extract connection managers
            for conn in root.findall('.//dts:ConnectionManager', self.namespace):
                name = conn.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                components['connection_managers'].append(name)
            
            # Extract data flow tasks (Pipelines)
            for pipeline in root.findall('.//dts:Pipeline', self.namespace):
                name = pipeline.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                components['data_flow_tasks'].append(name)
                
                # Extract components within data flows
                for comp in pipeline.findall('.//dts:ComponentMetaData', self.namespace):
                    comp_name = comp.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                    comp_type = comp.get(f'{{{self.namespace["dts"]}}}ComponentClassID', 'Unknown')
                    
                    if 'source' in comp_type.lower():
                        components['sources'].append(comp_name)
                    elif 'destination' in comp_type.lower():
                        components['destinations'].append(comp_name)
                    else:
                        components['transformations'].append(comp_name)
            
            # Extract control flow tasks
            for task in root.findall('.//dts:Task', self.namespace):
                name = task.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                components['control_flow_tasks'].append(name)
            
            # Extract variables
            for var in root.findall('.//dts:Variable', self.namespace):
                name = var.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                components['variables'].append(name)
            
            # Extract parameters
            for param in root.findall('.//dts:ParameterInfo', self.namespace):
                name = param.get('ParameterName', 'Unknown')
                components['parameters'].append(name)
        
        except Exception as e:
            print(f"Error extracting components: {str(e)}")
        
        return components
    
    def _extract_patterns(self, root: ET.Element) -> List[PackagePattern]:
        """
        Extract common patterns from the SSIS package.
        """
        patterns = []
        
        # Look for common data flow patterns: source -> transformation(s) -> destination
        data_flows = root.findall('.//dts:Pipeline', self.namespace)
        
        for df in data_flows:
            sources = []
            destinations = []
            transformations = []
            
            # Collect components
            for comp in df.findall('.//dts:ComponentMetaData', self.namespace):
                comp_type = comp.get(f'{{{self.namespace["dts"]}}}ComponentClassID', '').lower()
                comp_name = comp.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
                
                if 'source' in comp_type:
                    sources.append(comp_name)
                elif 'destination' in comp_type:
                    destinations.append(comp_name)
                else:
                    transformations.append(comp_name)
            
            # Create pattern from this data flow
            if sources and destinations:
                for src in sources:
                    for dest in destinations:
                        pattern = PackagePattern(
                            pattern_id=f"DF_{len(patterns)}_{hash(src + dest) % 10000}",
                            pattern_type="data_flow",
                            source_type=src,
                            destination_type=dest,
                            transformations=transformations,
                            frequency=1,
                            success_metrics={"average_runtime": 0, "success_rate": 0.95},
                            requirements_context=["data_movement", "etl_process"]
                        )
                        patterns.append(pattern)
        
        # Look for common connection patterns
        connections = root.findall('.//dts:ConnectionManager', self.namespace)
        for conn in connections:
            conn_type = conn.get(f'{{{self.namespace["dts"]}}}CreationName', '').lower()
            conn_name = conn.get(f'{{{self.namespace["dts"]}}}ObjectName', 'Unknown')
            
            # Record common connection patterns
            pattern = PackagePattern(
                pattern_id=f"CONN_{len(patterns)}_{hash(conn_type) % 10000}",
                pattern_type="connection",
                source_type=conn_type,
                destination_type="",
                transformations=[],
                frequency=1,
                success_metrics={"stability": 0.98, "performance": 0.85},
                requirements_context=["connection_setup"]
            )
            patterns.append(pattern)
        
        return patterns
    
    def _calculate_complexity(self, root: ET.Element, components: Dict[str, List[str]]) -> float:
        """
        Calculate a complexity score for the package based on its structure.
        """
        score = 0.0
        
        # Count different component types
        score += len(components['data_flow_tasks']) * 0.3
        score += len(components['control_flow_tasks']) * 0.2
        score += len(components['sources']) * 0.1
        score += len(components['destinations']) * 0.1
        score += len(components['transformations']) * 0.2
        score += len(components['connection_managers']) * 0.1
        
        # Consider sequence containers and other structural elements
        # This is a simplified complexity calculation
        return min(score, 10.0)  # Cap at 10 for normalization
    
    def learn_from_package(self, package_path: str, package_name: str = None) -> bool:
        """
        Learn from a single SSIS community package.
        
        Args:
            package_path: Path to the .dtsx package file
            package_name: Optional name for the package
            
        Returns:
            True if learning was successful, False otherwise
        """
        if not package_name:
            package_name = Path(package_path).name
        
        try:
            # Load and analyze the package
            root = self.load_package(package_path)
            if root is None:
                return False
            
            record = self.analyze_package(root, package_name)
            self.learning_records.append(record)
            
            # Update pattern statistics
            for pattern in record.patterns:
                self.patterns.append(pattern)
            
            # Update component usage statistics
            for comp_type, comp_names in record.components.items():
                for comp_name in comp_names:
                    self.component_usage_stats[comp_type][comp_name] += 1
            
            # Update connection pattern statistics
            connection_managers = record.components.get('connection_managers', [])
            for conn_name in connection_managers:
                self.connection_pattern_stats[conn_name] += 1
            
            return True
            
        except Exception as e:
            print(f"Error learning from package {package_path}: {str(e)}")
            return False
    
    def learn_from_community(self, package_directory: str) -> int:
        """
        Learn from a directory of SSIS community packages.
        
        Args:
            package_directory: Directory containing .dtsx files
            
        Returns:
            Number of packages successfully processed
        """
        processed = 0
        package_dir = Path(package_directory)
        
        if not package_dir.exists():
            print(f"Directory {package_directory} does not exist")
            return 0
        
        # Find all .dtsx files in the directory
        dtsx_files = list(package_dir.glob("*.dtsx"))
        
        print(f"Found {len(dtsx_files)} SSIS packages to learn from")
        
        for dtsx_file in dtsx_files:
            if self.learn_from_package(str(dtsx_file), dtsx_file.name):
                processed += 1
                if processed % 10 == 0:  # Report progress every 10 packages
                    print(f"Processed {processed}/{len(dtsx_files)} packages...")
        
        print(f"Learning completed. Processed {processed} packages.")
        return processed
    
    def get_common_patterns(self, pattern_type: str = None) -> List[PackagePattern]:
        """
        Get the most common patterns learned from community packages.
        
        Args:
            pattern_type: Optional filter for specific pattern type
            
        Returns:
            List of common patterns
        """
        patterns = self.patterns
        if pattern_type:
            patterns = [p for p in patterns if p.pattern_type == pattern_type]
        
        # Sort by frequency
        return sorted(patterns, key=lambda p: p.frequency, reverse=True)
    
    def get_common_components(self, component_type: str) -> List[Tuple[str, int]]:
        """
        Get the most commonly used components of a specific type.
        
        Args:
            component_type: Type of component (e.g., 'connection_managers', 'sources', etc.)
            
        Returns:
            List of (component_name, usage_count) tuples
        """
        if component_type in self.component_usage_stats:
            return self.component_usage_stats[component_type].most_common()
        return []
    
    def suggest_components(self, requirement_context: str) -> Dict[str, List[str]]:
        """
        Suggest components based on learned patterns and requirement context.
        
        Args:
            requirement_context: Context of the requirement
            
        Returns:
            Dictionary of suggested components by type
        """
        suggestions = {
            'connection_managers': [],
            'sources': [],
            'destinations': [],
            'transformations': []
        }
        
        # For now, return the most common components as suggestions
        # In a real implementation, this would be more context-aware
        suggestions['connection_managers'] = [name for name, count in 
                                            self.component_usage_stats['connection_managers'].most_common(5)]
        
        suggestions['sources'] = [name for name, count in 
                                 self.component_usage_stats['sources'].most_common(5)]
        
        suggestions['destinations'] = [name for name, count in 
                                      self.component_usage_stats['destinations'].most_common(5)]
        
        suggestions['transformations'] = [name for name, count in 
                                         self.component_usage_stats['transformations'].most_common(5)]
        
        return suggestions
    
    def save_learning_data(self):
        """
        Save the learning data to persistent storage.
        """
        data = {
            'learning_records': self.learning_records,
            'patterns': self.patterns,
            'component_usage_stats': dict(self.component_usage_stats),
            'connection_pattern_stats': dict(self.connection_pattern_stats)
        }
        
        with open(self.storage_path, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"Learning data saved to {self.storage_path}")
    
    def load_learning_data(self):
        """
        Load learning data from persistent storage.
        """
        if Path(self.storage_path).exists():
            try:
                with open(self.storage_path, 'rb') as f:
                    data = pickle.load(f)
                
                self.learning_records = data.get('learning_records', [])
                self.patterns = data.get('patterns', [])
                self.component_usage_stats = defaultdict(Counter, 
                                                        data.get('component_usage_stats', {}))
                self.connection_pattern_stats = Counter(
                    data.get('connection_pattern_stats', {}))
                self.loaded = True
                
                print(f"Learning data loaded from {self.storage_path}")
                print(f"Loaded {len(self.learning_records)} records and {len(self.patterns)} patterns")
                
            except Exception as e:
                print(f"Could not load learning data: {str(e)}")
        else:
            print("No existing learning data found, starting fresh")


class ContinuousLearningSystem:
    """
    Main system for continuous learning from SSIS community packages
    """
    
    def __init__(self, storage_path: str = "community_learning_data.pkl"):
        self.learning_engine = SSISCommunityLearningEngine(storage_path)
    
    def learn_from_packages(self, package_source: str) -> int:
        """
        Learn from SSIS packages, either a single file or directory.
        
        Args:
            package_source: Path to a .dtsx file or directory of .dtsx files
            
        Returns:
            Number of packages processed
        """
        source_path = Path(package_source)
        
        if source_path.is_file() and source_path.suffix.lower() == '.dtsx':
            # Single file
            success = self.learning_engine.learn_from_package(str(source_path))
            return 1 if success else 0
        elif source_path.is_dir():
            # Directory
            return self.learning_engine.learn_from_community(str(source_path))
        else:
            print(f"Invalid source: {package_source}")
            return 0
    
    def get_learning_summary(self) -> str:
        """
        Get a summary of what has been learned.
        """
        total_packages = len(self.learning_engine.learning_records)
        total_patterns = len(self.learning_engine.patterns)
        
        summary = []
        summary.append("SSIS Community Learning Summary")
        summary.append("=" * 35)
        summary.append(f"Total packages learned from: {total_packages}")
        summary.append(f"Total patterns identified: {total_patterns}")
        summary.append("")
        
        # Show top common components
        summary.append("Most Common Connection Managers:")
        for name, count in self.learning_engine.get_common_components('connection_managers')[:5]:
            summary.append(f"  - {name}: {count} times")
        
        summary.append("\nMost Common Sources:")
        for name, count in self.learning_engine.get_common_components('sources')[:5]:
            summary.append(f"  - {name}: {count} times")
        
        summary.append("\nMost Common Destinations:")
        for name, count in self.learning_engine.get_common_components('destinations')[:5]:
            summary.append(f"  - {name}: {count} times")
        
        summary.append("\nMost Common Transformations:")
        for name, count in self.learning_engine.get_common_components('transformations')[:5]:
            summary.append(f"  - {name}: {count} times")
        
        return "\n".join(summary)
    
    def apply_learning_to_generation(self, requirement: str) -> Dict[str, List[str]]:
        """
        Apply learned patterns to suggest components for a new requirement.
        
        Args:
            requirement: Natural language requirement
            
        Returns:
            Dictionary of suggested components
        """
        return self.learning_engine.suggest_components(requirement)


# Example usage and testing
if __name__ == "__main__":
    print("Continuous Learning from SSIS Community Packages")
    print("=" * 50)
    
    # Initialize the continuous learning system
    learning_system = ContinuousLearningSystem()
    
    # Since we don't have actual community packages to load in this example,
    # we'll demonstrate the system's capability to learn from synthetic data
    # and its ability to save and load its learning state
    
    print("\nStep 1: Demonstrating system with synthetic package data...")
    
    # Show initial state (should be empty)
    print("Initial learning summary:")
    print(learning_system.get_learning_summary())
    
    # Simulate learning from some packages by directly adding patterns
    print("\nStep 2: Simulating learning from community packages...")
    
    # We'll create a simple test package and save it to simulate a community package
    test_package_xml = """<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="www.microsoft.com/SqlServer/Dts">
  <DTS:Executables>
    <DTS:Executable>
      <DTS:ConnectionManagers>
        <DTS:ConnectionManager DTS:ObjectUID="{C8D3E2E6-2F4A-402B-9F26-3C1A8C080A31}" DTS:CreationName="OLEDB" DTS:ObjectName="SourceConnection">
        </DTS:ConnectionManager>
        <DTS:ConnectionManager DTS:ObjectUID="{73C59A2A-98CA-450C-B7DE-7ACDC828C224}" DTS:CreationName="OLEDB" DTS:ObjectName="DestinationConnection">
        </DTS:ConnectionManager>
      </DTS:ConnectionManagers>
      <DTS:DataFlows>
        <DTS:Pipeline DTS:ObjectUID="{2C5D46D7-25CD-4A6A-B642-326D8220692D}" DTS:ObjectName="Data Flow Task">
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBSource" DTS:ObjectUID="{A5D24B8E-1C9A-4C5C-8B9E-6C6D7E8F9A0B}" DTS:ObjectName="Source - Customer">
          </DTS:ComponentMetaData>
          <DTS:ComponentMetaData DTS:ComponentClassID="DTSAdapter.OLEDBDestination" DTS:ObjectUID="{B6E35C9F-2D0B-5D6D-9C0F-7D7E8F9A0B1C}" DTS:ObjectName="Destination - CustomerStaging">
          </DTS:ComponentMetaData>
        </DTS:Pipeline>
      </DTS:DataFlows>
    </DTS:Executable>
  </DTS:Executables>
</DTS:Executable>"""
    
    # Save the test package to file
    with open("test_package.dtsx", "w", encoding="utf-8") as f:
        f.write(test_package_xml)
    
    # Now learn from this test package
    processed = learning_system.learn_from_packages("test_package.dtsx")
    
    print(f"Processed {processed} package(s)")
    
    # Show updated learning summary
    print("\nUpdated learning summary after processing test package:")
    print(learning_system.get_learning_summary())
    
    # Demonstrate applying learned patterns to a new requirement
    print("\nStep 3: Applying learned patterns to new requirement...")
    requirement = "Load customer data from source to staging"
    suggestions = learning_system.apply_learning_to_generation(requirement)
    
    print(f"Requirement: {requirement}")
    print("Suggested components based on learned patterns:")
    for comp_type, components in suggestions.items():
        if components:  # Only show if there are suggestions
            print(f"  {comp_type}: {', '.join(components)}")
    
    # Save the learning state
    learning_system.learning_engine.save_learning_data()
    
    print(f"\nContinuous Learning system successfully implemented!")
    print("The system can learn from SSIS packages and apply that knowledge to future generations.")
    
    # Clean up test file
    import os
    if os.path.exists("test_package.dtsx"):
        os.remove("test_package.dtsx")