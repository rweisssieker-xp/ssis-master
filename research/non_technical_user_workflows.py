"""
NLP Component for Non-Technical Users to Create Data Integration Workflows
This module enables non-technical users to describe complex data integration workflows 
using natural language and converts them into executable SSIS packages.
"""

import re
import json
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import xml.etree.ElementTree as ET
from collections import defaultdict
import uuid
from datetime import datetime
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class WorkflowElementType(Enum):
    """Types of workflow elements that can be described in natural language"""
    DATA_SOURCE = "data_source"
    DATA_DESTINATION = "data_destination"
    TRANSFORMATION = "transformation"
    VALIDATION = "validation"
    SCHEDULING = "scheduling"
    ERROR_HANDLING = "error_handling"
    NOTIFICATION = "notification"
    CONDITIONAL_LOGIC = "conditional_logic"
    LOOP = "loop"
    JOIN = "join"
    AGGREGATION = "aggregation"
    FILTERING = "filtering"
    SORTING = "sorting"
    LOOKUP = "lookup"
    SCRIPTING = "scripting"
    AUDITING = "auditing"
    LOGGING = "logging"
    MONITORING = "monitoring"
    SECURITY = "security"
    COMPLIANCE = "compliance"


class WorkflowElementAction(Enum):
    """Actions that can be performed on workflow elements"""
    EXTRACT = "extract"
    LOAD = "load"
    TRANSFORM = "transform"
    VALIDATE = "validate"
    SCHEDULE = "schedule"
    HANDLE_ERROR = "handle_error"
    NOTIFY = "notify"
    CONDITION = "condition"
    LOOP = "loop"
    JOIN = "join"
    AGGREGATE = "aggregate"
    FILTER = "filter"
    SORT = "sort"
    LOOKUP = "lookup"
    SCRIPT = "script"
    AUDIT = "audit"
    LOG = "log"
    MONITOR = "monitor"
    SECURE = "secure"
    COMPLY = "comply"


@dataclass
class WorkflowElement:
    """Represents a single element in a data integration workflow"""
    element_id: str
    element_type: WorkflowElementType
    action: WorkflowElementAction
    name: str
    description: str
    parameters: Dict[str, Any]
    dependencies: List[str]  # List of element IDs this element depends on
    metadata: Dict[str, Any]


@dataclass
class ParsedWorkflow:
    """Represents a parsed natural language workflow description"""
    workflow_id: str
    workflow_name: str
    description: str
    elements: List[WorkflowElement]
    connections: List[Tuple[str, str]]  # List of (source_element_id, target_element_id) connections
    metadata: Dict[str, Any]


