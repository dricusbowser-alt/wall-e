#!/usr/bin/env python3
"""
Crypto Wallet Mixer - Qt6 GUI Interface
Native macOS-compatible GUI using PyQt6
"""
import sys
import os
from typing import Optional

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QTextEdit, QComboBox, QLineEdit,
        QFrame, QScrollArea, QProgressBar, QMessageBox, QInputDialog,
        QFileDialog, QSplitter
    )
    from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, QThread, QUrl
    from PyQt6.QtGui import QFont, QAction, QIcon
except ImportError as e:
    print(f"❌ PyQt6 is required: pip install PyQt6 PyQt6-Qt6")
    print(f"Error: {e}")
    sys.exit(1)

from config import Config
from wallet import WalletManager
from transaction import TransactionDistributor, FeeEstimator


class WorkerSignals(QObject):
    """Signals for background worker threads"""
    finished = pyqtSignal(object)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)


class WalletWorker(QThread):
    """Background worker for wallet operations"""

    def __init__(self, operation, *args):
        super().__init__()
        self.operation = operation
        self.args = args
        self.signals = WorkerSignals()

    def run(self):
        try:
            self.signals.progress.emit(f"Starting {self.operation.__name__}...")
            result = self.operation(*self.args)
            self.signals.finished.emit(result)
        except Exception as e:
            self.signals.error.emit(str(e))


