"""
KI Tool for SSIS Package Generation - Main Entry Point
This script demonstrates all features of the AI-powered SSIS package generation tool.
"""

import sys
import os
import argparse
from pathlib import Path
import json

# Import all our modules
from core_engine import SSISComponentGenerator
from cli_interface import SSISPackageGeneratorCLI
from advanced_nlp_interpreter import AdvancedNLPInterpreter, EnhancedRequirement
from anomaly_detection import AnomalyDetectionSystem
from visual_flow_generation import VisualFlowGenerator
from performance_prediction import PerformancePredictionSystem
from continuous_learning import ContinuousLearningSystem
from multi_language_support import MultiLanguageRequirementProcessor
from intelligent_data_type_detection import IntelligentDataTypeDetector
from predictive_optimization import PredictiveOptimizationSystem
from auto_documentation import DocumentationGenerator
from impact_analysis import ImpactAnalysisSystem
from ssis_templates import TemplateManager
from ssis_documentation_generator import SSISDocumentationGenerator


class KIToolMain:
    """
    Main entry point for the KI Tool for SSIS Package Generation
    This class demonstrates all advanced AI features of the tool
    """
    
    def __init__(self):
        print("Initializing KI Tool for SSIS Package Generation...")
        print("Loading all advanced AI features...")
        
        self.generator = SSISComponentGenerator()
        self.advanced_nlp = AdvancedNLPInterpreter()
        self.anomaly_detector = AnomalyDetectionSystem()
        self.visual_flow_gen = VisualFlowGenerator()
        self.performance_predictor = PerformancePredictionSystem()
        self.learning_system = ContinuousLearningSystem()
        self.multi_language = MultiLanguageRequirementProcessor()
        self.data_type_detector = IntelligentDataTypeDetector()
        self.pred_optimization = PredictiveOptimizationSystem()
        self.auto_doc_gen = DocumentationGenerator()
        self.impact_analyzer = ImpactAnalysisSystem()
        self.template_manager = TemplateManager()
        self.ssis_doc_gen = SSISDocumentationGenerator()
        
        print("All systems loaded successfully!")
        print()
    
    def demonstrate_advanced_nlp(self):
        """Demonstrate advanced NLP with semantic understanding"""
        print("=== ADVANCED NLP INTERPRETER WITH SEMANTIC UNDERSTANDING ===")
        
        # Test requirements with various complexities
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
            enhanced_req = self.advanced_nlp.parse_requirement(req_text)
            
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
            self.advanced_nlp.generate_ssis_components(enhanced_req)
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_anomaly_detection(self):
        """Demonstrate anomaly detection for contradictory requirements"""
        print("=== ANOMALY DETECTION FOR CONTRADICTORY REQUIREMENTS ===")
        
        # Test requirements with various types of anomalies
        test_requirements = [
            "Extract customer data in real-time from ProductionDB to ReportingDB for daily batch processing",
            "Load millions of transaction records with immediate processing requirements",
            "Transform customer data without making any modifications to the data",
            "Process sensitive financial data and make it publicly accessible",
            "Aggregate sales data and keep it as individual records",
            "Extract customer data and delete it from source in the same operation",
            "Process production data with limited test environment resources",
            "Load data without validation to improve performance",
            "Get customer information from source to destination for regular monthly processing"
        ]
        
        for i, req in enumerate(test_requirements):
            print(f"\n--- Requirement {i+1} ---")
            print(f"Input: {req}")
            
            # Analyze the requirement
            result = self.anomaly_detector.analyze_requirement(req)
            
            print(f"Has anomalies: {result.has_anomalies}")
            print(f"Confidence: {result.confidence:.2f}")
            print(f"Anomaly count: {len(result.anomalies)}")
            
            if result.anomalies:
                print("\nDetected anomalies:")
                for j, anomaly in enumerate(result.anomalies):
                    print(f"  {j+1}. {anomaly.issue} (Severity: {anomaly.severity})")
                    print(f"      Resolution: {anomaly.suggested_resolution}")
            else:
                print("  No anomalies detected")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_visual_flow_generation(self):
        """Demonstrate visual flow generation from natural language"""
        print("=== VISUAL FLOW GENERATION FROM NATURAL LANGUAGE ===")
        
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
            visual_flow = self.visual_flow_gen.generate_visual_flow(req)
            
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
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_performance_prediction(self):
        """Demonstrate performance prediction based on data volume"""
        print("=== PERFORMANCE PREDICTION BASED ON DATA VOLUME ===")
        
        # Test requirements with different data volumes and complexities
        test_requirements = [
            "Extract 500,000 customer records from Customer table to Customer_Staging table",
            "Load millions of transaction records with complex aggregations and transformations",
            "Process small dataset of 10,000 records with simple field mappings",
            "Extract large dataset with real-time processing requirements and complex joins",
            "Daily batch processing of substantial sales data with incremental updates",
            "Load massive dataset of documents and BLOBs with metadata extraction"
        ]
        
        hardware_profiles = ['low', 'medium', 'high']
        
        for i, req in enumerate(test_requirements):
            print(f"\n--- Requirement {i+1} ---")
            print(f"Input: {req}")
            
            # Estimate data volume
            volume_estimate = self.performance_predictor.predictor.estimate_data_volume(req)
            print(f"Estimated Volume: {volume_estimate.record_count:,} records")
            print(f"Data Size: {volume_estimate.total_data_size_mb:,.2f} MB")
            print(f"Confidence: {volume_estimate.volume_confidence:.2f}")
            
            # Predict performance for different hardware profiles
            for profile in hardware_profiles:
                prediction = self.performance_predictor.predict_performance(req, profile)
                
                print(f"\n{profile.upper()} Profile Prediction:")
                print(f"  Execution Time: {prediction.estimated_execution_time:,.2f} seconds")
                if prediction.estimated_execution_time > 60:
                    print(f"    ({prediction.estimated_execution_time/60:.2f} minutes)")
                print(f"  CPU: {prediction.cpu_utilization:.1f}%")
                print(f"  Memory: {prediction.memory_usage_mb:,.2f} MB")
                print(f"  Bottlenecks: {len(prediction.bottlenecks)}")
                print(f"  Suggestions: {len(prediction.optimization_suggestions)}")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_multi_language_support(self):
        """Demonstrate multi-language requirement processing"""
        print("=== MULTI-LANGUAGE REQUIREMENT PROCESSING ===")
        
        # Test requirements in different languages
        multi_language_requirements = [
            ("en", "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive"),
            ("de", "Kunden aus ProductionDB.Customer nach ArchiveDB.Customer_Archive extrahieren"),
            ("es", "Extraer Cliente de ProductionDB.Cliente a ArchiveDB.Cliente_Archivo"),
            ("fr", "Extraire Client de ProductionDB.Client à ArchiveDB.Client_Archive"),
            ("it", "Estrarre Cliente da ProductionDB.Cliente a ArchiveDB.Cliente_Archivio")
        ]
        
        for lang, req in multi_language_requirements:
            print(f"\n--- Language: {lang.upper()} ---")
            print(f"Input: {req}")
            
            # Process the requirement using multi-language support
            try:
                # For this demo, just translate to English using a simple mapping
                # In a real implementation, this would use actual translation and NLP
                from multi_language_support import Language
                target_lang = Language.EN if lang == "en" else Language.DE if lang == "de" else Language.ES if lang == "es" else Language.FR if lang == "fr" else Language.IT
                translated = self.multi_language.translate_requirement(req, target_lang)
                print(f"Translated: {translated}")
                
                # Parse the requirement
                enhanced_req = self.advanced_nlp.parse_requirement(translated)
                print(f"Recognized tables: {enhanced_req.source_tables} -> {enhanced_req.destination_tables}")
                print(f"Recognized transformations: {enhanced_req.transformations}")
            except Exception as e:
                print(f"Error processing requirement: {str(e)}")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_intelligent_data_type_detection(self):
        """Demonstrate intelligent data type detection based on content"""
        print("=== INTELLIGENT DATA TYPE DETECTION ===")
        
        column_samples = [
            ("customer_id", ["A123", "B456", "C789"]),
            ("customer_name", ["John Smith", "Jane Doe", "Bob Johnson"]),
            ("customer_email", ["john@example.com", "jane@test.org", "bob@company.net"]),
            ("registration_date", ["2023-01-15", "2023-02-20", "2023-03-10"]),
            ("account_balance", ["123.45", "678.90", "1000.00"]),
            ("is_active", ["true", "false", "true"]),
            ("purchase_amount", ["99.99", "199.50", "299.00"]),
            ("last_login", ["2023-01-15 14:30:00", "2023-01-16 09:15:00", "2023-01-17 16:45:00"])
        ]
        
        for col_name, sample_values in column_samples:
            print(f"\n--- Column: {col_name} ---")
            print(f"Sample values: {sample_values[:3]}")  # Show first 3 samples
            
            # Detect data types
            # The method expects table_name, list of column names, and sample data as a dict
            sample_data = {col_name: sample_values}
            detection_result = self.data_type_detector.detect_data_types('temp_table', [col_name], sample_data)
            
            if detection_result.columns:
                detected_type = detection_result.columns[0].suggested_data_type.value[0]
                confidence = detection_result.columns[0].confidence
                description = detection_result.columns[0].description
                
                print(f"Detected type: {detected_type}")
                print(f"Description: {description}")
                print(f"Confidence: {confidence:.2f}")
            else:
                print("Could not detect data type")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_predictive_optimization(self):
        """Demonstrate predictive optimization suggestions"""
        print("=== PREDICTIVE OPTIMIZATION SUGGESTIONS ===")
        
        # Test requirements for optimization suggestions
        test_requirements = [
            "Extract large customer table with complex filtering",
            "Load millions of sales records with multiple transformations",
            "Simple data transfer with minimal processing"
        ]
        
        for i, req in enumerate(test_requirements):
            print(f"\n--- Requirement {i+1} ---")
            print(f"Input: {req}")
            
            # Generate optimization suggestions
            suggestions = self.pred_optimization.analyze_requirement(req)
            
            print("Predicted optimizations:")
            for j, suggestion in enumerate(suggestions):
                print(f"  {j+1}. {suggestion}")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_auto_documentation(self):
        """Demonstrate auto-documentation generation"""
        print("=== AUTO-DOCUMENTATION GENERATION ===")
        
        # Create a sample SSIS package for documentation
        sample_package = self.generator.generate_package_from_requirement(
            "Extract Customer from ProdDB.Customer to ArchiveDB.Customer_Archive"
        )
        
        print(f"Generated package: {sample_package.package_name}")
        print(f"Components: {len(sample_package.connection_managers)} connections, {len(sample_package.tasks)} tasks, {len(sample_package.data_flows)} data flows")
        
        # Generate documentation
        requirement_text = "Extract Customer from ProdDB.Customer to ArchiveDB.Customer_Archive"
        documentation = self.auto_doc_gen.generate_documentation(
            requirement_text,
            sample_package.generate_xml()
        )
        
        print(f"\nGenerated documentation:")
        print(f"Documentation: {documentation[:200]}...")  # Show first 200 characters
        
        # Save documentation
        with open("sample_package_documentation.md", "w", encoding='utf-8') as f:
            f.write(documentation)
        print(f"\nDocumentation saved to 'sample_package_documentation.md'")
        print(f"\nDocumentation saved to 'sample_package_documentation.md'")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_impact_analysis(self):
        """Demonstrate impact analysis and risk assessment"""
        print("=== IMPACT ANALYSIS AND RISK ASSESSMENT ===")
        
        # Test requirements for impact analysis
        test_requirements = [
            "Extract customer data from ProductionDB.Customer to ArchiveDB.Customer_Archive",
            "Modify existing ETL process for sales data",
            "Create new data warehouse loading process"
        ]
        
        for i, req in enumerate(test_requirements):
            print(f"\n--- Requirement {i+1} ---")
            print(f"Input: {req}")
            
            # Perform impact analysis
            req_risks, impact_result = self.impact_analyzer.analyze_requirement(req)
            
            print(f"Potential impacts: {len(impact_result.potential_impacts)}")
            print(f"Performance considerations: {len(impact_result.performance_considerations)}")
            print(f"Resource requirements: {len(impact_result.resource_requirements)}")
            print(f"Timeline implications: {len(impact_result.timeline_implications)}")
            print(f"Data volume estimates: {len(impact_result.data_volume_estimates)}")
            
            print("Potential impacts:")
            for impact in impact_result.potential_impacts:
                print(f"  - {impact}")
        
        print("\n" + "="*60 + "\n")
    
    def demonstrate_all_features(self):
        """Demonstrate all features of the KI Tool"""
        print("KI Tool for SSIS Package Generation")
        print("=" * 50)
        print("Demonstrating all advanced AI features:\n")
        
        self.demonstrate_advanced_nlp()
        self.demonstrate_anomaly_detection()
        self.demonstrate_visual_flow_generation()
        self.demonstrate_performance_prediction()
        self.demonstrate_multi_language_support()
        self.demonstrate_intelligent_data_type_detection()
        self.demonstrate_predictive_optimization()
        self.demonstrate_auto_documentation()
        self.demonstrate_impact_analysis()
        
        print("\nALL FEATURES DEMONSTRATED SUCCESSFULLY!")
        print("The KI Tool provides comprehensive AI-powered capabilities for generating SSIS packages from natural language requirements.")
    
    def run_cli(self):
        """Run the command-line interface"""
        cli = SSISPackageGeneratorCLI()
        cli.run()
    
    def generate_sample_packages(self):
        """Generate sample packages using various requirements"""
        print("Generating sample SSIS packages from natural language requirements...\n")
        
        # Sample requirements
        sample_requirements = [
            "Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive",
            "Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active",
            "Transfer Product from Source to Target converting prices and filtering for active items"
        ]
        
        for i, req_text in enumerate(sample_requirements):
            print(f"--- Generating Package {i+1} ---")
            print(f"Requirement: {req_text}")
            
            # Generate package
            package = self.generator.generate_package_from_requirement(req_text)
            
            # Save to file
            filename = f"demo_generated_package_{i+1}.dtsx"
            with open(filename, "w", encoding='utf-8') as f:
                f.write(package.generate_xml())
            
            print(f"Package saved as: {filename}")
            print(f"Package name: {package.package_name}")
            print(f"Components: {len(package.connection_managers)} connections, {len(package.tasks)} tasks, {len(package.data_flows)} data flows\n")
        
        print("Sample packages generated successfully!\n")
    
    def interactive_demo(self):
        """Run an interactive demonstration"""
        print("Interactive KI Tool Demo")
        print("=" * 30)
        print("This demo will walk you through the tool's capabilities.\n")
        
        while True:
            print("\nChoose an option:")
            print("1. Generate SSIS package from requirement")
            print("2. Analyze requirement for anomalies")
            print("3. Generate visual flow diagram")
            print("4. Predict performance")
            print("5. Run full feature demonstration")
            print("6. Generate sample packages")
            print("7. Document existing SSIS package")
            print("8. Exit")
            
            choice = input("\nEnter your choice (1-8): ").strip()
            
            if choice == '1':
                req = input("\nEnter your SSIS requirement: ").strip()
                if req:
                    package = self.generator.generate_package_from_requirement(req)
                    filename = f"interactive_package_{len(os.listdir('.'))}.dtsx"
                    with open(filename, "w", encoding='utf-8') as f:
                        f.write(package.generate_xml())
                    print(f"Package generated: {filename}")
            
            elif choice == '2':
                req = input("\nEnter your SSIS requirement: ").strip()
                if req:
                    result = self.anomaly_detector.analyze_requirement(req)
                    print(f"\nAnomaly Detection Result:")
                    print(f"- Has anomalies: {result.has_anomalies}")
                    print(f"- Confidence: {result.confidence:.2f}")
                    if result.anomalies:
                        print("- Issues found:")
                        for anomaly in result.anomalies:
                            print(f"  * {anomaly.issue}")
                            print(f"    Resolution: {anomaly.suggested_resolution}")
                    else:
                        print("- No anomalies detected")
            
            elif choice == '3':
                req = input("\nEnter your SSIS requirement: ").strip()
                if req:
                    visual_flow = self.visual_flow_gen.generate_visual_flow(req)
                    mermaid_code = self.visual_flow_gen.generate_mermaid_notation(visual_flow)
                    print(f"\nMermaid Diagram Code:")
                    print(mermaid_code)
                    
                    # Save to file
                    with open("interactive_flow_diagram.mmd", "w") as f:
                        f.write(mermaid_code)
                    print("Diagram saved to 'interactive_flow_diagram.mmd'")
            
            elif choice == '4':
                req = input("\nEnter your SSIS requirement: ").strip()
                if req:
                    prediction = self.performance_predictor.predict_performance(req)
                    volume_estimate = self.performance_predictor.predictor.estimate_data_volume(req)
                    print(f"\nPerformance Prediction:")
                    print(f"- Estimated Execution Time: {prediction.estimated_execution_time:.2f} seconds")
                    print(f"- CPU Utilization: {prediction.cpu_utilization:.1f}%")
                    print(f"- Memory Usage: {prediction.memory_usage_mb:.2f} MB")
                    print(f"- Data Volume: {volume_estimate.record_count:,} records")
                    print(f"- Confidence: {prediction.confidence:.2f}")
            
            elif choice == '5':
                self.demonstrate_all_features()
            
            elif choice == '6':
                self.generate_sample_packages()
            
            elif choice == '7':
                self.interactive_documentation()
            
            elif choice == '8':
                print("\nThank you for using the KI Tool for SSIS Package Generation!")
                break
            
            else:
                print("Invalid choice. Please enter a number between 1-8.")
    
    def document_existing_package(self, package_path: str, output_path: str = None):
        """Document an existing SSIS package."""
        print(f"Documenting existing SSIS package: {package_path}")
        
        success = self.ssis_doc_gen.document_package(package_path, output_path)
        
        if success:
            print("Package documentation completed successfully!")
        else:
            print("Failed to document the package.")
    
    def interactive_documentation(self):
        """Interactive mode for documenting existing packages."""
        print("\nSSIS Package Documentation")
        print("-" * 30)
        
        while True:
            print("\nOptions:")
            print("1. Document a package")
            print("2. Document all .dtsx files in current directory")
            print("3. Exit documentation mode")
            
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if choice == '1':
                package_path = input("Enter the path to the .dtsx package: ").strip()
                if package_path:
                    output_path = input("Enter output documentation path (or press Enter for default): ").strip()
                    if not output_path:
                        output_path = None
                    self.document_existing_package(package_path, output_path)
            
            elif choice == '2':
                # Find all .dtsx files in current directory
                import os
                dtsx_files = [f for f in os.listdir('.') if f.lower().endswith('.dtsx')]
                
                if not dtsx_files:
                    print("No .dtsx files found in current directory.")
                    continue
                
                print(f"Found {len(dtsx_files)} SSIS package(s) to document:")
                for i, pkg in enumerate(dtsx_files, 1):
                    print(f"  {i}. {pkg}")
                
                confirm = input(f"\nDocument all {len(dtsx_files)} packages? (y/n): ").strip().lower()
                if confirm == 'y':
                    for pkg in dtsx_files:
                        self.document_existing_package(pkg)
                else:
                    print("Operation cancelled.")
            
            elif choice == '3':
                print("Exiting documentation mode.")
                break
            
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="KI Tool for generating SSIS packages from natural language requirements"
    )
    
    parser.add_argument('--demo', action='store_true', help='Run full feature demonstration')
    parser.add_argument('--interactive', action='store_true', help='Run interactive demo')
    parser.add_argument('--cli', action='store_true', help='Run command-line interface')
    parser.add_argument('--generate-samples', action='store_true', help='Generate sample packages')
    parser.add_argument('-r', '--requirement', type=str, help='Generate package from specific requirement')
    
    args = parser.parse_args()
    
    # Initialize the KI Tool
    ki_tool = KIToolMain()
    
    if args.cli:
        # Run CLI interface
        ki_tool.run_cli()
    elif args.interactive:
        # Run interactive demo
        ki_tool.interactive_demo()
    elif args.requirement:
        # Generate single package from requirement
        print(f"Generating SSIS package from requirement: '{args.requirement}'")
        package = ki_tool.generator.generate_package_from_requirement(args.requirement)
        
        # Create a default filename based on the package name
        output_file = f"{package.package_name.replace(' ', '_').replace('.', '_')}.dtsx"
        
        # Save the package
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(package.generate_xml())
        
        print(f"SSIS package generated successfully: {output_file}")
        
        # Show package details
        print(f"Package name: {package.package_name}")
        print(f"Components: {len(package.connection_managers)} connections, {len(package.tasks)} tasks, {len(package.data_flows)} data flows")
    elif args.generate_samples:
        # Generate sample packages
        ki_tool.generate_sample_packages()
    elif args.demo:
        # Run full feature demonstration
        ki_tool.demonstrate_all_features()
    else:
        # Default to interactive mode if no arguments provided
        print("KI Tool for SSIS Package Generation")
        print("=" * 50)
        print("Options:")
        print("  --demo              Run full feature demonstration")
        print("  --interactive       Run interactive demo")
        print("  --cli               Run command-line interface")
        print("  --generate-samples  Generate sample packages")
        print("  -r, --requirement   Generate package from specific requirement")
        print("\nExample: python main_ki_tool.py --requirement \"Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive\"")
        
        ki_tool.interactive_demo()


if __name__ == "__main__":
    main()