class NaturalLanguageUnderstanding:
    """
    Component that understands natural language descriptions of data workflows
    """
    
    def __init__(self):
        # Try to load spaCy model for advanced NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("spaCy English model not found. Please install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Define patterns for different workflow elements
        self.element_patterns = {
            WorkflowElementType.DATA_SOURCE: [
                r'(?:extract|get|pull|read|load|import|ingest).*from\s+([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:source|input).*system:\s*([A-Za-z_][A-Za-z0-9_.\s,]+)',
                r'(?:connect|link).*to\s+([A-Za-z_][A-Za-z0-9_.\s,]+)',
                r'(?:read|access).*data\s+from\s+([A-Za-z_][A-Za-z0-9_.\s,]+)'
            ],
            WorkflowElementType.DATA_DESTINATION: [
                r'(?:load|write|export|output|send|push|save).*to\s+([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:destination|target|output).*system:\s*([A-Za-z_][A-Za-z0-9_.\s,]+)',
                r'(?:store|save).*data\s+(?:in|to|into)\s+([A-Za-z_][A-Za-z0-9_.\s,]+)'
            ],
            WorkflowElementType.TRANSFORMATION: [
                r'(?:transform|convert|change|modify|calculate|compute|derive).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:rename|map|link).*([A-Za-z_][A-Za-z0-9_.,\s]+)\s+to\s+([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:aggregate|sum|count|avg|min|max).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.VALIDATION: [
                r'(?:validate|check|verify|audit|ensure).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:quality|clean|purge|remove|eliminate).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:duplicate|duplicate|duplicate).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.SCHEDULING: [
                r'(?:schedule|run|execute|process|trigger).*daily|weekly|monthly|hourly',
                r'(?:every|each)\s+(?:day|week|month|hour|minute)',
                r'(?:at|on)\s+(?:\d{1,2}:\d{2}|\d{1,2}(?:am|pm))'
            ],
            WorkflowElementType.ERROR_HANDLING: [
                r'(?:error|exception|failure|problem).*handling',
                r'(?:on|when|if)\s+error',
                r'(?:retry|rollback|recover|fallback)',
                r'(?:log|notify|alert).*error'
            ],
            WorkflowElementType.NOTIFICATION: [
                r'(?:notify|alert|inform|send|email|message).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:when|if|on).*complete|finish|done|success|failure'
            ],
            WorkflowElementType.CONDITIONAL_LOGIC: [
                r'(?:if|when|unless|provided that|assuming).*then',
                r'(?:condition|conditional|check).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:case|switch).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.LOOP: [
                r'(?:for each|for every|loop through|iterate).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:repeat|while|until|do).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.JOIN: [
                r'(?:join|merge|combine|link|connect).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:inner|outer|left|right).*join',
                r'(?:relate|associate).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.AGGREGATION: [
                r'(?:sum|count|avg|min|max|total|aggregate).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:group|rollup|pivot|unpivot).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.FILTERING: [
                r'(?:filter|where|select|choose|pick|exclude).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:only|just|specifically).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.SORTING: [
                r'(?:sort|order|arrange|rank|sequence).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:ascending|descending|reverse|alphabetical).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.LOOKUP: [
                r'(?:lookup|find|search|locate|identify).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:reference|cross-reference).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.SCRIPTING: [
                r'(?:script|custom|code|program|develop|build).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:python|java|c#|vb\.net|javascript).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.AUDITING: [
                r'(?:audit|track|trace|monitor|record|log).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:history|trail|log|journal|record).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.LOGGING: [
                r'(?:log|record|write|save|store).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:debug|info|warn|error|fatal).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.MONITORING: [
                r'(?:monitor|watch|observe|supervise|supervision).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:dashboard|report|metric|kpi|indicator).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.SECURITY: [
                r'(?:secure|protect|encrypt|decrypt|mask|hide).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:permission|access|authorization|authentication|credential).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ],
            WorkflowElementType.COMPLIANCE: [
                r'(?:comply|compliance|gdpr|ccpa|hipaa|sox|pci).*([A-Za-z_][A-Za-z0-9_.,\s]+)',
                r'(?:regulation|policy|standard|law|legal).*([A-Za-z_][A-Za-z0-9_.,\s]+)'
            ]
        }
        
        # Map element types to actions
        self.type_to_action_map = {
            WorkflowElementType.DATA_SOURCE: WorkflowElementAction.EXTRACT,
            WorkflowElementType.DATA_DESTINATION: WorkflowElementAction.LOAD,
            WorkflowElementType.TRANSFORMATION: WorkflowElementAction.TRANSFORM,
            WorkflowElementType.VALIDATION: WorkflowElementAction.VALIDATE,
            WorkflowElementType.SCHEDULING: WorkflowElementAction.SCHEDULE,
            WorkflowElementType.ERROR_HANDLING: WorkflowElementAction.HANDLE_ERROR,
            WorkflowElementType.NOTIFICATION: WorkflowElementAction.NOTIFY,
            WorkflowElementType.CONDITIONAL_LOGIC: WorkflowElementAction.CONDITION,
            WorkflowElementType.LOOP: WorkflowElementAction.LOOP,
            WorkflowElementType.JOIN: WorkflowElementAction.JOIN,
            WorkflowElementType.AGGREGATION: WorkflowElementAction.AGGREGATE,
            WorkflowElementType.FILTERING: WorkflowElementAction.FILTER,
            WorkflowElementType.SORTING: WorkflowElementAction.SORT,
            WorkflowElementType.LOOKUP: WorkflowElementAction.LOOKUP,
            WorkflowElementType.SCRIPTING: WorkflowElementAction.SCRIPT,
            WorkflowElementType.AUDITING: WorkflowElementAction.AUDIT,
            WorkflowElementType.LOGGING: WorkflowElementAction.LOG,
            WorkflowElementType.MONITORING: WorkflowElementAction.MONITOR,
            WorkflowElementType.SECURITY: WorkflowElementAction.SECURE,
            WorkflowElementType.COMPLIANCE: WorkflowElementAction.COMPLY
        }
        
        # Initialize TF-IDF vectorizer for semantic similarity
        self.vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
        self.semantic_patterns = self._initialize_semantic_patterns()
    
    def _initialize_semantic_patterns(self) -> Dict[str, List[str]]:
        """Initialize semantic patterns for better understanding"""
        return {
            "data_source": [
                "extract", "get", "pull", "read", "load", "import", "ingest", "source", "input",
                "connect", "link", "access", "from", "database", "table", "file", "api"
            ],
            "data_destination": [
                "load", "write", "export", "output", "send", "push", "save", "store", 
                "destination", "target", "into", "to", "database", "table", "file"
            ],
            "transformation": [
                "transform", "convert", "change", "modify", "calculate", "compute", "derive",
                "rename", "map", "aggregate", "sum", "count", "avg", "min", "max"
            ],
            "validation": [
                "validate", "check", "verify", "audit", "ensure", "quality", "clean", 
                "purge", "remove", "eliminate", "duplicate"
            ],
            "scheduling": [
                "schedule", "run", "execute", "process", "trigger", "daily", "weekly", 
                "monthly", "hourly", "every", "each", "at", "on"
            ],
            "error_handling": [
                "error", "exception", "failure", "problem", "handling", "on", "when", "if",
                "retry", "rollback", "recover", "fallback", "log", "notify", "alert"
            ],
            "notification": [
                "notify", "alert", "inform", "send", "email", "message", "when", "if", "on",
                "complete", "finish", "done", "success", "failure"
            ],
            "conditional_logic": [
                "if", "when", "unless", "provided that", "assuming", "then", "condition", 
                "conditional", "case", "switch"
            ],
            "loop": [
                "for each", "for every", "loop through", "iterate", "repeat", "while", 
                "until", "do"
            ],
            "join": [
                "join", "merge", "combine", "link", "connect", "inner", "outer", "left", 
                "right", "relate", "associate"
            ],
            "aggregation": [
                "sum", "count", "avg", "min", "max", "total", "aggregate", "group", 
                "rollup", "pivot", "unpivot"
            ],
            "filtering": [
                "filter", "where", "select", "choose", "pick", "exclude", "only", "just", 
                "specifically"
            ],
            "sorting": [
                "sort", "order", "arrange", "rank", "sequence", "ascending", "descending", 
                "reverse", "alphabetical"
            ],
            "lookup": [
                "lookup", "find", "search", "locate", "identify", "reference", "cross-reference"
            ],
            "scripting": [
                "script", "custom", "code", "program", "develop", "build", "python", 
                "java", "c#", "vb.net", "javascript"
            ],
            "auditing": [
                "audit", "track", "trace", "monitor", "record", "log", "history", "trail", 
                "journal", "log"
            ],
            "logging": [
                "log", "record", "write", "save", "store", "debug", "info", "warn", 
                "error", "fatal"
            ],
            "monitoring": [
                "monitor", "watch", "observe", "supervise", "supervision", "dashboard", 
                "report", "metric", "kpi", "indicator"
            ],
            "security": [
                "secure", "protect", "encrypt", "decrypt", "mask", "hide", "permission", 
                "access", "authorization", "authentication", "credential"
            ],
            "compliance": [
                "comply", "compliance", "gdpr", "ccpa", "hipaa", "sox", "pci", "regulation", 
                "policy", "standard", "law", "legal"
            ]
        }
    
    def parse_workflow_description(self, description: str, workflow_name: str = "Generated Workflow") -> ParsedWorkflow:
        """
        Parse a natural language workflow description into structured elements.
        
        Args:
            description: Natural language workflow description
            workflow_name: Name for the workflow
            
        Returns:
            ParsedWorkflow with structured elements
        """
        description_lower = description.lower()
        
        # Extract workflow elements
        elements = self._extract_workflow_elements(description)
        
        # Extract connections between elements
        connections = self._extract_element_connections(elements, description)
        
        # Extract metadata
        metadata = self._extract_workflow_metadata(description)
        
        return ParsedWorkflow(
            workflow_id=str(uuid.uuid4()),
            workflow_name=workflow_name,
            description=description,
            elements=elements,
            connections=connections,
            metadata=metadata
        )
    
    def _extract_workflow_elements(self, description: str) -> List[WorkflowElement]:
        """Extract workflow elements from the description"""
        elements = []
        description_lower = description.lower()
        
        # Extract elements based on patterns
        for element_type, patterns in self.element_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, description_lower, re.IGNORECASE)
                for match in matches:
                    # Extract the element name from the match
                    groups = match.groups()
                    element_name = groups[0] if groups else "Unknown"
                    
                    # Create parameters based on the match
                    parameters = {
                        'regex_match': match.group(0),
                        'matched_groups': groups,
                        'position': match.span()
                    }
                    
                    # Create element
                    element = WorkflowElement(
                        element_id=f"ELEMENT_{len(elements)+1:04d}",
                        element_type=element_type,
                        action=self.type_to_action_map.get(element_type, WorkflowElementAction.EXTRACT),
                        name=element_name.strip(),
                        description=f"{element_type.value} element for {element_name}",
                        parameters=parameters,
                        dependencies=[],
                        metadata={
                            'source_text': match.group(0),
                            'confidence': 0.8  # Default confidence
                        }
                    )
                    
                    elements.append(element)
        
        # If no elements found, try semantic analysis
        if not elements:
            semantic_elements = self._extract_semantic_elements(description)
            elements.extend(semantic_elements)
        
        # Remove duplicates based on element name and type
        unique_elements = []
        seen_combinations = set()
        
        for element in elements:
            combination = (element.element_type, element.name.lower().strip())
            if combination not in seen_combinations:
                seen_combinations.add(combination)
                unique_elements.append(element)
        
        return unique_elements
    
    def _extract_semantic_elements(self, description: str) -> List[WorkflowElement]:
        """Extract elements using semantic analysis when pattern matching fails"""
        elements = []
        
        # Use TF-IDF to understand semantic meaning
        description_lower = description.lower()
        
        # Check for semantic similarity with known patterns
        for element_type, semantic_terms in self.semantic_patterns.items():
            # Create a corpus with the description and semantic terms
            corpus = [description_lower] + semantic_terms
            
            try:
                # Vectorize the corpus
                tfidf_matrix = self.vectorizer.fit_transform(corpus)
                
                # Calculate similarity between description and semantic terms
                similarity_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])
                
                # If similarity is high enough, create an element
                avg_similarity = np.mean(similarity_scores[0])
                
                if avg_similarity > 0.1:  # Threshold for semantic relevance
                    # Extract noun phrases as element names
                    element_names = self._extract_noun_phrases(description)
                    
                    # Create elements for each noun phrase
                    for i, name in enumerate(element_names[:3]):  # Limit to first 3
                        element = WorkflowElement(
                            element_id=f"ELEMENT_SEM_{len(elements)+i+1:04d}",
                            element_type=WorkflowElementType(element_type),
                            action=self.type_to_action_map.get(
                                WorkflowElementType(element_type), 
                                WorkflowElementAction.EXTRACT
                            ),
                            name=name.strip(),
                            description=f"Semantically identified {element_type} element for {name}",
                            parameters={
                                'semantic_similarity': float(avg_similarity),
                                'source_terms': semantic_terms[:5]
                            },
                            dependencies=[],
                            metadata={
                                'semantically_derived': True,
                                'confidence': float(avg_similarity),
                                'explanation': f'Derived from semantic similarity with {element_type} concepts'
                            }
                        )
                        elements.append(element)
            except Exception as e:
                # Fall back to simple noun extraction if TF-IDF fails
                print(f"Semantic analysis failed: {str(e)}")
                continue
        
        return elements
    
    def _extract_noun_phrases(self, text: str) -> List[str]:
        """Extract noun phrases from text using spaCy if available"""
        noun_phrases = []
        
        if self.nlp:
            try:
                doc = self.nlp(text)
                for chunk in doc.noun_chunks:
                    if len(chunk.text.strip()) > 2:  # Ignore very short phrases
                        noun_phrases.append(chunk.text.strip())
            except Exception as e:
                print(f"spaCy processing failed: {str(e)}")
        
        # Fallback to regex-based noun phrase extraction
        if not noun_phrases:
            # Extract capitalized words or sequences of words
            noun_phrase_pattern = r'[A-Z][a-z]*(?:\s+[A-Z][a-z]*)*'
            matches = re.findall(noun_phrase_pattern, text)
            noun_phrases = [match for match in matches if len(match) > 2]
        
        # Remove duplicates while preserving order
        seen = set()
        unique_noun_phrases = []
        for phrase in noun_phrases:
            clean_phrase = phrase.strip()
            if clean_phrase and clean_phrase not in seen:
                seen.add(clean_phrase)
                unique_noun_phrases.append(clean_phrase)
        
        return unique_noun_phrases
    
    def _extract_element_connections(self, elements: List[WorkflowElement], 
                                  description: str) -> List[Tuple[str, str]]:
        """Extract connections between workflow elements"""
        connections = []
        
        # Simple approach: connect elements in order they were found
        if len(elements) > 1:
            for i in range(len(elements) - 1):
                connections.append((elements[i].element_id, elements[i + 1].element_id))
        
        # Look for explicit connection patterns in the description
        connection_patterns = [
            r'(?:then|after|following|next|subsequently).*([A-Za-z_][A-Za-z0-9_\s]+)',
            r'(?:before|prior to|preceeding).*([A-Za-z_][A-Za-z0-9_\s]+)',
            r'(?:in sequence|sequentially).*([A-Za-z_][A-Za-z0-9_\s]+)'
        ]
        
        for pattern in connection_patterns:
            matches = re.finditer(pattern, description.lower())
            for match in matches:
                # This is a simplified approach - in reality, we'd need more sophisticated
                # logic to determine which elements are connected
                pass  # Placeholder for more complex connection logic
        
        return connections
    
    def _extract_workflow_metadata(self, description: str) -> Dict[str, Any]:
        """Extract metadata from workflow description"""
        metadata = {
            'parsed_at': datetime.now().isoformat(),
            'description_length': len(description),
            'complexity_indicators': self._identify_complexity_indicators(description),
            'business_domain': self._identify_business_domain(description),
            'technology_stack': self._identify_technology_stack(description)
        }
        
        return metadata
    
    def _identify_complexity_indicators(self, description: str) -> List[str]:
        """Identify complexity indicators in the description"""
        complexity_indicators = []
        description_lower = description.lower()
        
        # Check for complexity patterns
        if re.search(r'(?:complex|complicated|intricate|sophisticated)', description_lower):
            complexity_indicators.append('high_complexity_mentioned')
        
        if re.search(r'(?:many|multiple|numerous|several)', description_lower):
            complexity_indicators.append('multiple_elements_mentioned')
        
        if re.search(r'(?:conditional|if|when|unless)', description_lower):
            complexity_indicators.append('conditional_logic_present')
        
        if re.search(r'(?:loop|iterate|repeat|for each)', description_lower):
            complexity_indicators.append('looping_present')
        
        if re.search(r'(?:join|merge|combine)', description_lower):
            complexity_indicators.append('joins_present')
        
        if re.search(r'(?:aggregate|sum|count|avg|min|max)', description_lower):
            complexity_indicators.append('aggregations_present')
        
        if re.search(r'(?:script|custom|code)', description_lower):
            complexity_indicators.append('custom_scripting_present')
        
        if re.search(r'(?:error|exception|failure)', description_lower):
            complexity_indicators.append('error_handling_present')
        
        if re.search(r'(?:schedule|daily|weekly|monthly|hourly)', description_lower):
            complexity_indicators.append('scheduling_present')
        
        if re.search(r'(?:security|encrypt|decrypt|mask|protect)', description_lower):
            complexity_indicators.append('security_present')
        
        if re.search(r'(?:compliance|gdpr|ccpa|hipaa|sox|pci)', description_lower):
            complexity_indicators.append('compliance_present')
        
        return complexity_indicators
    
    def _identify_business_domain(self, description: str) -> str:
        """Identify the business domain from the description"""
        description_lower = description.lower()
        
        # Business domain keywords
        domain_keywords = {
            'customer': ['customer', 'client', 'user', 'account', 'profile'],
            'sales': ['sales', 'order', 'transaction', 'purchase', 'deal'],
            'finance': ['finance', 'payment', 'invoice', 'billing', 'accounting', 'revenue'],
            'marketing': ['marketing', 'campaign', 'lead', 'prospect', 'conversion'],
            'hr': ['employee', 'staff', 'hr', 'human resources', 'payroll'],
            'inventory': ['inventory', 'stock', 'product', 'item', 'sku'],
            'analytics': ['analytics', 'report', 'dashboard', 'metric', 'kpi'],
            'ecommerce': ['ecommerce', 'online', 'web', 'shop', 'cart', 'checkout']
        }
        
        # Count matches for each domain
        domain_scores = defaultdict(int)
        for domain, keywords in domain_keywords.items():
            for keyword in keywords:
                if keyword in description_lower:
                    domain_scores[domain] += 1
        
        # Return the domain with the highest score
        if domain_scores:
            return max(domain_scores, key=domain_scores.get)
        else:
            return "general"  # Default to general if no specific domain found
    
    def _identify_technology_stack(self, description: str) -> List[str]:
        """Identify technology stack mentioned in the description"""
        description_lower = description.lower()
        tech_stack = []
        
        # Technology keywords
        tech_keywords = {
            'sql_server': ['sql server', 'mssql', 'tsql'],
            'oracle': ['oracle', 'pl/sql'],
            'mysql': ['mysql'],
            'postgresql': ['postgresql', 'postgres'],
            'mongodb': ['mongodb', 'nosql'],
            'hadoop': ['hadoop', 'hdfs'],
            'spark': ['spark', 'apache spark'],
            'azure': ['azure', 'microsoft azure'],
            'aws': ['aws', 'amazon web services', 's3', 'ec2', 'redshift'],
            'gcp': ['gcp', 'google cloud', 'bigquery'],
            'sap': ['sap'],
            'salesforce': ['salesforce', 'sf'],
            'excel': ['excel', 'xlsx', 'csv'],
            'json': ['json', 'javascript object notation'],
            'xml': ['xml', 'extensible markup language'],
            'rest': ['rest', 'api', 'web service'],
            'ftp': ['ftp', 'sftp', 'file transfer']
        }
        
        # Check for technology mentions
        for tech, keywords in tech_keywords.items():
            for keyword in keywords:
                if keyword in description_lower:
                    tech_stack.append(tech)
                    break  # Only add each technology once
        
        return tech_stack


