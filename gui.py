#!/usr/bin/env python3
"""
Crypto Wallet Mixer - GUI Interface
"""
import os
import tkinter as tk
from tkinter import scrolledtext, messagebox

from config import Config
from wallet import WalletManager
from transaction import TransactionDistributor, FeeEstimator

# Set Tk deprecation warning environment variable for direct GUI execution
os.environ['TK_SILENCE_DEPRECATION'] = '1'


class CryptoWalletMixerGUI:
    """Main GUI Application - Simplified for macOS compatibility"""

    def __init__(self, root: tk.Tk) -> None:  # type: ignore
        self.root = root
        self.root.title("Crypto Wallet Mixer")
        self.root.geometry("800x600")
        # Ensure window is visible and properly sized
        self.root.minsize(750, 500)
        self.root.update()  # Force window to appear immediately

        # Initialize backend
        self.config = Config()
        self.wallet_manager = WalletManager(self.config)
        self.distributor = TransactionDistributor(self.config)

        # Create main container - using basic tk.Frame instead of ttk.Frame for better macOS compatibility
        main_frame = tk.Frame(root, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)

        # Title
        title_label = tk.Label(main_frame, text="🔐 Crypto Wallet Mixer",
                              font=('Helvetica', 18, 'bold'))
        title_label.pack(pady=(0, 10))

        # Warning label
        warning_label = tk.Label(main_frame,
                                text="⚠️  EDUCATIONAL PURPOSES ONLY - Use at your own risk",
                                fg="red", font=('Helvetica', 10))
        warning_label.pack(pady=(0, 20))

        # Status variable and label
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select an action below")
        status_bar = tk.Label(main_frame, textvariable=self.status_var,
                             relief='sunken', anchor='w', bg='lightgray')
        status_bar.pack(fill='x', pady=(10, 20))

        # Create simple button-based interface instead of complex tabs
        self.create_simple_interface(main_frame)

    def create_simple_interface(self, main_frame: tk.Frame) -> None:
        """Create simple button-based interface for macOS compatibility"""
        # Create content area using scrolled text for output
        self.output_text = scrolledtext.ScrolledText(main_frame, height=20, width=80, wrap=tk.WORD,
                                                     font=('Courier', 10))
        self.output_text.pack(fill='both', expand=True, pady=(0, 10))

        # Button frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(0, 10))

        # Action buttons (simplified interface)
        tk.Button(button_frame, text="Initialize Platform Wallet",
                 command=self.init_platform_wallet_simple).pack(side='left', padx=5)

        tk.Button(button_frame, text="Generate Distribution Wallets",
                 command=self.generate_wallets_simple).pack(side='left', padx=5)

        tk.Button(button_frame, text="List Wallets",
                 command=self.list_wallets_simple).pack(side='left', padx=5)

        tk.Button(button_frame, text="Create Distribution Plan",
                 command=self.create_distribution_plan_simple).pack(side='left', padx=5)

        tk.Button(button_frame, text="Export Addresses",
                 command=self.export_addresses_simple).pack(side='left', padx=5)

        # Input frame for simple parameters
        input_frame = tk.Frame(main_frame)
        input_frame.pack(fill='x', pady=(10, 0))

        # Currency selection
        tk.Label(input_frame, text="Currency:", font=('Helvetica', 10)).pack(side='left', padx=(0, 5))
        self.currency_var = tk.StringVar(value="ETH")
        currency_options = ["BTC", "ETH"]
        currency_menu = tk.OptionMenu(input_frame, self.currency_var, *currency_options)
        currency_menu.pack(side='left', padx=(0, 10))

        # Amount entry (for distribution)
        tk.Label(input_frame, text="Amount:", font=('Helvetica', 10)).pack(side='left', padx=(0, 5))
        self.amount_var = tk.StringVar(value="1.0")
        amount_entry = tk.Entry(input_frame, textvariable=self.amount_var, width=10)
        amount_entry.pack(side='left', padx=(0, 10))

        # Wallet count entry
        tk.Label(input_frame, text="Wallet Count:", font=('Helvetica', 10)).pack(side='left', padx=(0, 5))
        self.count_var = tk.StringVar(value="10")
        count_entry = tk.Entry(input_frame, textvariable=self.count_var, width=5)
        count_entry.pack(side='left', padx=(0, 10))

    def init_platform_wallet_simple(self) -> None:
        """Simple platform wallet initialization"""
        try:
            currency = self.currency_var.get()
            self.status_var.set(f"Initializing {currency} platform wallet...")
            self.output_text.delete('1.0', tk.END)

            # Check if wallet exists
            existing = self.config.get_platform_wallet(currency)
            if existing:
                response = messagebox.askyesno(
                    "Wallet Exists",
                    f"Platform wallet for {currency} already exists!\n"
                    f"Address: {existing['address']}\n\n"
                    "Do you want to overwrite it?"
                )
                if not response:
                    self.output_text.insert(tk.END, "Operation cancelled.\n")
                    self.status_var.set("Ready")
                    return

            # Create wallet
            wallet = self.wallet_manager.create_platform_wallet(currency)

            output = f"{'='*60}\nPLATFORM WALLET CREATED\n{'='*60}\n\n"
            output += f"✅ Platform wallet created for {currency}!\n\n"
            output += f"Address: {wallet['address']}\n"
            output += f"Mnemonic: {wallet.get('mnemonic', 'N/A')}\n\n"
            output += f"⚠️ SAVE YOUR MNEMONIC SECURELY!\n"
            output += f"⚠️ NEVER SHARE PRIVATE KEYS!\n"

            self.output_text.insert(tk.END, output)
            self.status_var.set(f"✓ {currency} platform wallet initialized")

        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Error: {str(e)}")
            self.status_var.set("Error")

    def generate_wallets_simple(self) -> None:
        """Simple wallet generation"""
        try:
            currency = self.currency_var.get()
            count = int(self.count_var.get())
            self.status_var.set(f"Generating {count} {currency} wallets...")
            self.output_text.delete('1.0', tk.END)

            # Check if platform wallet exists
            platform_wallet = self.config.get_platform_wallet(currency)
            if not platform_wallet:
                self.output_text.insert(tk.END, f"❌ No platform wallet found for {currency}\nInitialize a platform wallet first.\n")
                self.status_var.set("Ready")
                return

            # Generate wallets
            self.output_text.insert(tk.END, f"Generating wallets... Please wait.\n")
            self.root.update()

            wallets = self.wallet_manager.generate_distribution_wallets(currency, count)

            output = f"✅ Generated {count} wallets for {currency}!\n\n"
            output += f"Sample addresses:\n"
            for i, wallet in enumerate(wallets[:5], 1):
                output += f"{i}. {wallet['address']}\n"
            if count > 5:
                output += f"... and {count-5} more\n"

            self.output_text.delete('1.0', tk.END)
            self.output_text.insert(tk.END, output)
            self.status_var.set(f"✓ Generated {count} {currency} wallets")

        except ValueError:
            self.output_text.insert(tk.END, "❌ Please enter a valid number for wallet count")
        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Error: {str(e)}")
            self.status_var.set("Error")

    def list_wallets_simple(self) -> None:
        """Simple wallet listing"""
        try:
            currency = self.currency_var.get()
            self.status_var.set("Listing wallets...")
            self.output_text.delete('1.0', tk.END)

            platform_wallets = self.config.config["platform_wallets"]

            if not platform_wallets:
                self.output_text.insert(tk.END, "❌ No wallets found. Initialize a platform wallet first.\n")
                self.status_var.set("Ready")
                return

            output = f"{'='*50}\nWALLET INFORMATION\n{'='*50}\n\n"

            if currency in platform_wallets:
                wallet = platform_wallets[currency]
                generated = self.config.get_generated_wallets(currency)

                output += f"Currency: {currency}\n"
                output += f"Platform Wallet: {wallet['address']}\n"
                output += f"Generated Wallets: {len(generated)}\n\n"

                if generated:
                    output += "Addresses:\n"
                    for i, w in enumerate(generated[:10], 1):
                        output += f"{i}. {w['address']}\n"
                    if len(generated) > 10:
                        output += f"... and {len(generated)-10} more\n"
            else:
                output += f"No {currency} wallet found.\n"

            self.output_text.insert(tk.END, output)
            self.status_var.set("✓ Wallets listed")

        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Error: {str(e)}")
            self.status_var.set("Error")

    def create_distribution_plan_simple(self) -> None:
        """Simple distribution plan creation"""
        try:
            currency = self.currency_var.get()
            amount = float(self.amount_var.get())
            count = int(self.count_var.get())

            self.status_var.set(f"Creating {currency} distribution plan...")
            self.output_text.delete('1.0', tk.END)

            # Get wallets
            wallets = self.config.get_generated_wallets(currency)
            if not wallets:
                self.output_text.insert(tk.END, f"❌ No generated wallets found for {currency}\nGenerate wallets first.\n")
                self.status_var.set("Ready")
                return

            if count > len(wallets):
                count = len(wallets)

            wallets = wallets[:count]
            addresses = [w['address'] for w in wallets]

            # Estimate fees
            total_fees = FeeEstimator.calculate_total_fees(currency, len(addresses))

            output = f"{'='*50}\nDISTRIBUTION PLAN\n{'='*50}\n\n"
            output += f"Total Amount: {amount} {currency}\n"
            output += f"Using: {count} wallets\n"
            output += f"Estimated Fees: {total_fees:.6f} {currency}\n"
            output += f"Amount After Fees: {amount - total_fees:.6f} {currency}\n\n"

            self.output_text.insert(tk.END, output + "Creating plan...\n")
            self.root.update()

            # Create plan
            plan = self.distributor.create_distribution_plan(
                currency=currency,
                total_amount=amount,
                wallet_addresses=addresses,
                randomize_amounts=True,
                randomize_timing=True,
                min_amount=0.001,
                min_delay=60,
                max_delay=3600
            )

            # Show transactions
            output += f"\nTransactions ({len(plan['transactions'])}):\n\n"
            for i, tx in enumerate(plan['transactions'][:10], 1):
                output += f"{i}. Send {tx['amount']:.6f} {currency}\n"
                output += f"   to {tx['wallet_address'][:15]}...\n"
                output += f"   after {tx['delay_seconds']} seconds\n\n"

            if len(plan['transactions']) > 10:
                output += "... more transactions not shown\n"

            self.output_text.delete('1.0', tk.END)
            self.output_text.insert(tk.END, output)
            self.status_var.set(f"✓ Distribution plan created for {currency}")

        except ValueError:
            self.output_text.insert(tk.END, "❌ Please enter valid numbers for amount and wallet count")
        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Error: {str(e)}")
            self.status_var.set("Error")

    def export_addresses_simple(self) -> None:
        """Simple address export"""
        try:
            currency = self.currency_var.get()
            self.status_var.set(f"Exporting {currency} addresses...")
            self.output_text.delete('1.0', tk.END)

            wallets = self.config.get_generated_wallets(currency)
            if not wallets:
                self.output_text.insert(tk.END, f"❌ No wallets found for {currency}\n")
                self.status_var.set("Ready")
                return

            filename = f"{currency.lower()}_addresses_{len(wallets)}.txt"
            with open(filename, 'w') as f:
                f.write(f"# {currency} Wallet Addresses ({len(wallets)} total)\n\n")
                for wallet in wallets:
                    f.write(f"{wallet['address']}\n")

            output = f"✅ Exported {len(wallets)} {currency} addresses to:\n{filename}\n\n"
            output += "Sample addresses:\n"
            for i, w in enumerate(wallets[:5], 1):
                output += f"{i}. {w['address']}\n"
            if len(wallets) > 5:
                output += "... more addresses in file\n"

            self.output_text.insert(tk.END, output)
            self.status_var.set(f"✓ Exported {len(wallets)} {currency} addresses")

        except Exception as e:
            self.output_text.insert(tk.END, f"❌ Error: {str(e)}")
            self.status_var.set("Error")
