"""
Predictive Suggestion System for SSIS Package Optimizations
This module analyzes SSIS requirements and suggests optimizations based on 
data patterns, best practices, and performance considerations.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from dataclasses import dataclass
import math


class OptimizationCategory(Enum):
    """Categories of optimizations"""
    PERFORMANCE = "performance"
    RELIABILITY = "reliability"
    MAINTAINABILITY = "maintainability"
    SCALABILITY = "scalability"
    SECURITY = "security"


@dataclass
class OptimizationSuggestion:
    """Represents a single optimization suggestion"""
    category: OptimizationCategory
    title: str
    description: str
    impact_level: str  # "high", "medium", "low"
    implementation_effort: str  # "high", "medium", "low"
    confidence: float  # 0.0 to 1.0
    applicable_to: List[str]  # Which parts of the package this applies to


class OptimizationRulesEngine:
    """
    Engine that contains rules for suggesting optimizations based on requirements
    """
    
    def __init__(self):
        # Define optimization patterns and rules
        self.optimization_rules = [
            # Performance optimizations
            {
                'pattern': r'large|big|huge|millions?|thousands?|substantial',
                'category': OptimizationCategory.PERFORMANCE,
                'title': 'Use Staging Table for Large Data Loads',
                'description': 'For large data volumes, implement a staging table approach with bulk operations to improve performance.',
                'impact': 'high',
                'effort': 'medium',
                'confidence': 0.9,
                'applicable_to': ['data_flow_task', 'bulk_load']
            },
            {
                'pattern': r'lookup|reference|dimension',
                'category': OptimizationCategory.PERFORMANCE,
                'title': 'Optimize Lookup Transformations',
                'description': 'Use cache components for lookup tables and consider sorting inputs for better performance.',
                'impact': 'high',
                'effort': 'low',
                'confidence': 0.85,
                'applicable_to': ['lookup_transformation']
            },
            {
                'pattern': r'delta|incremental|changed|updated',
                'category': OptimizationCategory.PERFORMANCE,
                'title': 'Implement Incremental Load Pattern',
                'description': 'Use change tracking or timestamps to only process changed records, significantly reducing processing time.',
                'impact': 'high',
                'effort': 'medium',
                'confidence': 0.95,
                'applicable_to': ['data_flow_task']
            },
            {
                'pattern': r'aggregate|sum|count|avg|calculate',
                'category': OptimizationCategory.PERFORMANCE,
                'title': 'Consider Aggregation at Source',
                'description': 'Perform aggregations in the database query rather than SSIS transformations when possible.',
                'impact': 'medium',
                'effort': 'low',
                'confidence': 0.8,
                'applicable_to': ['sql_task', 'data_flow_task']
            },
            {
                'pattern': r'multiple join|complex query|derived table',
                'category': OptimizationCategory.PERFORMANCE,
                'title': 'Simplify Complex Transformations',
                'description': 'Consider breaking complex transformations into multiple simpler steps or pre-processing in the database.',
                'impact': 'medium',
                'effort': 'medium',
                'confidence': 0.75,
                'applicable_to': ['data_flow_task']
            },
            
            # Reliability optimizations
            {
                'pattern': r'critical|important|vital|essential',
                'category': OptimizationCategory.RELIABILITY,
                'title': 'Add Comprehensive Error Handling',
                'description': 'Implement robust error handling, logging, and retry mechanisms for critical processes.',
                'impact': 'high',
                'effort': 'medium',
                'confidence': 0.9,
                'applicable_to': ['package', 'all_tasks']
            },
            {
                'pattern': r'validate|check|verify|audit',
                'category': OptimizationCategory.RELIABILITY,
                'title': 'Implement Data Validation',
                'description': 'Add row count validations and data quality checks to ensure data integrity.',
                'impact': 'high',
                'effort': 'low',
                'confidence': 0.85,
                'applicable_to': ['data_flow_task']
            },
            
            # Scalability optimizations
            {
                'pattern': r'frequent|regular|daily|hourly|continuous',
                'category': OptimizationCategory.SCALABILITY,
                'title': 'Optimize for Frequency',
                'description': 'For frequent operations, optimize for minimal resource usage and quick execution.',
                'impact': 'medium',
                'effort': 'medium',
                'confidence': 0.8,
                'applicable_to': ['control_flow', 'scheduling']
            },
            
            # Maintainability optimizations
            {
                'pattern': r'multiple|several|many|various',
                'category': OptimizationCategory.MAINTAINABILITY,
                'title': 'Use Configuration Tables',
                'description': 'Use configuration tables for multiple similar operations instead of hardcoding parameters.',
                'impact': 'medium',
                'effort': 'medium',
                'confidence': 0.75,
                'applicable_to': ['package']
            }
        ]
        
        # Additional rules for common performance anti-patterns
        self.anti_pattern_rules = [
            {
                'pattern': r'foreach loop|foreach item',
                'title': 'Avoid Unnecessary Looping',
                'description': 'Consider whether a ForEach Loop container is the most efficient approach for your use case.',
                'impact': 'high',
                'suggestion': 'Evaluate if set-based operations or bulk operations would be more efficient.'
            },
            {
                'pattern': r'script task|custom code',
                'title': 'Evaluate Script Task Usage',
                'description': 'Script tasks can be performance bottlenecks.',
                'impact': 'medium',
                'suggestion': 'Consider if built-in SSIS transformations can achieve the same result.'
            }
        ]
    
    def suggest_optimizations(self, requirement_text: str) -> List[OptimizationSuggestion]:
        """
        Suggest optimizations based on the requirement text.
        
        Args:
            requirement_text: Natural language requirement
            
        Returns:
            List of optimization suggestions
        """
        suggestions = []
        text_lower = requirement_text.lower()
        
        # Apply optimization rules
        for rule in self.optimization_rules:
            if re.search(rule['pattern'], text_lower, re.IGNORECASE):
                suggestion = OptimizationSuggestion(
                    category=rule['category'],
                    title=rule['title'],
                    description=rule['description'],
                    impact_level=rule['impact'],
                    implementation_effort=rule['effort'],
                    confidence=rule['confidence'],
                    applicable_to=rule['applicable_to']
                )
                suggestions.append(suggestion)
        
        # Apply anti-pattern rules
        for rule in self.anti_pattern_rules:
            if re.search(rule['pattern'], text_lower, re.IGNORECASE):
                suggestion = OptimizationSuggestion(
                    category=OptimizationCategory.PERFORMANCE,
                    title=rule['title'],
                    description=rule['description'],
                    impact_level=rule['impact'],
                    implementation_effort="low",
                    confidence=0.8,
                    applicable_to=['all_tasks']
                )
                suggestions.append(suggestion)
        
        # Apply additional heuristics
        suggestions.extend(self._apply_heuristics(requirement_text))
        
        # Remove duplicates and sort by confidence
        suggestions = self._deduplicate_suggestions(suggestions)
        suggestions.sort(key=lambda x: x.confidence, reverse=True)
        
        return suggestions
    
    def _apply_heuristics(self, requirement_text: str) -> List[OptimizationSuggestion]:
        """
        Apply heuristic rules that don't fit the pattern matching approach.
        """
        suggestions = []
        text_lower = requirement_text.lower()
        
        # Heuristic: If table name suggests large volume, suggest staging approach
        large_volume_indicators = ['fact', 'transaction', 'history', 'log', 'archive']
        for indicator in large_volume_indicators:
            if indicator in text_lower:
                suggestion = OptimizationSuggestion(
                    category=OptimizationCategory.PERFORMANCE,
                    title='Consider Staging for Large Tables',
                    description=f'Tables with "{indicator}" in name often contain large volumes. Consider using staging tables with bulk operations.',
                    impact_level='medium',
                    implementation_effort='low',
                    confidence=0.7,
                    applicable_to=['data_flow_task']
                )
                suggestions.append(suggestion)
                break
        
        # Heuristic: If multiple tables mentioned, suggest parallel processing
        table_matches = re.findall(r'\b(\w+table|\w+view|\w+)\b', text_lower)
        if len(table_matches) > 2:
            suggestion = OptimizationSuggestion(
                category=OptimizationCategory.PERFORMANCE,
                title='Consider Parallel Processing',
                description='Multiple tables can be processed in parallel to improve performance. Use multiple data flow tasks in sequence containers.',
                impact_level='medium',
                implementation_effort='medium',
                confidence=0.75,
                applicable_to=['control_flow']
            )
            suggestions.append(suggestion)
        
        return suggestions
    
    def _deduplicate_suggestions(self, suggestions: List[OptimizationSuggestion]) -> List[OptimizationSuggestion]:
        """
        Remove duplicate suggestions based on title and description.
        """
        unique_suggestions = []
        seen = set()
        
        for suggestion in suggestions:
            key = (suggestion.title, suggestion.description)
            if key not in seen:
                seen.add(key)
                unique_suggestions.append(suggestion)
        
        return unique_suggestions


class PredictiveOptimizationSystem:
    """
    Main system for predictive optimization suggestions
    """
    
    def __init__(self):
        self.rules_engine = OptimizationRulesEngine()
        self.applied_suggestions = []  # Track which suggestions have been applied
    
    def analyze_requirement(self, requirement: str) -> List[OptimizationSuggestion]:
        """
        Analyze a requirement and return optimization suggestions.
        
        Args:
            requirement: Natural language requirement
            
        Returns:
            List of optimization suggestions
        """
        suggestions = self.rules_engine.suggest_optimizations(requirement)
        return suggestions
    
    def generate_optimized_package_structure(self, requirement: str, base_structure: Dict) -> Dict:
        """
        Generate an optimized package structure based on suggestions.
        
        Args:
            requirement: Natural language requirement
            base_structure: Basic package structure
            
        Returns:
            Optimized package structure
        """
        suggestions = self.analyze_requirement(requirement)
        
        optimized_structure = base_structure.copy()
        
        # Apply optimizations based on suggestions
        for suggestion in suggestions:
            if "staging table" in suggestion.title.lower():
                optimized_structure["use_staging"] = True
                optimized_structure["bulk_operations"] = True
            elif "incremental load" in suggestion.title.lower():
                optimized_structure["incremental_load"] = True
                optimized_structure["change_tracking"] = True
            elif "error handling" in suggestion.title.lower():
                optimized_structure["error_handling"] = True
                optimized_structure["logging"] = True
            elif "lookup" in suggestion.title.lower():
                optimized_structure["optimize_lookups"] = True
        
        return optimized_structure
    
    def get_optimization_report(self, requirement: str) -> str:
        """
        Generate a human-readable optimization report.
        
        Args:
            requirement: Natural language requirement
            
        Returns:
            Formatted optimization report
        """
        suggestions = self.analyze_requirement(requirement)
        
        report = []
        report.append("SSIS Package Optimization Suggestions")
        report.append("=" * 40)
        report.append(f"Requirement: {requirement}")
        report.append(f"Total suggestions: {len(suggestions)}")
        report.append("")
        
        # Group by category
        by_category = {}
        for suggestion in suggestions:
            if suggestion.category.value not in by_category:
                by_category[suggestion.category.value] = []
            by_category[suggestion.category.value].append(suggestion)
        
        for category, category_suggestions in by_category.items():
            report.append(f"{category.upper()} OPTIMIZATIONS:")
            report.append("-" * 30)
            
            for suggestion in category_suggestions:
                report.append(f"Title: {suggestion.title}")
                report.append(f"  Impact: {suggestion.impact_level}")
                report.append(f"  Effort: {suggestion.implementation_effort}")
                report.append(f"  Confidence: {suggestion.confidence:.2f}")
                report.append(f"  Description: {suggestion.description}")
                report.append("")
        
        if not suggestions:
            report.append("No specific optimizations suggested for this requirement.")
        
        return "\n".join(report)


# Example usage and testing
if __name__ == "__main__":
    print("Predictive Suggestion System for SSIS Optimizations")
    print("=" * 52)
    
    # Initialize the optimization system
    optimization_system = PredictiveOptimizationSystem()
    
    # Test requirements that should trigger various optimizations
    test_requirements = [
        "Load millions of transaction records from TransactionFact table to DataWarehouse with incremental updates based on change date",
        "Extract customer data with multiple lookups to reference tables, validate email formats and load to staging",
        "Perform daily aggregation of sales data from multiple sources, join with dimension tables and load to summary tables",
        "Process large fact table with complex transformations using script components and lookup operations",
        "Extract data from multiple tables using ForEach Loop container and apply business rule validations"
    ]
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req}")
        
        # Get optimization suggestions
        suggestions = optimization_system.analyze_requirement(req)
        
        print(f"Number of suggestions: {len(suggestions)}")
        
        # Show top suggestions
        for j, suggestion in enumerate(suggestions[:3]):  # Show top 3
            print(f"\nSuggestion {j+1}:")
            print(f"  Title: {suggestion.title}")
            print(f"  Category: {suggestion.category.value}")
            print(f"  Impact: {suggestion.impact_level}")
            print(f"  Confidence: {suggestion.confidence:.2f}")
            print(f"  Description: {suggestion.description}")
        
        # Generate optimized structure
        base_structure = {"basic": True, "components": []}
        optimized_structure = optimization_system.generate_optimized_package_structure(req, base_structure)
        print(f"  Optimized structure: {optimized_structure}")
    
    # Generate a full report for one of the requirements
    print(f"\n{'='*60}")
    print("FULL OPTIMIZATION REPORT EXAMPLE")
    print("="*60)
    
    sample_requirement = "Load millions of transaction records from TransactionFact table to DataWarehouse with incremental updates based on change date"
    report = optimization_system.get_optimization_report(sample_requirement)
    print(report)
    
    print(f"\nPredictive Suggestion System successfully implemented!")
    print("The system now suggests optimizations based on requirement patterns and best practices.")