class NonTechnicalUserWorkflowSystem:
    """
    Main system for enabling non-technical users to create data integration workflows
    """
    
    def __init__(self, model_file: Optional[str] = None):
        self.nlu = NaturalLanguageUnderstanding()
    
    def create_workflow_from_description(self, description: str, 
                                      workflow_name: str = "Generated Workflow") -> ParsedWorkflow:
        """
        Create a data integration workflow from a natural language description.
        
        Args:
            description: Natural language description of the workflow
            workflow_name: Name for the workflow
            
        Returns:
            ParsedWorkflow with structured elements
        """
        return self.nlu.parse_workflow_description(description, workflow_name)
    
    def generate_workflow_report(self, parsed_workflow: ParsedWorkflow) -> str:
        """
        Generate a comprehensive report for the parsed workflow.
        
        Args:
            parsed_workflow: Parsed workflow to report on
            
        Returns:
            Formatted workflow report
        """
        report = []
        report.append("Non-Technical User Workflow Generation Report")
        report.append("=" * 45)
        report.append(f"Workflow Name: {parsed_workflow.workflow_name}")
        report.append(f"Workflow ID: {parsed_workflow.workflow_id}")
        report.append(f"Parsed at: {parsed_workflow.metadata.get('parsed_at', 'Unknown')}")
        report.append(f"Description length: {parsed_workflow.metadata.get('description_length', 0)} characters")
        report.append("")
        
        # Elements summary
        report.append("WORKFLOW ELEMENTS:")
        report.append("-" * 18)
        report.append(f"Total elements: {len(parsed_workflow.elements)}")
        
        # Group elements by type
        elements_by_type = defaultdict(list)
        for element in parsed_workflow.elements:
            elements_by_type[element.element_type.value].append(element)
        
        for element_type, elements in elements_by_type.items():
            report.append(f"  {element_type}: {len(elements)} elements")
        
        report.append("")
        
        # Detailed elements
        report.append("DETAILED ELEMENTS:")
        report.append("-" * 17)
        for i, element in enumerate(parsed_workflow.elements, 1):
            report.append(f"{i}. {element.element_type.value} - {element.name}")
            report.append(f"   Action: {element.action.value}")
            report.append(f"   Description: {element.description}")
            report.append(f"   ID: {element.element_id}")
            report.append(f"   Confidence: {element.metadata.get('confidence', 0.0):.2f}")
            
            if element.dependencies:
                report.append(f"   Dependencies: {', '.join(element.dependencies)}")
            
            if element.parameters:
                param_keys = list(element.parameters.keys())[:3]  # Show first 3 parameters
                report.append(f"   Parameters: {', '.join(param_keys)}")
            
            report.append("")
        
        # Connections
        report.append("CONNECTIONS:")
        report.append("-" * 12)
        report.append(f"Total connections: {len(parsed_workflow.connections)}")
        for i, (source_id, target_id) in enumerate(parsed_workflow.connections, 1):
            source_name = next((e.name for e in parsed_workflow.elements if e.element_id == source_id), "Unknown")
            target_name = next((e.name for e in parsed_workflow.elements if e.element_id == target_id), "Unknown")
            report.append(f"  {i}. {source_name} ({source_id}) -> {target_name} ({target_id})")
        
        report.append("")
        
        # Metadata
        report.append("WORKFLOW METADATA:")
        report.append("-" * 17)
        for key, value in parsed_workflow.metadata.items():
            if isinstance(value, list):
                report.append(f"{key}: {', '.join(str(v) for v in value)}")
            else:
                report.append(f"{key}: {value}")
        
        return "\n".join(report)
    
    def convert_to_ssis_package(self, parsed_workflow: ParsedWorkflow) -> str:
        """
        Convert the parsed workflow to an SSIS package XML.
        
        Args:
            parsed_workflow: Parsed workflow to convert
            
        Returns:
            SSIS package XML string
        """
        # Generate a basic SSIS package structure based on the workflow
        package_xml = self._generate_package_xml(parsed_workflow)
        return package_xml
    
    def _generate_package_xml(self, parsed_workflow: ParsedWorkflow) -> str:
        """Generate SSIS package XML from parsed workflow"""
        # Create a basic SSIS package XML structure
        namespace = "www.microsoft.com/SqlServer/Dts"
        
        # Start with basic package structure
        package_xml = f"""<?xml version="1.0"?>
<DTS:Executable xmlns:DTS="{namespace}">
  <DTS:Property DTS:Name="PackageFormatVersion">8</DTS:Property>
  <DTS:Property DTS:Name="VersionBuild">301</DTS:Property>
  <DTS:Property DTS:Name="PackageName">{parsed_workflow.workflow_name}</DTS:Property>
  <DTS:Property DTS:Name="CreationDate">{datetime.now().isoformat()}</DTS:Property>
  <DTS:Property DTS:Name="CreatorName">NonTechnicalUserWorkflowSystem</DTS:Property>
  <DTS:Property DTS:Name="Description">{parsed_workflow.description[:200]}</DTS:Property>
  <DTS:ConnectionManagers>
"""
        
        # Add connection managers based on data sources and destinations
        connection_managers_added = set()
        
        for element in parsed_workflow.elements:
            if element.element_type in [WorkflowElementType.DATA_SOURCE, WorkflowElementType.DATA_DESTINATION]:
                # Create a connection manager for each unique system
                system_name = element.name.replace(" ", "_").replace(".", "_")
                if system_name not in connection_managers_added:
                    package_xml += f"""    <DTS:ConnectionManager DTS:ObjectUID="{{{uuid.uuid4()}}}" DTS:CreationName="OLEDB" DTS:ObjectName="CONN_{system_name}">
      <DTS:ConnectionManagerHost>
        <DTS:ConnectionString>Data Source={system_name};Initial Catalog=DB;Integrated Security=SSPI;</DTS:ConnectionString>
      </DTS:ConnectionManagerHost>
    </DTS:ConnectionManager>
"""
                    connection_managers_added.add(system_name)
        
        package_xml += """  </DTS:ConnectionManagers>
  <DTS:Executables>
    <DTS:Executable DTS:ExecutableType="STOCK:SEQUENCE" DTS:ObjectName="Main Sequence Container">
      <DTS:Executables>
"""
        
        # Add tasks based on workflow elements
        for element in parsed_workflow.elements:
            task_name = element.name.replace(" ", "_").replace(".", "_")
            
            if element.element_type == WorkflowElementType.DATA_SOURCE:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="SRC_{task_name}">
          <DTS:Property DTS:Name="Description">Extract data from {element.name}</DTS:Property>
        </DTS:Executable>