class CryptoWalletMixerQt(QMainWindow):
    """Main Qt6 Application - Native macOS GUI"""

    def __init__(self):
        super().__init__()
        self.config = Config()
        self.wallet_manager = WalletManager(self.config)
        self.distributor = TransactionDistributor(self.config)

        self.init_ui()
        self.setWindowTitle("🔐 Crypto Wallet Mixer")
        self.resize(1000, 700)
        self.center_window()

    def center_window(self):
        """Center window on screen"""
        frame_geometry = self.frameGeometry()
        screen = self.screen().availableGeometry().center()
        frame_geometry.moveCenter(screen)
        self.move(frame_geometry.topLeft())

    def init_ui(self):
        """Initialize the user interface"""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        layout = QVBoxLayout(central_widget)

        # Header
        self.create_header(layout)

        # Status area
        self.create_status_area(layout)

        # Content area (splitter for resizable panels)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)

        # Left panel - controls
        self.create_control_panel(splitter)

        # Right panel - output
        self.create_output_panel(splitter)

        # Footer
        self.create_footer(layout)

        # Set up menus
        self.create_menus()

        # Configure splitter
        splitter.setSizes([400, 600])

    def create_header(self, layout):
        """Create application header"""
        header_frame = QFrame()
        header_frame.setFrameStyle(QFrame.Shape.Box)
        header_frame.setLineWidth(2)
        header_layout = QVBoxLayout(header_frame)

        title = QLabel("🔐 Crypto Wallet Mixer")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        warning = QLabel("⚠️  EDUCATIONAL PURPOSES ONLY - Use at your own risk")
        warning.setStyleSheet("color: red; font-weight: bold;")
        warning.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(warning)

        layout.addWidget(header_frame)

    def create_status_area(self, layout):
        """Create status display area"""
        status_frame = QFrame()
        status_frame.setFrameStyle(QFrame.Shape.Box)
        status_layout = QHBoxLayout(status_frame)

        status_label = QLabel("Status:")
        status_layout.addWidget(status_label)

        self.status_label = QLabel("Ready - Select an action below")
        self.status_label.setStyleSheet("font-weight: bold; padding: 5px;")
        status_layout.addWidget(self.status_label, 1)

        layout.addWidget(status_frame)

    def create_control_panel(self, splitter):
        """Create left control panel"""
        control_widget = QWidget()
        control_layout = QVBoxLayout(control_widget)

        # Input controls
        self.create_input_controls(control_layout)

        # Action buttons
        self.create_action_buttons(control_layout)

        # Add stretch to push everything up
        control_layout.addStretch()

        splitter.addWidget(control_widget)

    def create_input_controls(self, layout):
        """Create input controls"""
        # Currency selection
        currency_layout = QHBoxLayout()
        currency_layout.addWidget(QLabel("Currency:"))
        self.currency_combo = QComboBox()
        self.currency_combo.addItems(["BTC", "ETH"])
        self.currency_combo.setCurrentText("ETH")
        currency_layout.addWidget(self.currency_combo)
        layout.addLayout(currency_layout)

        # Amount input
        amount_layout = QHBoxLayout()
        amount_layout.addWidget(QLabel("Amount:"))
        self.amount_input = QLineEdit("1.0")
        amount_layout.addWidget(self.amount_input)
        layout.addLayout(amount_layout)

        # Wallet count input
        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("Wallet Count:"))
        self.count_input = QLineEdit("10")
        count_layout.addWidget(self.count_input)
        layout.addLayout(count_layout)

    def create_action_buttons(self, layout):
        """Create action buttons"""
        buttons = [
            ("Initialize Platform Wallet", self.init_platform_wallet),
            ("Generate Distribution Wallets", self.generate_wallets),
            ("List Wallets", self.list_wallets),
            ("Create Distribution Plan", self.create_distribution_plan),
            ("Export Addresses", self.export_addresses),
        ]

        for text, handler in buttons:
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            btn.setMinimumHeight(35)
            layout.addWidget(btn)

    def create_output_panel(self, splitter):
        """Create right output panel"""
        output_widget = QWidget()
        output_layout = QVBoxLayout(output_widget)

        output_label = QLabel("Output:")
        output_layout.addWidget(output_label)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont("Courier New", 10))
        output_layout.addWidget(self.output_text)

        splitter.addWidget(output_widget)

    def create_footer(self, layout):
        """Create footer area"""
        footer = QLabel("Built with PyQt6 for native macOS experience")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(footer)

    def create_menus(self):
        """Create application menus"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu('File')

        export_action = QAction('Export Addresses...', self)
        export_action.triggered.connect(self.export_addresses)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction('Quit', self)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # Help menu
        help_menu = menubar.addMenu('Help')

        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            "About Crypto Wallet Mixer",
            "Crypto Wallet Mixer - Educational Privacy Tool\n\n"
            "Built with PyQt6 for native macOS interface.\n"
            "Use at your own risk - for educational purposes only."
        )

    def init_platform_wallet(self):
        """Initialize platform wallet"""
        currency = self.currency_combo.currentText()

        # Check if wallet exists
        existing = self.config.get_platform_wallet(currency)
        if existing:
            reply = QMessageBox.question(
                self,
                "Wallet Exists",
                f"Platform wallet for {currency} already exists!\n"
                f"Address: {existing['address']}\n\n"
                "Do you want to overwrite it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply != QMessageBox.StandardButton.Yes:
                return

        # Create worker
        worker = WalletWorker(self.wallet_manager.create_platform_wallet, currency)
        worker.signals.progress.connect(self.update_status)
        worker.signals.finished.connect(self.on_wallet_created)
        worker.signals.error.connect(self.on_wallet_error)

        self.status_label.setText(f"Initializing {currency} platform wallet...")
        worker.start()

    def on_wallet_created(self, wallet):
        """Handle successful wallet creation"""
        currency = self.currency_combo.currentText()

        output = "="*60 + "\n"
        output += f"PLATFORM WALLET CREATED - {currency}\n"
        output += "="*60 + "\n\n"
        output += f"✅ Platform wallet created successfully!\n\n"
        output += f"Address: {wallet['address']}\n"
        if 'mnemonic' in wallet and wallet['mnemonic']:
            output += f"Mnemonic: {wallet['mnemonic']}\n\n"
        output += f"⚠️ SAVE YOUR MNEMONIC SECURELY!\n"
        output += f"⚠️ NEVER SHARE PRIVATE KEYS!\n\n"
        output += f"Wallet saved to: {self.config.config_dir}\n"

        self.output_text.setPlainText(output)
        self.status_label.setText(f"✓ {currency} platform wallet initialized")

    def on_wallet_error(self, error_msg):
        """Handle wallet creation error"""
        self.output_text.setPlainText(f"❌ Error: {error_msg}")
        self.status_label.setText("Error")

    def generate_wallets(self):
        """Generate distribution wallets"""
        try:
            currency = self.currency_combo.currentText()
            count = int(self.count_input.text())

            # Check platform wallet
            platform_wallet = self.config.get_platform_wallet(currency)
            if not platform_wallet:
                QMessageBox.warning(
                    self,
                    "Platform Wallet Required",
                    f"No platform wallet found for {currency}\n"
                    f"Please initialize a platform wallet first."
                )
                return

            # Create worker
            worker = WalletWorker(self.wallet_manager.generate_distribution_wallets, currency, count)
            worker.signals.progress.connect(self.update_status)
            worker.signals.finished.connect(lambda wallets: self.on_wallets_generated(wallets, currency, count))
            worker.signals.error.connect(self.on_wallet_error)

            self.status_label.setText(f"Generating {count} {currency} wallets...")
            worker.start()

        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid number for wallet count")

    def on_wallets_generated(self, wallets, currency, count):
        """Handle successful wallet generation"""
        output = f"✅ Successfully generated {count} wallets for {currency}!\n\n"
        output += "Sample addresses (showing first 5):\n\n"

        display_count = min(5, len(wallets))
        for i, wallet in enumerate(wallets[:display_count], 1):
            output += f"  {i}. {wallet['address']}\n"

        if len(wallets) > 5:
            output += f"  ... and {len(wallets) - 5} more\n"

        output += f"\n⚠️  All wallets saved securely to: {self.config.config_dir}\n"
        output += f"⚠️  Backup this directory to prevent loss of funds!\n"

        self.output_text.setPlainText(output)
        self.status_label.setText(f"✓ Generated {count} {currency} wallets")

    def list_wallets(self):
        """List all wallets"""
        currency = self.currency_combo.currentText()
        self.status_label.setText("Listing wallets...")

        try:
            platform_wallets = self.config.config["platform_wallets"]

            if not platform_wallets:
                self.output_text.setPlainText("❌ No wallets found. Initialize a platform wallet first.\n")
                self.status_label.setText("Ready")
                return

            output = "="*60 + "\n"
            output += f"WALLET INFORMATION - {currency}\n"
            output += "="*60 + "\n\n"

            if currency in platform_wallets:
                wallet = platform_wallets[currency]
                generated = self.config.get_generated_wallets(currency)

                output += f"Platform Wallet:\n"
                output += f"  Address: {wallet['address']}\n\n"
                output += f"Generated Wallets: {len(generated)}\n"

                if generated:
                    output += "\n  Addresses:\n"
                    for i, w in enumerate(generated[:10], 1):
                        output += f"    {i}. {w['address']}\n"

                    if len(generated) > 10:
                        output += f"    ... and {len(generated) - 10} more\n"
            else:
                output += f"No {currency} wallet found.\n"

            self.output_text.setPlainText(output)
            self.status_label.setText("✓ Wallets listed")

        except Exception as e:
            self.output_text.setPlainText(f"❌ Error: {str(e)}")
            self.status_label.setText("Error")

    def create_distribution_plan(self):
        """Create distribution plan"""
        try:
            currency = self.currency_combo.currentText()
            amount = float(self.amount_input.text())
            count = int(self.count_input.text())

            # Get wallets
            wallets = self.config.get_generated_wallets(currency)
            if not wallets:
                QMessageBox.warning(
                    self,
                    "Wallets Required",
                    f"No generated wallets found for {currency}\n"
                    f"Generate wallets first."
                )
                return

            if count > len(wallets):
                count = len(wallets)

            # Calculate fees
            total_fees = FeeEstimator.calculate_total_fees(currency, count)

            # Create plan
            plan = self.distributor.create_distribution_plan(
                currency=currency,
                total_amount=amount,
                wallet_addresses=[w['address'] for w in wallets[:count]],
                randomize_amounts=True,
                randomize_timing=True,
                min_amount=0.001,
                min_delay=60,
                max_delay=3600
            )

            # Format output
            output = "="*60 + "\n"
            output += f"DISTRIBUTION PLAN - {currency}\n"
            output += "="*60 + "\n"
            output += f"Total Amount: {amount} {currency}\n"
            output += f"Estimated Fees: {total_fees:.8f} {currency}\n"
            output += f"Using: {count} wallets\n\n"
            output += f"Transactions ({len(plan['transactions'])}):\n\n"

            for i, tx in enumerate(plan['transactions'][:10], 1):
                output += f"{i}. Send {tx['amount']:.6f} {currency}\n"
                output += f"   to {tx['wallet_address'][:20]}...\n"
                output += f"   after {tx['delay_seconds']} seconds\n\n"

            if len(plan['transactions']) > 10:
                output += "... more transactions not shown\n"

            self.output_text.setPlainText(output)
            self.status_label.setText(f"✓ Distribution plan created for {currency}")

        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter valid numbers for amount and wallet count")
        except Exception as e:
            self.output_text.setPlainText(f"❌ Error: {str(e)}")
            self.status_label.setText("Error")

    def export_addresses(self):
        """Export wallet addresses"""
        try:
            currency = self.currency_combo.currentText()
            wallets = self.config.get_generated_wallets(currency)

            if not wallets:
                QMessageBox.warning(self, "No Wallets", f"No wallets found for {currency}")
                return

            # Get filename
            filename, _ = QFileDialog.getSaveFileName(
                self,
                "Export Addresses",
                f"{currency.lower()}_addresses_{len(wallets)}.txt",
                "Text Files (*.txt);;All Files (*)"
            )

            if not filename:
                return

            # Export
            with open(filename, 'w') as f:
                f.write(f"# {currency} Wallet Addresses\n")
                f.write(f"# Generated: {self.config.config.get('created_at', 'N/A')}\n\n")
                for wallet in wallets:
                    f.write(f"{wallet['address']}\n")

            output = f"✅ Exported {len(wallets)} addresses to:\n"
            output += f"   {filename}\n\n"
            output += "Sample addresses:\n"
            for i, w in enumerate(wallets[:5], 1):
                output += f"  {i}. {w['address']}\n"
            if len(wallets) > 5:
                output += "... more addresses in file\n"

            self.output_text.setPlainText(output)
            self.status_label.setText(f"✓ Exported {len(wallets)} {currency} addresses")

        except Exception as e:
            self.output_text.setPlainText(f"❌ Error: {str(e)}")
            self.status_label.setText("Error")

    def update_status(self, message):
        """Update status label"""
        self.status_label.setText(message)


def launch_qt_gui():
    """Launch Qt6 GUI - Native macOS interface"""
    app = QApplication(sys.argv)

    # Set application properties for macOS
    app.setApplicationName("Crypto Wallet Mixer")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("Crypto Tools")

    # macOS specific settings
    if sys.platform == 'darwin':
        # Use native macOS style
        app.setStyle('macos') if hasattr(app, 'setStyle') else None

    try:
        window = CryptoWalletMixerQt()
        window.show()
        sys.exit(app.exec())

    except Exception as e:
        error_box = QMessageBox()
        error_box.setIcon(QMessageBox.Icon.Critical)
        error_box.setWindowTitle("GUI Error")
        error_box.setText(f"Error launching GUI: {str(e)}")
        error_box.exec()
        sys.exit(1)
