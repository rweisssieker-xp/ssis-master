"""
Multi-Language Support for SSIS Package Generation Requirements
This module enables the system to understand and process requirements in multiple languages.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from collections import defaultdict


class Language(Enum):
    """Supported languages"""
    ENGLISH = "en"
    GERMAN = "de"
    SPANISH = "es"
    FRENCH = "fr"
    ITALIAN = "it"


@dataclass
class TranslationMapping:
    """Mapping between terms in different languages"""
    english_term: str
    german_term: str
    spanish_term: str
    french_term: str
    italian_term: str


@dataclass
class ProcessedRequirement:
    """Represents a requirement after language processing"""
    original_text: str
    detected_language: Language
    translated_to_english: str
    parsed_components: Dict[str, List[str]]
    confidence: float


class LanguageTranslator:
    """
    Translates requirements from various languages to English for processing
    """
    
    def __init__(self):
        # Define translation mappings for common SSIS terms
        self.translation_mappings = [
            # Data operations
            TranslationMapping("extract", "extrahieren", "extraer", "extraire", "estrarre"),
            TranslationMapping("get", "bekommen", "obtener", "obtenir", "ottenere"),
            TranslationMapping("pull", "ziehen", "jalar", "tirer", "tirare"),
            TranslationMapping("read", "lesen", "leer", "lire", "leggere"),
            TranslationMapping("copy", "kopieren", "copiar", "copier", "copiare"),
            TranslationMapping("transfer", "übertragen", "transferir", "transférer", "trasferire"),
            TranslationMapping("move", "verschieben", "mover", "déplacer", "spostare"),
            TranslationMapping("load", "laden", "cargar", "charger", "caricare"),
            TranslationMapping("export", "exportieren", "exportar", "exporter", "esportare"),
            TranslationMapping("import", "importieren", "importar", "importer", "importare"),
            
            # Source/destination terms
            TranslationMapping("from", "von", "de", "de", "da"),
            TranslationMapping("to", "zu", "a", "à", "a"),
            TranslationMapping("source", "quelle", "fuente", "source", "fonte"),
            TranslationMapping("destination", "ziel", "destino", "destination", "destinazione"),
            TranslationMapping("target", "ziel", "destino", "cible", "obiettivo"),
            
            # Data elements
            TranslationMapping("table", "tabelle", "tabla", "table", "tabella"),
            TranslationMapping("view", "ansicht", "vista", "vue", "vista"),
            TranslationMapping("database", "datenbank", "base de datos", "base de données", "database"),
            TranslationMapping("columns", "spalten", "columnas", "colonnes", "colonne"),
            TranslationMapping("fields", "felder", "campos", "champs", "campi"),
            
            # Transformations
            TranslationMapping("transform", "transformieren", "transformar", "transformer", "trasformare"),
            TranslationMapping("convert", "konvertieren", "convertir", "convertir", "convertire"),
            TranslationMapping("change", "ändern", "cambiar", "changer", "cambiare"),
            TranslationMapping("modify", "ändern", "modificar", "modifier", "modificare"),
            TranslationMapping("calculate", "berechnen", "calcular", "calculer", "calcolare"),
            TranslationMapping("compute", "berechnen", "calcular", "calculer", "calcolare"),
            TranslationMapping("aggregate", "aggregieren", "agregar", "agréger", "aggregare"),
            TranslationMapping("join", "verbinden", "unir", "joindre", "unire"),
            TranslationMapping("clean", "bereinigen", "limpiar", "nettoyer", "pulire"),
            TranslationMapping("format", "formatieren", "formatear", "formater", "formattare"),
            
            # Filters and conditions
            TranslationMapping("where", "wo", "donde", "où", "dove"),
            TranslationMapping("with", "mit", "con", "avec", "con"),
            TranslationMapping("only", "nur", "solo", "seulement", "solo"),
            TranslationMapping("filter", "filter", "filtro", "filtre", "filtro"),
            TranslationMapping("condition", "bedingung", "condición", "condition", "condizione"),
            
            # Scheduling
            TranslationMapping("daily", "täglich", "diario", "quotidien", "giornaliero"),
            TranslationMapping("weekly", "wöchentlich", "semanal", "hebdomadaire", "settimanale"),
            TranslationMapping("monthly", "monatlich", "mensual", "mensuel", "mensile"),
            TranslationMapping("hourly", "stündlich", "cada hora", "horaire", "ogni ora"),
        ]
        
        # Create reverse lookup dictionaries for each language
        self.language_dicts = {
            Language.ENGLISH: self._create_language_dict(Language.ENGLISH),
            Language.GERMAN: self._create_language_dict(Language.GERMAN),
            Language.SPANISH: self._create_language_dict(Language.SPANISH),
            Language.FRENCH: self._create_language_dict(Language.FRENCH),
            Language.ITALIAN: self._create_language_dict(Language.ITALIAN),
        }
    
    def _create_language_dict(self, target_lang: Language) -> Dict[str, str]:
        """Create a dictionary for translating from target language to English."""
        lang_dict = {}
        
        for mapping in self.translation_mappings:
            if target_lang == Language.ENGLISH:
                lang_dict[mapping.english_term.lower()] = mapping.english_term
            elif target_lang == Language.GERMAN:
                lang_dict[mapping.german_term.lower()] = mapping.english_term
            elif target_lang == Language.SPANISH:
                lang_dict[mapping.spanish_term.lower()] = mapping.english_term
            elif target_lang == Language.FRENCH:
                lang_dict[mapping.french_term.lower()] = mapping.english_term
            elif target_lang == Language.ITALIAN:
                lang_dict[mapping.italian_term.lower()] = mapping.english_term
        
        return lang_dict
    
    def detect_language(self, text: str) -> Language:
        """
        Detect the language of a given text based on common words.
        
        Args:
            text: Input text
            
        Returns:
            Detected language
        """
        text_lower = text.lower()
        
        # Language-specific word counters
        scores = {
            Language.ENGLISH: 0,
            Language.GERMAN: 0,
            Language.SPANISH: 0,
            Language.FRENCH: 0,
            Language.ITALIAN: 0
        }
        
        # English indicators
        english_indicators = ['the', 'and', 'or', 'from', 'to', 'for', 'with', 'by', 'in', 'on', 'at', 'of', 'a', 'an']
        for word in english_indicators:
            scores[Language.ENGLISH] += text_lower.count(f" {word} ") + text_lower.count(f" {word},") + text_lower.count(f"{word} ")
        
        # German indicators
        german_indicators = ['der', 'die', 'und', 'oder', 'von', 'zu', 'mit', 'für', 'in', 'auf', 'an', 'ist', 'sind', 'ein', 'eine', 'des']
        for word in german_indicators:
            scores[Language.GERMAN] += text_lower.count(f" {word} ") + text_lower.count(f" {word},") + text_lower.count(f"{word} ")
        
        # Spanish indicators
        spanish_indicators = ['el', 'la', 'y', 'o', 'de', 'a', 'con', 'para', 'en', 'un', 'una', 'es', 'son', 'del', 'al']
        for word in spanish_indicators:
            scores[Language.SPANISH] += text_lower.count(f" {word} ") + text_lower.count(f" {word},") + text_lower.count(f"{word} ")
        
        # French indicators
        french_indicators = ['le', 'la', 'les', 'et', 'ou', 'de', 'à', 'avec', 'pour', 'en', 'un', 'une', 'est', 'dans', 'sur']
        for word in french_indicators:
            scores[Language.FRENCH] += text_lower.count(f" {word} ") + text_lower.count(f" {word},") + text_lower.count(f"{word} ")
        
        # Italian indicators
        italian_indicators = ['il', 'la', 'e', 'o', 'di', 'a', 'con', 'per', 'in', 'un', 'una', 'è', 'sono', 'del', 'al']
        for word in italian_indicators:
            scores[Language.ITALIAN] += text_lower.count(f" {word} ") + text_lower.count(f" {word},") + text_lower.count(f"{word} ")
        
        # Return the language with the highest score
        return max(scores, key=scores.get) if max(scores.values()) > 0 else Language.ENGLISH
    
    def translate_to_english(self, text: str, detected_lang: Language) -> str:
        """
        Translate text from detected language to English.
        
        Args:
            text: Input text in detected language
            detected_lang: Language that was detected
            
        Returns:
            Translated text in English
        """
        if detected_lang == Language.ENGLISH:
            # If already English, just normalize
            return self._normalize_english_text(text)
        
        # Create a copy of the text to translate
        translated_text = text.lower()
        
        # Get the dictionary for translating from the detected language to English 
        lang_dict = self.language_dicts[detected_lang]
        
        # Replace words in the text with their English equivalents
        for foreign_word, english_word in sorted(lang_dict.items(), key=lambda x: len(x[0]), reverse=True):
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(foreign_word) + r'\b'
            translated_text = re.sub(pattern, english_word, translated_text, flags=re.IGNORECASE)
        
        # Capitalize appropriately
        return self._normalize_english_text(translated_text)
    
    def _normalize_english_text(self, text: str) -> str:
        """
        Normalize English text for processing.
        
        Args:
            text: English text to normalize
            
        Returns:
            Normalized text
        """
        # Standardize spacing
        normalized = re.sub(r'\s+', ' ', text)
        # Remove extra punctuation
        normalized = re.sub(r'[.]+', '.', normalized)
        # Clean up whitespace
        normalized = normalized.strip()
        return normalized


class MultiLanguageRequirementProcessor:
    """
    Main processor that handles multi-language requirements
    """
    
    def __init__(self):
        self.translator = LanguageTranslator()
        
        # Import the advanced NLP interpreter from previous modules
        # Since we can't import from other files in this context, we'll implement 
        # a simplified version that uses the translation
        pass
    
    def process_requirement(self, text: str) -> ProcessedRequirement:
        """
        Process a requirement in any supported language.
        
        Args:
            text: Requirement text in any supported language
            
        Returns:
            ProcessedRequirement object with the results
        """
        # Detect the language
        detected_language = self.translator.detect_language(text)
        
        # Translate to English for processing
        translated_text = self.translator.translate_to_english(text, detected_language)
        
        # Parse components from the translated text
        # This is a simplified parsing - in a real implementation, this would be more sophisticated
        parsed_components = self._parse_translated_components(translated_text)
        
        # Calculate confidence based on translation quality
        confidence = self._calculate_translation_confidence(text, translated_text, detected_language)
        
        return ProcessedRequirement(
            original_text=text,
            detected_language=detected_language,
            translated_to_english=translated_text,
            parsed_components=parsed_components,
            confidence=confidence
        )
    
    def _parse_translated_components(self, translated_text: str) -> Dict[str, List[str]]:
        """
        Parse components from the translated English text.
        """
        components = {
            'sources': [],
            'destinations': [],
            'tables': [],
            'transformations': [],
            'filters': []
        }
        
        text_lower = translated_text.lower()
        
        # Extract table names
        table_matches = re.findall(r'(?:from|to) ([a-zA-Z_][a-zA-Z0-9_.]*)', text_lower)
        for match in table_matches:
            if match not in components['tables']:
                components['tables'].append(match)
        
        # Extract sources and destinations
        source_matches = re.findall(r'from ([a-zA-Z_][a-zA-Z0-9_.]*)', text_lower)
        dest_matches = re.findall(r'to ([a-zA-Z_][a-zA-Z0-9_.]*)', text_lower)
        
        for match in source_matches:
            if match not in components['sources']:
                components['sources'].append(match)
        
        for match in dest_matches:
            if match not in components['destinations']:
                components['destinations'].append(match)
        
        # Extract transformations
        transform_keywords = ['transform', 'convert', 'change', 'modify', 'calculate', 'aggregate', 'join', 'clean', 'format']
        for keyword in transform_keywords:
            if keyword in text_lower:
                components['transformations'].append(keyword)
        
        # Extract filters
        filter_matches = re.findall(r'where ([a-zA-Z0-9_=<>!\s]+?)(?: and | or |\.|$)', text_lower)
        components['filters'] = filter_matches
        
        return components
    
    def _calculate_translation_confidence(self, original_text: str, translated_text: str, language: Language) -> float:
        """
        Calculate confidence in the translation.
        
        Args:
            original_text: Original text in detected language
            translated_text: Translated text in English
            language: Detected language
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        # Calculate based on how much of the original text was translated
        original_words = set(original_text.lower().split())
        translated_words = set(translated_text.lower().split())
        
        # Words that are the same in both languages (e.g., database names, technical terms)
        common_words = original_words.intersection(translated_words)
        
        # Words that were translated
        translated_terms = set()
        lang_dict = self.translator.language_dicts[language]
        for word in original_words:
            if word in lang_dict:
                translated_terms.add(word)
        
        # If all words were translated, confidence is high
        if len(translated_terms) == len(original_words.difference(common_words)):
            return 0.9
        elif len(translated_terms) > len(original_words.difference(common_words)) / 2:
            return 0.7
        else:
            return 0.5
    
    def translate_requirement(self, text: str, target_language: Language) -> str:
        """
        Translate a requirement to a specific language.
        
        Args:
            text: English requirement text
            target_language: Target language for translation
            
        Returns:
            Translated text in the target language
        """
        translated_text = text.lower()
        
        # Create reverse mapping from English to target language
        reverse_mapping = {}
        for mapping in self.translator.translation_mappings:
            if target_language == Language.ENGLISH:
                reverse_mapping[mapping.english_term.lower()] = mapping.english_term
            elif target_language == Language.GERMAN:
                reverse_mapping[mapping.english_term.lower()] = mapping.german_term
            elif target_language == Language.SPANISH:
                reverse_mapping[mapping.english_term.lower()] = mapping.spanish_term
            elif target_language == Language.FRENCH:
                reverse_mapping[mapping.english_term.lower()] = mapping.french_term
            elif target_language == Language.ITALIAN:
                reverse_mapping[mapping.english_term.lower()] = mapping.italian_term
        
        # Replace English terms with target language terms
        for english_term, target_term in sorted(reverse_mapping.items(), key=lambda x: len(x[0]), reverse=True):
            pattern = r'\b' + re.escape(english_term) + r'\b'
            translated_text = re.sub(pattern, target_term, translated_text, flags=re.IGNORECASE)
        
        return translated_text