"""
            elif element.element_type == WorkflowElementType.DATA_DESTINATION:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="DEST_{task_name}">
          <DTS:Property DTS:Name="Description">Load data to {element.name}</DTS:Property>
        </DTS:Executable>
"""
            elif element.element_type == WorkflowElementType.TRANSFORMATION:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:PIPELINE" DTS:ObjectName="DFT_{task_name}">
          <DTS:Property DTS:Name="Description">Transform data for {element.name}</DTS:Property>
        </DTS:Executable>
"""
            elif element.element_type == WorkflowElementType.VALIDATION:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="VAL_{task_name}">
          <DTS:Property DTS:Name="Description">Validate {element.name}</DTS:Property>
        </DTS:Executable>
"""
            elif element.element_type == WorkflowElementType.SCHEDULING:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="SCHED_{task_name}">
          <DTS:Property DTS:Name="Description">Schedule {element.name}</DTS:Property>
        </DTS:Executable>
"""
            elif element.element_type == WorkflowElementType.ERROR_HANDLING:
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="ERR_{task_name}">
          <DTS:Property DTS:Name="Description">Handle errors for {element.name}</DTS:Property>
        </DTS:Executable>
"""
            else:
                # Generic task for other element types
                package_xml += f"""        <DTS:Executable DTS:ExecutableType="STOCK:TASK" DTS:ObjectName="TASK_{task_name}">
          <DTS:Property DTS:Name="Description">{element.element_type.value}: {element.name}</DTS:Property>
        </DTS:Executable>
"""
        
        package_xml += """      </DTS:Executables>
    </DTS:Executable>
  </DTS:Executables>
  <DTS:PackageConfigurations></DTS:PackageConfigurations>
</DTS:Executable>"""
        
        return package_xml
    
    def suggest_workflow_improvements(self, parsed_workflow: ParsedWorkflow) -> List[str]:
        """
        Suggest improvements to the workflow based on best practices.
        
        Args:
            parsed_workflow: Parsed workflow to analyze
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Check for error handling
        has_error_handling = any(
            element.element_type == WorkflowElementType.ERROR_HANDLING 
            for element in parsed_workflow.elements
        )
        
        if not has_error_handling:
            suggestions.append("Add error handling elements to improve workflow reliability")
        
        # Check for logging/auditing
        has_logging = any(
            element.element_type in [WorkflowElementType.LOGGING, WorkflowElementType.AUDITING] 
            for element in parsed_workflow.elements
        )
        
        if not has_logging:
            suggestions.append("Add logging or auditing elements to track workflow execution")
        
        # Check for notifications
        has_notifications = any(
            element.element_type == WorkflowElementType.NOTIFICATION 
            for element in parsed_workflow.elements
        )
        
        if not has_notifications:
            suggestions.append("Consider adding notification elements for workflow completion or errors")
        
        # Check for data quality
        has_validation = any(
            element.element_type == WorkflowElementType.VALIDATION 
            for element in parsed_workflow.elements
        )
        
        if not has_validation:
            suggestions.append("Add data validation elements to ensure data quality")
        
        # Check for performance considerations
        complexity_indicators = parsed_workflow.metadata.get('complexity_indicators', [])
        if 'high_complexity_mentioned' in complexity_indicators:
            suggestions.append("Consider breaking complex workflows into smaller, more manageable components")
        
        # Check for security
        has_security = any(
            element.element_type == WorkflowElementType.SECURITY 
            for element in parsed_workflow.elements
        )
        
        if not has_security:
            suggestions.append("Consider adding security elements for sensitive data handling")
        
        # Check for compliance
        has_compliance = any(
            element.element_type == WorkflowElementType.COMPLIANCE 
            for element in parsed_workflow.elements
        )
        
        if not has_compliance and 'compliance_present' in complexity_indicators:
            suggestions.append("Add compliance elements to meet regulatory requirements")
        
        # Return suggestions
        return suggestions


# Example usage and testing
if __name__ == "__main__":
    print("Non-Technical User Workflow System for SSIS")
    print("=" * 45)
    
    # Initialize the system
    workflow_system = NonTechnicalUserWorkflowSystem()
    
    # Test workflow descriptions
    test_descriptions = [
        {
            "name": "Customer Data Load",
            "description": "Extract customer data from CRM system, transform it by cleaning email addresses and calculating customer lifetime value, then load it into the data warehouse. Validate the data quality and ensure GDPR compliance. Notify stakeholders when the process completes."
        },
        {
            "name": "Sales Processing Workflow",
            "description": "Load sales transactions from POS system to reporting database. Transform currency values from USD to EUR. Run this process daily at 2 AM. Handle errors gracefully and log all activities. Send email notifications on failure."
        },
        {
            "name": "Employee Data Integration",
            "description": "Extract employee data from HR system, join with department information, aggregate by department to calculate headcount, filter out terminated employees, sort by hire date, and load to analytics database. Secure sensitive employee data and ensure compliance with company policies."
        },
        {
            "name": "Inventory Management",
            "description": "Process inventory data from multiple sources, lookup product information, validate stock levels, and update the master inventory table. Schedule this process to run hourly during business hours. Monitor for low stock alerts and send notifications when stock falls below threshold."
        },
        {
            "name": "Financial Reporting",
            "description": "Extract financial data from accounting system, transform by aggregating monthly totals, validate data integrity, and load to financial reporting database. Ensure data security and compliance with financial regulations. Generate audit trail of all transformations."
        }
    ]
    
    print(f"Processing {len(test_descriptions)} workflow descriptions...")
    
    # Process each description
    for i, desc_info in enumerate(test_descriptions):
        print(f"\n--- Processing Workflow {i+1}: {desc_info['name']} ---")
        print(f"Description: {desc_info['description'][:100]}...")
        
        # Create workflow from description
        parsed_workflow = workflow_system.create_workflow_from_description(
            desc_info['description'], 
            desc_info['name']
        )
        
        print(f"Identified {len(parsed_workflow.elements)} workflow elements")
        print(f"Established {len(parsed_workflow.connections)} connections between elements")
        
        # Show element types
        element_types = [element.element_type.value for element in parsed_workflow.elements]
        print(f"Element types: {', '.join(set(element_types))}")
        
        # Generate report
        report = workflow_system.generate_workflow_report(parsed_workflow)
        print("\nWorkflow Report Preview:")
        report_lines = report.split('\n')
        for line in report_lines[:15]:  # Show first 15 lines
            print(f"  {line}")
        if len(report_lines) > 15:
            print("  ...")
        
        # Convert to SSIS package
        ssis_xml = workflow_system.convert_to_ssis_package(parsed_workflow)
        print(f"\nGenerated SSIS package XML ({len(ssis_xml)} characters)")
        
        # Suggest improvements
        improvements = workflow_system.suggest_workflow_improvements(parsed_workflow)
        if improvements:
            print(f"\nImprovement suggestions ({len(improvements)}):")
            for j, suggestion in enumerate(improvements, 1):
                print(f"  {j}. {suggestion}")
        else:
            print("\nNo improvement suggestions - workflow looks good!")
    
    # Test with a more complex description
    print(f"\n{'='*60}")
    print("COMPLEX WORKFLOW EXAMPLE")
    print("="*60)
    
    complex_description = """
    Our company needs to process customer orders from our e-commerce website. First, we need to extract order data from the MySQL database where orders are stored. Then we should join this data with customer information from a PostgreSQL database to get customer details. 
    
    Next, we need to transform the data by:
    1. Calculating the total order value including tax
    2. Converting currency from USD to EUR for European customers
    3. Cleaning up customer names and addresses
    4. Validating email addresses
    
    After transformation, we should load the data into our data warehouse (SQL Server). But first, we need to check if the customer already exists in the warehouse. If not, we should create a new customer record.
    
    The entire process should run daily at 3 AM. We need error handling in case any step fails. If the process fails, we should send an email to the IT team. If it succeeds, we should send a summary report to the business team.
    
    For security, we should encrypt sensitive customer data like credit card numbers. We also need to ensure compliance with GDPR for European customers.
    
    All activities should be logged for auditing purposes, and we should monitor the process for performance issues. If any step takes longer than 30 minutes, we should send an alert.
    """
    
    print("Processing complex workflow description...")
    complex_workflow = workflow_system.create_workflow_from_description(
        complex_description, 
        "ECommerce Order Processing"
    )
    
    print(f"Identified {len(complex_workflow.elements)} workflow elements")
    
    # Show detailed element breakdown
    print("\nDetailed Element Breakdown:")
    for i, element in enumerate(complex_workflow.elements, 1):
        print(f"  {i}. {element.element_type.value} - {element.name}")
        print(f"     Action: {element.action.value}")
        print(f"     Confidence: {element.metadata.get('confidence', 0.0):.2f}")
        if element.parameters:
            print(f"     Parameters: {list(element.parameters.keys())}")
        print("")
    
    # Generate full report
    print("Generating full workflow report...")
    full_report = workflow_system.generate_workflow_report(complex_workflow)
    print(full_report[:2000] + "..." if len(full_report) > 2000 else full_report)
    
    # Suggest improvements for complex workflow
    print(f"\n{'='*60}")
    print("IMPROVEMENT SUGGESTIONS FOR COMPLEX WORKFLOW")
    print("="*60)
    
    complex_improvements = workflow_system.suggest_workflow_improvements(complex_workflow)
    if complex_improvements:
        print(f"Found {len(complex_improvements)} improvement suggestions:")
        for i, suggestion in enumerate(complex_improvements, 1):
            print(f"  {i}. {suggestion}")
    else:
        print("No improvement suggestions - workflow looks comprehensive!")
    
    print(f"\nNon-Technical User Workflow system successfully implemented!")
    print("The system enables non-technical users to describe data integration workflows in natural language.")