"""
GUI Interface for KI Tool for SSIS Package Generation
This module provides a graphical user interface for the SSIS package generation tool.
"""

import sys
import os
from pathlib import Path

# Try to import PyQt5, fall back to PySide2 if not available
try:
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                QHBoxLayout, QTextEdit, QPushButton, QLabel, 
                                QFileDialog, QMessageBox, QTabWidget, QFormLayout,
                                QLineEdit, QGroupBox, QCheckBox, QComboBox, QProgressBar,
                                QMenuBar, QMenu, QAction, QStatusBar, QSplitter, QFrame,
                                QToolButton, QStyle, QTabBar)
    from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
    from PyQt5.QtGui import QFont, QPalette, QColor, QIcon, QPixmap
    PYQT5_AVAILABLE = True
except ImportError:
    try:
        from PySide2.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                                      QHBoxLayout, QTextEdit, QPushButton, QLabel, 
                                      QFileDialog, QMessageBox, QTabWidget, QFormLayout,
                                      QLineEdit, QGroupBox, QCheckBox, QComboBox, QProgressBar,
                                      QMenuBar, QMenu, QAction, QStatusBar, QSplitter, QFrame,
                                      QToolButton, QStyle)
        from PySide2.QtCore import Qt, QThread, Signal as pyqtSignal, QSize
        from PySide2.QtGui import QFont, QPalette, QColor, QIcon, QPixmap
        PYQT5_AVAILABLE = False
    except ImportError:
        print("Neither PyQt5 nor PySide2 is available. Please install one of them.")
        sys.exit(1)

# Import our modules
from unified_core_engine import UnifiedCoreEngine
from core_engine import SSISComponentGenerator
from ssis_templates import TemplateManager
from data_source_integration import DataSourceManager
from validation_mechanisms import SSISValidator, ValidationReporter


class SSISPackageGenerationWorker(QThread):
    """
    Worker thread for generating SSIS packages to prevent GUI freezing
    """
    progress = pyqtSignal(str)
    finished = pyqtSignal(object, str)  # result, error
    
    def __init__(self, engine, requirement, language='en', hardware_profile='medium'):
        super().__init__()
        self.engine = engine
        self.requirement = requirement
        self.language = language
        self.hardware_profile = hardware_profile
    
    def run(self):
        try:
            self.progress.emit("Initializing engine...")
            result = self.engine.generate_package_with_all_features(
                self.requirement, 
                language=self.language, 
                hardware_profile=self.hardware_profile,
                include_visual_flow=True,
                include_performance=True,
                include_documentation=True
            )
            self.finished.emit(result, "")
        except Exception as e:
            self.finished.emit(None, str(e))


