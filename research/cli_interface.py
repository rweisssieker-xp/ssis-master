"""
Command-Line Interface for KI Tool for SSIS Package Generation
This module provides a CLI that integrates all components of the SSIS generation tool.
"""

import argparse
import sys
import os
from pathlib import Path
import json

# Import our modules
from unified_core_engine import UnifiedCoreEngine
from core_engine import SSISComponentGenerator
from ssis_templates import TemplateManager
from data_source_integration import DataSourceManager, DataSourceInspector
from validation_mechanisms import SSISValidator, ValidationReporter


class SSISPackageGeneratorCLI:
    """Command-line interface for the SSIS Package Generator"""
    
    def __init__(self):
        self.core_engine = UnifiedCoreEngine()  # Use the unified engine with all features
        self.generator = SSISComponentGenerator()  # Keep the basic generator for comparison
        self.template_manager = TemplateManager()
        self.data_source_manager = DataSourceManager()
        self.validator = SSISValidator()
        self.reporter = ValidationReporter()
    
    def run(self):
        """Main method to run the CLI"""
        parser = argparse.ArgumentParser(
            description="KI Tool for generating SSIS packages from natural language requirements"
        )
        
        # Add argument to choose between basic and advanced generation
        parser.add_argument('--basic', action='store_true', help='Use basic generation without advanced features')
        
        # Define subcommands
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Generate command
        generate_parser = subparsers.add_parser('generate', help='Generate SSIS package from requirements')
        generate_parser.add_argument('requirement', type=str, help='Natural language requirement')
        generate_parser.add_argument('-o', '--output', type=str, help='Output file name')
        generate_parser.add_argument('-v', '--validate', action='store_true', help='Validate generated package')
        generate_parser.add_argument('-l', '--language', type=str, default='en', help='Language of the requirement (default: en)')
        generate_parser.add_argument('--hardware', type=str, default='medium', help='Hardware profile for performance prediction (default: medium)')
        generate_parser.add_argument('--all-features', action='store_true', help='Generate with all advanced features')
        
        # Template command
        template_parser = subparsers.add_parser('template', help='Generate SSIS package from template')
        template_parser.add_argument('template_name', type=str, help='Name of template to use')
        template_parser.add_argument('-p', '--params', type=str, help='JSON string of template parameters')
        template_parser.add_argument('-o', '--output', type=str, help='Output file name')
        template_parser.add_argument('-v', '--validate', action='store_true', help='Validate generated package')
        
        # Validate command
        validate_parser = subparsers.add_parser('validate', help='Validate existing SSIS package')
        validate_parser.add_argument('package_file', type=str, help='Path to package file to validate')
        validate_parser.add_argument('-r', '--report', type=str, help='Output validation report file')
        
        # List templates command
        subparsers.add_parser('list-templates', help='List available templates')
        
        # Document command
        document_parser = subparsers.add_parser('document', help='Generate documentation for existing SSIS package')
        document_parser.add_argument('package_file', type=str, help='Path to SSIS package file (.dtsx) to document')
        document_parser.add_argument('-o', '--output', type=str, help='Output documentation file path')
        
        # Parse arguments
        args = parser.parse_args()
        
        # Handle commands
        if args.command == 'generate':
            self.handle_generate(args)
        elif args.command == 'template':
            self.handle_template(args)
        elif args.command == 'validate':
            self.handle_validate(args)
        elif args.command == 'list-templates':
            self.handle_list_templates(args)
        elif args.command == 'document':
            self.handle_document(args)
        else:
            parser.print_help()
    
    def handle_generate(self, args):
        """Handle the generate command"""
        print(f"Generating SSIS package from requirement: '{args.requirement}'")
        
        try:
            if args.all_features or not args.basic:
                # Use the unified engine with all advanced features
                if args.all_features:
                    result = self.core_engine.generate_package_with_all_features(
                        args.requirement,
                        language=args.language,
                        hardware_profile=args.hardware
                    )
                    package = result['package']
                    
                    # Save all artifacts
                    base_filename = args.output.replace('.dtsx', '') if args.output else f"{package.package_name.replace(' ', '_').replace('.', '_')}_complete"
                    self.core_engine.save_complete_package_artifacts(result, base_filename)
                else:
                    # Use unified engine but just generate the basic package
                    package = self.core_engine.generate_package_from_requirement(
                        args.requirement,
                        language=args.language,
                        hardware_profile=args.hardware
                    )
            else:
                # Use basic generator for comparison
                package = self.generator.generate_package_from_requirement(args.requirement)
            
            # Determine output file name
            if args.output and not args.all_features:
                output_file = args.output
            else:
                # Create a default name based on the package name
                output_file = f"{package.package_name.replace(' ', '_').replace('.', '_')}.dtsx"
            
            # Save the package if we haven't already saved it via all_features
            if not args.all_features:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(package.generate_xml())
                
                print(f"SSIS package generated successfully: {output_file}")
            
            # Validate if requested
            if args.validate:
                output_file = f"{package.package_name.replace(' ', '_').replace('.', '_')}.dtsx" if not args.output else args.output
                if not os.path.exists(output_file):
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(package.generate_xml())
                
                print("Validating generated package...")
                validation_result = self.validator.validate_package_file(output_file)
                
                if validation_result.is_valid:
                    print("Package validation passed!")
                else:
                    print("Package validation failed!")
                    for error in validation_result.errors:
                        print(f"  - {error}")
                
                # Generate validation report
                report_file = output_file.replace('.dtsx', '_validation_report.txt')
                self.reporter.save_report(validation_result, report_file, package.package_name)
                print(f"Validation report saved to: {report_file}")
        
        except Exception as e:
            print(f"Error generating package: {str(e)}")
            sys.exit(1)
    
    def handle_template(self, args):
        """Handle the template command"""
        print(f"Generating SSIS package from template: '{args.template_name}'")
        
        try:
            # Parse parameters
            params = {}
            if args.params:
                try:
                    params = json.loads(args.params)
                except json.JSONDecodeError:
                    print("Error: Invalid JSON format for parameters")
                    sys.exit(1)
            
            # Generate the package from template
            package = self.template_manager.generate_from_template(args.template_name, **params)
            
            # Determine output file name
            if args.output:
                output_file = args.output
            else:
                # Create a default name based on the package name
                output_file = f"{package.package_name.replace(' ', '_').replace('.', '_')}_from_template.dtsx"
            
            # Save the package
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(package.generate_xml())
            
            print(f"SSIS package generated from template: {output_file}")
            
            # Validate if requested
            if args.validate:
                print("Validating generated package...")
                validation_result = self.validator.validate_package_file(output_file)
                
                if validation_result.is_valid:
                    print("Package validation passed!")
                else:
                    print("Package validation failed!")
                    for error in validation_result.errors:
                        print(f"  - {error}")
                
                # Generate validation report
                report_file = output_file.replace('.dtsx', '_validation_report.txt')
                self.reporter.save_report(validation_result, report_file, package.package_name)
                print(f"Validation report saved to: {report_file}")
        
        except Exception as e:
            print(f"Error generating package from template: {str(e)}")
            sys.exit(1)
    
    def handle_validate(self, args):
        """Handle the validate command"""
        print(f"Validating SSIS package: '{args.package_file}'")
        
        try:
            # Validate the package
            result = self.validator.validate_package_file(args.package_file)
            
            # Report results
            report = self.reporter.generate_report(result, args.package_file)
            print(report)
            
            # Save report if requested
            if args.report:
                self.reporter.save_report(result, args.report, args.package_file)
                print(f"Validation report saved to: {args.report}")
            
            # Exit with appropriate code
            if not result.is_valid:
                sys.exit(1)
        
        except Exception as e:
            print(f"Error validating package: {str(e)}")
            sys.exit(1)
    
    def handle_list_templates(self, args):
        """Handle the list-templates command"""
        print("Available SSIS Package Templates:")
        print("-" * 40)
        
        templates = self.template_manager.list_templates()
        for template in templates:
            print(f"- {template}")
    
    def handle_document(self, args):
        """Handle the document command"""
        print(f"Generating documentation for SSIS package: '{args.package_file}'")
        
        try:
            # Initialize documentation generator
            from ssis_documentation_generator import SSISDocumentationGenerator
            doc_gen = SSISDocumentationGenerator()
            
            # Generate documentation
            output_path = args.output
            if not output_path:
                # Create default output path
                base_name = os.path.splitext(os.path.basename(args.package_file))[0]
                output_path = f"{base_name}_documentation.md"
            
            success = doc_gen.document_package(args.package_file, output_path)
            
            if success:
                print(f"Documentation generated successfully: {output_path}")
            else:
                print("Failed to generate documentation.")
                sys.exit(1)
        
        except Exception as e:
            print(f"Error generating documentation: {str(e)}")
            sys.exit(1)


def main():
    """Main entry point"""
    cli = SSISPackageGeneratorCLI()
    cli.run()


if __name__ == "__main__":
    main()