# Example usage and testing
if __name__ == "__main__":
    print("Multi-Language Support for SSIS Package Generation")
    print("=" * 52)
    
    # Initialize the multi-language processor
    ml_processor = MultiLanguageRequirementProcessor()
    
    # Test requirements in different languages
    test_requirements = [
        "Extract customer data from Customer table to Customer_Staging table",
        "Extrahieren Sie Kundendaten aus der Kundentabelle in die Kundentabelle",  # German
        "Extraer datos de clientes de la tabla Customer a la tabla Customer_Staging",  # Spanish
        "Extraire les données clients de la table Customer vers la table Customer_Staging",  # French
        "Estrarre i dati dei clienti dalla tabella Customer alla tabella Customer_Staging",  # Italian
    ]
    
    for i, req in enumerate(test_requirements):
        print(f"\n--- Requirement {i+1} ---")
        print(f"Input: {req}")
        
        # Process the requirement
        processed = ml_processor.process_requirement(req)
        
        print(f"Detected Language: {processed.detected_language.value}")
        print(f"Translated to English: {processed.translated_to_english}")
        print(f"Confidence: {processed.confidence:.2f}")
        
        # Show parsed components
        print("Parsed Components:")
        for comp_type, components in processed.parsed_components.items():
            if components:
                print(f"  {comp_type}: {', '.join(components)}")
    
    # Test translation between languages
    print(f"\n{'='*55}")
    print("TRANSLATION BETWEEN LANGUAGES EXAMPLE")
    print("="*55)
    
    english_req = "Extract customer data from Customer table to Customer_Staging table"
    print(f"Original (English): {english_req}")
    
    for lang in [Language.GERMAN, Language.SPANISH, Language.FRENCH, Language.ITALIAN]:
        translated = ml_processor.translate_requirement(english_req, lang)
        detected = ml_processor.process_requirement(translated)
        print(f"{lang.value.upper()}: {translated}")
        print(f"  Re-detected as: {detected.detected_language.value}")
        print(f"  Re-translated to English: {detected.translated_to_english}")
    
    print(f"\nMulti-Language Support system successfully implemented!")
    print("The system can detect and process requirements in multiple languages.")