class SSISPackageGeneratorGUI(QMainWindow):
    """Main GUI window for the SSIS Package Generator"""
    
    def __init__(self):
        super().__init__()
        self.engine = UnifiedCoreEngine()  # Use the unified engine with all features
        self.generator = SSISComponentGenerator()  # Keep the basic generator for comparison
        self.template_manager = TemplateManager()
        self.data_source_manager = DataSourceManager()
        self.validator = SSISValidator()
        self.reporter = ValidationReporter()
        
        # Set application style
        self.setup_style()
        
        self.init_ui()
    
    def setup_style(self):
        """Configure the application's visual style"""
        # Set a modern palette
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(240, 240, 240))
        palette.setColor(QPalette.WindowText, QColor(0, 0, 0))
        palette.setColor(QPalette.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.AlternateBase, QColor(247, 247, 247))
        palette.setColor(QPalette.ToolTipBase, QColor(0, 0, 0))
        palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.Text, QColor(0, 0, 0))
        palette.setColor(QPalette.Button, QColor(240, 240, 240))
        palette.setColor(QPalette.ButtonText, QColor(0, 0, 0))
        palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
        palette.setColor(QPalette.Highlight, QColor(51, 153, 255))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        self.setPalette(palette)
        
        # Set application font
        font = QFont("Segoe UI", 9)
        QApplication.setFont(font)
        
        # Apply stylesheet for modern look
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QTabWidget::pane {
                border: 1px solid #d0d0d0;
                background-color: #ffffff;
            }
            QTabBar::tab {
                background: #e0e0e0;
                border: 1px solid #d0d0d0;
                border-bottom-color: #d0d0d0;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                min-width: 80px;
                padding: 6px;
            }
            QTabBar::tab:selected, QTabBar::tab:hover {
                background: #ffffff;
                border-bottom-color: #ffffff;
            }
            QTabBar::tab:selected {
                font-weight: bold;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #d0d0d0;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #3399ff;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                text-decoration: none;
                font-size: 10pt;
                margin: 4px 2px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #0077ff;
            }
            QPushButton:pressed {
                background-color: #0055cc;
            }
            QTextEdit {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 4px;
            }
            QLineEdit {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 4px;
            }
            QComboBox {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                padding: 4px;
            }
            QProgressBar {
                border: 1px solid #d0d0d0;
                border-radius: 4px;
                text-align: center;
                font-size: 9pt;
            }
            QProgressBar::chunk {
                background-color: #3399ff;
                width: 20px;
            }
            QMenuBar {
                background-color: #333333;
                color: white;
                spacing: 3px;
            }
            QMenuBar::item {
                background: transparent;
                padding: 5px 10px;
                color: white;
            }
            QMenuBar::item:selected {
                background: #555555;
            }
            QMenuBar::item:pressed {
                background: #777777;
            }
            QStatusBar {
                background-color: #333333;
                color: white;
            }
        """)
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("KI Tool for SSIS Package Generation - Advanced Edition")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(1000, 700)
        
        # Create menubar
        self.create_menubar()
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Create header
        header_layout = QHBoxLayout()
        title_label = QLabel("KI Tool for SSIS Package Generation")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #333333; padding: 10px;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Add header to main layout
        main_layout.addLayout(header_layout)
        
        # Create tabs
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        main_layout.addWidget(self.tabs)
        
        # Add additional tabs after the main ones
        self.create_generation_tab()
        self.create_template_tab()
        self.create_validation_tab()
        self.create_documentation_tab()
        self.create_visualization_tab()
        self.create_history_tab()
        self.create_settings_tab()
        
        # Create status bar
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready")
    
    def create_visualization_tab(self):
        """Create the package visualization tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Visualization options
        options_group = QGroupBox("Visualization Options")
        options_layout = QHBoxLayout(options_group)
        
        self.vis_format_combo = QComboBox()
        self.vis_format_combo.addItems(["Mermaid", "DOT", "Visual Studio Style"])
        options_layout.addWidget(QLabel("Format:"))
        options_layout.addWidget(self.vis_format_combo)
        
        refresh_button = QPushButton("Refresh Visualization")
        refresh_button.clicked.connect(self.refresh_visualization)
        options_layout.addWidget(refresh_button)
        
        options_layout.addStretch()
        
        # Visualization area
        vis_group = QGroupBox("Package Visualization")
        vis_layout = QVBoxLayout(vis_group)
        
        self.visualization_area = QTextEdit()
        self.visualization_area.setReadOnly(True)
        self.visualization_area.setPlaceholderText("Visualization will appear here after generating a package...")
        
        # Add example visualization
        example_viz = """graph TD
    A[Start] --> B{Data Source}
    B --> C[Extract Data]
    C --> D[Transform Data]
    D --> E[Load Data]
    E --> F[End]
    
    style A fill:#e1f5fe
    style F fill:#e8f5e8
    style B fill:#fff3e0
    """
        
        self.visualization_area.setPlainText(example_viz)
        vis_layout.addWidget(self.visualization_area)
        
        # Add to layout
        layout.addWidget(options_group)
        layout.addWidget(vis_group)
        
        self.tabs.addTab(tab, "Package Visualization")
    
    def create_history_tab(self):
        """Create the history/log panel"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Controls for history
        controls_layout = QHBoxLayout()
        
        clear_history_btn = QPushButton("Clear History")
        clear_history_btn.clicked.connect(self.clear_history)
        controls_layout.addWidget(clear_history_btn)
        
        export_history_btn = QPushButton("Export History")
        export_history_btn.clicked.connect(self.export_history)
        controls_layout.addWidget(export_history_btn)
        
        controls_layout.addStretch()
        
        # History list
        history_group = QGroupBox("Generation History")
        history_layout = QVBoxLayout(history_group)
        
        self.history_list = QTextEdit()
        self.history_list.setReadOnly(True)
        self.history_list.setPlaceholderText("Package generation history will appear here...")
        
        # Add example history
        example_history = """[2023-10-30 10:30:15] Generated: PKG_Customer_Extract_From_Customer_To_Customer_Archive
[2023-10-30 10:45:22] Generated: PKG_Orders_Daily_Load_From_Orders_To_OrdersHistory
[2023-10-30 11:02:17] Validation: my_package.dtsx - PASSED
[2023-10-30 11:15:33] Documentation: Generated for package Orders_Load
[2023-10-30 11:30:45] Generated: PKG_Product_Transfer_From_Source_To_Target
"""
        
        self.history_list.setPlainText(example_history)
        history_layout.addWidget(self.history_list)
        
        # Add to layout
        layout.addLayout(controls_layout)
        layout.addWidget(history_group)
        
        self.tabs.addTab(tab, "History")
    
    def refresh_visualization(self):
        """Refresh the visualization based on current settings"""
        current_format = self.vis_format_combo.currentText()
        self.status_bar.showMessage(f"Showing visualization in {current_format} format")
        
        # In a real implementation, this would update based on the current package
        if current_format == "Mermaid":
            example_viz = """graph TD
    A[Start] --> B{Data Source}
    B --> C[Extract Data]
    C --> D[Transform Data]
    D --> E[Load Data]
    E --> F[End]
    
    style A fill:#e1f5fe
    style F fill:#e8f5e8
    """
        elif current_format == "DOT":
            example_viz = """digraph G {
    rankdir=TB;
    node [shape=box, style=rounded, fontname=Arial, fontsize=10];
    edge [fontname=Arial, fontsize=8];
    
    Start [label="Start", fillcolor="#e1f5fe", style="rounded,filled"];
    DataSource [label="Data Source", fillcolor="#fff3e0", style="rounded,filled"];
    Extract [label="Extract Data", fillcolor="#e0f2f1", style="rounded,filled"];
    Transform [label="Transform Data", fillcolor="#e0f2f1", style="rounded,filled"];
    Load [label="Load Data", fillcolor="#e0f2f1", style="rounded,filled"];
    End [label="End", fillcolor="#e8f5e8", style="rounded,filled"];
    
    Start -> DataSource;
    DataSource -> Extract;
    Extract -> Transform;
    Transform -> Load;
    Load -> End;
}"""
        else:  # Visual Studio Style
            example_viz = "Visual Studio style visualization would appear here.\nThis would be a more detailed flowchart representation."
        
        self.visualization_area.setPlainText(example_viz)
    
    def clear_history(self):
        """Clear the history log"""
        self.history_list.clear()
        self.status_bar.showMessage("History cleared")
    
    def export_history(self):
        """Export history to a file"""
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(
            self, 
            "Save History Log", 
            "", 
            "Text Files (*.txt);;All Files (*)", 
            options=options
        )
        
        if file_name:
            with open(file_name, 'w') as f:
                f.write(self.history_list.toPlainText())
            self.status_bar.showMessage(f"History exported to {file_name}")
    
    def create_menubar(self):
        """Create the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        new_action = QAction('New', self)
        new_action.setShortcut('Ctrl+N')
        new_action.setStatusTip('Create a new requirement')
        file_menu.addAction(new_action)
        
        open_action = QAction('Open', self)
        open_action.setShortcut('Ctrl+O')
        open_action.setStatusTip('Open an existing package')
        file_menu.addAction(open_action)
        
        save_action = QAction('Save', self)
        save_action.setShortcut('Ctrl+S')
        save_action.setStatusTip('Save the current package')
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.setStatusTip('Exit application')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu('Tools')
        
        validate_action = QAction('Validate Package', self)
        validate_action.setStatusTip('Validate an SSIS package')
        tools_menu.addAction(validate_action)
        
        generate_docs_action = QAction('Generate Documentation', self)
        generate_docs_action.setStatusTip('Generate documentation for a package')
        tools_menu.addAction(generate_docs_action)
        
        visualize_action = QAction('Visualize Package', self)
        visualize_action.setStatusTip('Visualize the package flow')
        tools_menu.addAction(visualize_action)
        
        # Help menu
        help_menu = menubar.addMenu('Help')
        
        about_action = QAction('About', self)
        about_action.setStatusTip('About this application')
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def show_about(self):
        """Show the about dialog"""
        QMessageBox.about(
            self,
            "About KI Tool for SSIS Package Generation",
            "<h3>KI Tool for SSIS Package Generation v1.0</h3>"
            "<p>This tool allows you to generate SSIS packages from natural language requirements.</p>"
            "<p>Features include:</p>"
            "<ul>"
            "<li>Natural Language Processing for requirement interpretation</li>"
            "<li>Anomaly detection for contradictory requirements</li>"
            "<li>Performance prediction based on data volume</li>"
            "<li>Auto-documentation generation</li>"
            "<li>Visual flow diagram generation</li>"
            "<li>Multi-language support</li>"
            "<li>Package visualization</li>"
            "<li>Generation history tracking</li>"
            "</ul>"
        )
    
    def create_generation_tab(self):
        """Create the main SSIS generation tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Requirement input section
        input_group = QGroupBox("SSIS Requirement")
        input_layout = QVBoxLayout(input_group)
        
        self.requirement_input = QTextEdit()
        self.requirement_input.setPlaceholderText("Enter your SSIS requirement in natural language (e.g., 'Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive')")
        self.requirement_input.setToolTip("Enter your SSIS requirement in plain English. Examples:\n- 'Extract Customer from ProductionDB.Customer to ArchiveDB.Customer_Archive'\n- 'Daily extract from Orders to OrdersHistory with ID, Name, Amount columns where status is active'")
        input_layout.addWidget(QLabel("Requirement:"))
        input_layout.addWidget(self.requirement_input)
        
        # Options section
        options_group = QGroupBox("Options")
        options_layout = QFormLayout(options_group)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["en", "de", "es", "fr", "it"])
        self.language_combo.setCurrentText("en")
        self.language_combo.setToolTip("Select the language of your requirement text")
        options_layout.addRow("Language:", self.language_combo)
        
        self.hardware_combo = QComboBox()
        self.hardware_combo.addItems(["low", "medium", "high"])
        self.hardware_combo.setCurrentText("medium")
        self.hardware_combo.setToolTip("Select hardware profile for performance prediction")
        options_layout.addRow("Hardware Profile:", self.hardware_combo)
        
        # Feature options
        self.visual_flow_checkbox = QCheckBox("Include Visual Flow")
        self.visual_flow_checkbox.setChecked(True)
        self.visual_flow_checkbox.setToolTip("Generate visual flow diagram (Mermaid/DOT format)")
        options_layout.addRow(self.visual_flow_checkbox)
        
        self.performance_checkbox = QCheckBox("Include Performance Analysis")
        self.performance_checkbox.setChecked(True)
        self.performance_checkbox.setToolTip("Generate performance predictions and bottlenecks analysis")
        options_layout.addRow(self.performance_checkbox)
        
        self.documentation_checkbox = QCheckBox("Include Documentation")
        self.documentation_checkbox.setChecked(True)
        self.documentation_checkbox.setToolTip("Generate comprehensive package documentation")
        options_layout.addRow(self.documentation_checkbox)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.generate_button = QPushButton("Generate SSIS Package")
        self.generate_button.clicked.connect(self.generate_ssis_package)
        self.generate_button.setToolTip("Generate SSIS package from the requirement (Ctrl+G)")
        button_layout.addWidget(self.generate_button)
        
        self.save_button = QPushButton("Save Generated Package")
        self.save_button.clicked.connect(self.save_package)
        self.save_button.setToolTip("Save the generated package to a file (Ctrl+S)")
        button_layout.addWidget(self.save_button)
        
        button_layout.addStretch()
        
        # Progress panel
        self.progress_group = QGroupBox("Progress")
        self.progress_group.setVisible(False)  # Initially hidden
        progress_layout = QVBoxLayout(self.progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        progress_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("Ready")
        progress_layout.addWidget(self.progress_label)
        
        # Results area
        results_group = QGroupBox("Results")
        results_layout = QVBoxLayout(results_group)
        
        self.results_output = QTextEdit()
        self.results_output.setReadOnly(True)
        self.results_output.setToolTip("Generated package information and metadata will appear here")
        results_layout.addWidget(QLabel("Generated Package Information:"))
        results_layout.addWidget(self.results_output)
        
        # Add all to main layout
        layout.addWidget(input_group)
        layout.addWidget(options_group)
        layout.addLayout(button_layout)
        layout.addWidget(self.progress_group)
        layout.addWidget(results_group)
        
        self.tabs.addTab(tab, "Generate Package")
        
        # Add keyboard shortcuts
        generate_shortcut = QAction('Ctrl+G', self)
        generate_shortcut.triggered.connect(self.generate_ssis_package)
        self.addAction(generate_shortcut)
        
        save_shortcut = QAction('Ctrl+S', self)
        save_shortcut.triggered.connect(self.save_package)
        self.addAction(save_shortcut)
    
    def create_template_tab(self):
        """Create the template generation tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Template selection
        template_group = QGroupBox("Template Selection")
        template_layout = QFormLayout(template_group)
        
        self.template_combo = QComboBox()
        self.template_combo.addItems(self.template_manager.list_templates())
        template_layout.addRow("Template:", self.template_combo)
        
        # Parameters input
        params_group = QGroupBox("Parameters")
        params_layout = QVBoxLayout(params_group)
        
        self.params_input = QTextEdit()
        self.params_input.setPlaceholderText('Enter template parameters as JSON:\n{\n  "source_db": "SalesDB",\n  "dest_db": "ReportingDB",\n  "source_table": "Orders",\n  "dest_table": "FactOrders"\n}')
        params_layout.addWidget(QLabel("Parameters (JSON):"))
        params_layout.addWidget(self.params_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.generate_from_template_button = QPushButton("Generate from Template")
        self.generate_from_template_button.clicked.connect(self.generate_from_template)
        button_layout.addWidget(self.generate_from_template_button)
        
        button_layout.addStretch()
        
        # Results
        results_group = QGroupBox("Results")
        results_layout = QVBoxLayout(results_group)
        
        self.template_results = QTextEdit()
        self.template_results.setReadOnly(True)
        results_layout.addWidget(QLabel("Generated Package Information:"))
        results_layout.addWidget(self.template_results)
        
        # Add to layout
        layout.addWidget(template_group)
        layout.addWidget(params_group)
        layout.addLayout(button_layout)
        layout.addWidget(results_group)
        
        self.tabs.addTab(tab, "Template Generation")
    
    def create_validation_tab(self):
        """Create the validation tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # File selection
        file_group = QGroupBox("SSIS Package File")
        file_layout = QFormLayout(file_group)
        
        file_select_layout = QHBoxLayout()
        self.package_file_input = QLineEdit()
        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(self.browse_package_file)
        file_select_layout.addWidget(self.package_file_input)
        file_select_layout.addWidget(self.browse_button)
        file_layout.addRow("Package File:", file_select_layout)
        
        # Validate button
        validate_layout = QHBoxLayout()
        self.validate_button = QPushButton("Validate Package")
        self.validate_button.clicked.connect(self.validate_package)
        validate_layout.addWidget(self.validate_button)
        validate_layout.addStretch()
        
        # Results
        results_group = QGroupBox("Validation Results")
        results_layout = QVBoxLayout(results_group)
        
        self.validation_results = QTextEdit()
        self.validation_results.setReadOnly(True)
        results_layout.addWidget(QLabel("Validation Report:"))
        results_layout.addWidget(self.validation_results)
        
        # Add to layout
        layout.addWidget(file_group)
        layout.addLayout(validate_layout)
        layout.addWidget(results_group)
        
        self.tabs.addTab(tab, "Validate Package")
    
    def create_documentation_tab(self):
        """Create the documentation tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # File selection
        file_group = QGroupBox("SSIS Package File")
        file_layout = QFormLayout(file_group)
        
        file_select_layout = QHBoxLayout()
        self.doc_package_file_input = QLineEdit()
        self.doc_browse_button = QPushButton("Browse...")
        self.doc_browse_button.clicked.connect(self.browse_doc_package_file)
        file_select_layout.addWidget(self.doc_package_file_input)
        file_select_layout.addWidget(self.doc_browse_button)
        file_layout.addRow("Package File:", file_select_layout)
        
        # Output selection
        output_group = QGroupBox("Output File")
        output_layout = QFormLayout(output_group)
        
        output_select_layout = QHBoxLayout()
        self.doc_output_file_input = QLineEdit()
        self.doc_output_browse_button = QPushButton("Browse...")
        self.doc_output_browse_button.clicked.connect(self.browse_doc_output_file)
        output_select_layout.addWidget(self.doc_output_file_input)
        output_select_layout.addWidget(self.doc_output_browse_button)
        output_layout.addRow("Output File:", output_select_layout)
        
        # Document button
        doc_layout = QHBoxLayout()
        self.document_button = QPushButton("Generate Documentation")
        self.document_button.clicked.connect(self.generate_documentation)
        doc_layout.addWidget(self.document_button)
        doc_layout.addStretch()
        
        # Results
        results_group = QGroupBox("Documentation Results")
        results_layout = QVBoxLayout(results_group)
        
        self.documentation_results = QTextEdit()
        self.documentation_results.setReadOnly(True)
        results_layout.addWidget(QLabel("Generated Documentation:"))
        results_layout.addWidget(self.documentation_results)
        
        # Add to layout
        layout.addWidget(file_group)
        layout.addWidget(output_group)
        layout.addLayout(doc_layout)
        layout.addWidget(results_group)
        
        self.tabs.addTab(tab, "Documentation")
    
    def create_settings_tab(self):
        """Create the settings tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Settings group
        settings_group = QGroupBox("Settings")
        settings_layout = QFormLayout(settings_group)
        
        self.output_directory_input = QLineEdit()
        self.output_directory_input.setText(os.getcwd())
        browse_output_dir = QPushButton("Browse...")
        browse_output_dir.clicked.connect(self.browse_output_directory)
        
        output_dir_layout = QHBoxLayout()
        output_dir_layout.addWidget(self.output_directory_input)
        output_dir_layout.addWidget(browse_output_dir)
        
        settings_layout.addRow("Output Directory:", output_dir_layout)
        
        # Advanced settings
        advanced_group = QGroupBox("Advanced Settings")
        advanced_layout = QVBoxLayout(advanced_group)
        
        self.auto_save_checkbox = QCheckBox("Auto-save generated packages")
        self.auto_save_checkbox.setChecked(True)
        advanced_layout.addWidget(self.auto_save_checkbox)
        
        self.auto_validate_checkbox = QCheckBox("Auto-validate generated packages")
        self.auto_validate_checkbox.setChecked(True)
        advanced_layout.addWidget(self.auto_validate_checkbox)
        
        self.show_advanced_features_checkbox = QCheckBox("Show advanced feature results")
        self.show_advanced_features_checkbox.setChecked(True)
        advanced_layout.addWidget(self.show_advanced_features_checkbox)
        
        # Add to main layout
        layout.addWidget(settings_group)
        layout.addWidget(advanced_group)
        layout.addStretch()
        
        self.tabs.addTab(tab, "Settings")
    
    def browse_output_directory(self):
        """Browse for output directory"""
        directory = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if directory:
            self.output_directory_input.setText(directory)
    
    def browse_package_file(self):
        """Browse for SSIS package file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select SSIS Package", "", "SSIS Packages (*.dtsx);;All Files (*)"
        )
        if file_path:
            self.package_file_input.setText(file_path)
    
    def browse_doc_package_file(self):
        """Browse for SSIS package file for documentation"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select SSIS Package", "", "SSIS Packages (*.dtsx);;All Files (*)"
        )
        if file_path:
            self.doc_package_file_input.setText(file_path)
    
    def browse_doc_output_file(self):
        """Browse for documentation output file"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Documentation", "", "Markdown Files (*.md);;Text Files (*.txt);;All Files (*)"
        )
        if file_path:
            self.doc_output_file_input.setText(file_path)
    
    def generate_ssis_package(self):
        """Generate SSIS package from requirement"""
        requirement = self.requirement_input.toPlainText().strip()
        if not requirement:
            QMessageBox.warning(self, "Input Error", "Please enter an SSIS requirement.")
            return
        
        # Start the worker thread to prevent GUI freezing
        self.progress_group.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.progress_label.setText("Initializing engine...")
        self.generate_button.setEnabled(False)
        self.status_bar.showMessage("Generating SSIS package...")
        
        # Add to history
        import datetime
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        history_entry = f"[{current_time}] Generating package from requirement: {requirement[:50]}{'...' if len(requirement) > 50 else ''}\n"
        current_history = self.history_list.toPlainText()
        self.history_list.setPlainText(history_entry + current_history)
        
        self.worker = SSISPackageGenerationWorker(
            self.engine,
            requirement,
            language=self.language_combo.currentText(),
            hardware_profile=self.hardware_combo.currentText()
        )
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_generation_finished)
        self.worker.start()
    
    def update_progress(self, message):
        """Update progress message"""
        self.status_bar.showMessage(message)
    
    def on_generation_finished(self, result, error):
        """Handle completion of package generation"""
        self.progress_bar.setVisible(False)
        self.generate_button.setEnabled(True)
        self.status_bar.showMessage("Ready")
        
        if error:
            QMessageBox.critical(self, "Generation Error", f"Error generating package: {error}")
            return
        
        if result:
            # Save the package
            base_filename = f"generated_package_{len(os.listdir(self.output_directory_input.text()))+1}"
            output_path = os.path.join(self.output_directory_input.text(), base_filename)
            self.engine.save_complete_package_artifacts(result, output_path)
            
            # Display results
            package = result['package']
            self.results_output.setPlainText(f"""Package Generated Successfully!
================================
Package Name: {package.package_name}
Components: 
  - Connections: {len(package.connection_managers)}
  - Tasks: {len(package.tasks)}
  - Data Flows: {len(package.data_flows)}
  - Variables: {len(package.variables)}
  - Parameters: {len(package.parameters)}

Metadata:
  - Generated from: {package.metadata['generated_from']}
  - Anomalies detected: {len(package.metadata['anomalies_detected'])}
  - Performance prediction: {package.metadata['performance_prediction']}
  
Files saved to: {self.output_directory_input.text()}
  - {base_filename}.dtsx
  - {base_filename}_flow.mmd
  - {base_filename}_anomalies.txt
  - {base_filename}_performance.txt
  - {base_filename}_documentation.md
  - {base_filename}_impact.txt
""")
    
    def generate_from_template(self):
        """Generate SSIS package from template"""
        try:
            params_text = self.params_input.toPlainText().strip()
            if params_text:
                import json
                params = json.loads(params_text)
            else:
                params = {}
            
            template_name = self.template_combo.currentText()
            package = self.template_manager.generate_from_template(template_name, **params)
            
            # Save the package
            output_dir = self.output_directory_input.text()
            output_path = os.path.join(output_dir, f"{package.package_name.replace(' ', '_')}_from_template.dtsx")
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(package.generate_xml())
            
            # Display results
            self.template_results.setPlainText(f"""Package Generated from Template Successfully!
================================
Template: {template_name}
Package Name: {package.package_name}
Output Path: {output_path}
Components: 
  - Connections: {len(package.connection_managers)}
  - Tasks: {len(package.tasks)}
  - Data Flows: {len(package.data_flows)}
  - Variables: {len(package.variables)}
  - Parameters: {len(package.parameters)}
""")
            
            QMessageBox.information(self, "Success", f"Package generated from template: {output_path}")
        except Exception as e:
            QMessageBox.critical(self, "Template Error", f"Error generating package from template: {str(e)}")
    
    def validate_package(self):
        """Validate an existing SSIS package"""
        package_file = self.package_file_input.text().strip()
        if not package_file:
            QMessageBox.warning(self, "Input Error", "Please select an SSIS package file.")
            return
        
        if not os.path.exists(package_file):
            QMessageBox.warning(self, "File Error", "Selected package file does not exist.")
            return
        
        try:
            result = self.validator.validate_package_file(package_file)
            
            # Generate report
            report = self.reporter.generate_report(result, package_file)
            self.validation_results.setPlainText(report)
            
            # Save report
            report_path = package_file.replace('.dtsx', '_validation_report.txt')
            self.reporter.save_report(result, report_path, package_file)
            
            if result.is_valid:
                QMessageBox.information(self, "Validation", f"Package validation passed!\nReport saved to: {report_path}")
            else:
                QMessageBox.warning(self, "Validation", f"Package validation failed!\nReport saved to: {report_path}")
        except Exception as e:
            QMessageBox.critical(self, "Validation Error", f"Error validating package: {str(e)}")
    
    def generate_documentation(self):
        """Generate documentation for an SSIS package"""
        package_file = self.doc_package_file_input.text().strip()
        output_file = self.doc_output_file_input.text().strip()
        
        if not package_file:
            QMessageBox.warning(self, "Input Error", "Please select an SSIS package file.")
            return
        
        if not output_file:
            QMessageBox.warning(self, "Input Error", "Please specify an output file for documentation.")
            return
        
        try:
            # Initialize documentation generator
            from ssis_documentation_generator import SSISDocumentationGenerator
            doc_gen = SSISDocumentationGenerator()
            
            success = doc_gen.document_package(package_file, output_file)
            
            if success:
                with open(output_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.documentation_results.setPlainText(content)
                QMessageBox.information(self, "Success", f"Documentation generated successfully: {output_file}")
            else:
                QMessageBox.critical(self, "Error", "Failed to generate documentation.")
        except Exception as e:
            QMessageBox.critical(self, "Documentation Error", f"Error generating documentation: {str(e)}")
    
    def save_package(self):
        """Save the currently generated package"""
        # This functionality is already integrated into the generation process
        QMessageBox.information(self, "Save Package", "Packages are automatically saved during generation.")


def main():
    """Main entry point for the GUI application"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("KI Tool for SSIS Package Generation")
    app.setApplicationVersion("1.0")
    
    # Create and show the main window
    window = SSISPackageGeneratorGUI()
    window.show()
    
    # Run the application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()