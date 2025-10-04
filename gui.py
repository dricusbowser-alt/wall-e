#!/usr/bin/env python3
"""
Crypto Wallet Mixer - GUI Interface
"""
import os
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog

# Simplified tkinter imports - assume ttk is available by default

from config import Config
from wallet import WalletManager
from transaction import TransactionDistributor, FeeEstimator

# Set Tk deprecation warning environment variable for direct GUI execution
os.environ['TK_SILENCE_DEPRECATION'] = '1'


class CryptoWalletMixerGUI:
    """Main GUI Application - Simplified for macOS compatibility"""

    def __init__(self, root: tk.Tk):  # type: ignore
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

    def create_simple_interface(self, main_frame):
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

    def init_platform_wallet_simple(self):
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

    def generate_wallets_simple(self):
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

    def list_wallets_simple(self):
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

    def create_distribution_plan_simple(self):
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

    def export_addresses_simple(self):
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

    def create_overview_tab(self):
        """Create overview/getting started tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="Getting Started")

        # Welcome message
        welcome_label = ttk.Label(tab, text="Welcome to Crypto Wallet Mixer",
                                 font=('Helvetica', 16, 'bold'))
        welcome_label.grid(row=0, column=0, pady=(0, 20))

        # Description text
        description = """🔐 Crypto Wallet Mixer is a privacy-focused tool that helps protect against transaction tracing by distributing funds across multiple independent wallets.

How it works:
1. First, create a Platform Wallet to receive incoming crypto
2. Generate multiple Distribution Wallets (each completely independent)
3. Split your funds across these wallets with randomized amounts and timing
4. Each wallet appears unrelated, making tracing difficult

Use cases:
• Receive payments without revealing your main wallet
• Break transaction patterns for privacy
• Distribute funds for financial planning

⚠️  IMPORTANT:
• This tool is for educational purposes only
• Use at your own risk and ensure legal compliance
• Always backup your wallet data
• Test on testnet before real transactions

Tabs:
• Get Started: This overview (you're here!)
• Initialize Wallet: Create your main receiving wallet
• Generate Wallets: Create multiple distribution wallets
• Distribute Funds: Plan how to split your funds
• List Wallets: View all your wallets
• Export Addresses: Save addresses to a file

Ready to begin? Start with 'Initialize Wallet' tab."""

        # Text area for overview
        overview_text = scrolledtext.ScrolledText(tab, height=30, width=80, wrap=tk.WORD)
        overview_text.grid(row=1, column=0, sticky='wens')
        overview_text.insert(tk.END, description)
        overview_text.configure(state=tk.DISABLED)  # Make it read-only

        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

    def create_init_tab(self):
        """Create platform wallet initialization tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="Initialize Wallet")
        
        # Instructions
        inst_label = ttk.Label(tab, text="Initialize a platform wallet for receiving crypto",
                              font=('Helvetica', 11, 'bold'))
        inst_label.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)
        
        # Currency selection
        ttk.Label(tab, text="Currency:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.init_currency_var = tk.StringVar(value="ETH")
        currency_combo = ttk.Combobox(tab, textvariable=self.init_currency_var, 
                                     values=["BTC", "ETH"], state="readonly", width=20)
        currency_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Initialize button
        init_btn = ttk.Button(tab, text="Initialize Platform Wallet", 
                             command=self.init_platform_wallet)
        init_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Output area
        ttk.Label(tab, text="Output:").grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        self.init_output = scrolledtext.ScrolledText(tab, height=20, width=80, wrap=tk.WORD)
        self.init_output.grid(row=4, column=0, columnspan=2, sticky='wens')
        
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(4, weight=1)
    
    def create_generate_tab(self):
        """Create wallet generation tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="Generate Wallets")
        
        # Instructions
        inst_label = ttk.Label(tab, text="Generate multiple distribution wallets",
                              font=('Helvetica', 11, 'bold'))
        inst_label.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)
        
        # Currency selection
        ttk.Label(tab, text="Currency:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.gen_currency_var = tk.StringVar(value="ETH")
        currency_combo = ttk.Combobox(tab, textvariable=self.gen_currency_var, 
                                     values=["BTC", "ETH"], state="readonly", width=20)
        currency_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Count selection
        ttk.Label(tab, text="Number of Wallets:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.gen_count_var = tk.StringVar(value="10")
        count_spinbox = ttk.Spinbox(tab, from_=1, to=100, textvariable=self.gen_count_var, width=20)
        count_spinbox.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Generate button
        gen_btn = ttk.Button(tab, text="Generate Wallets", 
                            command=self.generate_wallets)
        gen_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Output area
        ttk.Label(tab, text="Output:").grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        self.gen_output = scrolledtext.ScrolledText(tab, height=20, width=80, wrap=tk.WORD)
        self.gen_output.grid(row=5, column=0, columnspan=2, sticky='wens')
        
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(5, weight=1)
    
    def create_distribute_tab(self):
        """Create distribution planning tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="Distribute Funds")
        
        # Instructions
        inst_label = ttk.Label(tab, text="Create a distribution plan across wallets",
                              font=('Helvetica', 11, 'bold'))
        inst_label.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)
        
        # Currency selection
        ttk.Label(tab, text="Currency:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.dist_currency_var = tk.StringVar(value="ETH")
        currency_combo = ttk.Combobox(tab, textvariable=self.dist_currency_var, 
                                     values=["BTC", "ETH"], state="readonly", width=20)
        currency_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # Amount
        ttk.Label(tab, text="Amount:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.dist_amount_var = tk.StringVar(value="1.0")
        amount_entry = ttk.Entry(tab, textvariable=self.dist_amount_var, width=20)
        amount_entry.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Number of wallets
        ttk.Label(tab, text="Number of Wallets:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.dist_wallets_var = tk.StringVar(value="10")
        wallets_spinbox = ttk.Spinbox(tab, from_=1, to=100, 
                                      textvariable=self.dist_wallets_var, width=20)
        wallets_spinbox.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        # Randomize option
        self.dist_randomize_var = tk.BooleanVar(value=True)
        randomize_check = ttk.Checkbutton(tab, text="Randomize amounts and timing", 
                                         variable=self.dist_randomize_var)
        randomize_check.grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Distribute button
        dist_btn = ttk.Button(tab, text="Create Distribution Plan", 
                             command=self.create_distribution_plan)
        dist_btn.grid(row=5, column=0, columnspan=2, pady=20)
        
        # Output area
        ttk.Label(tab, text="Output:").grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(10, 5))
        self.dist_output = scrolledtext.ScrolledText(tab, height=15, width=80, wrap=tk.WORD)
        self.dist_output.grid(row=7, column=0, columnspan=2, sticky='wens')
        
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(7, weight=1)
    
    def create_list_tab(self):
        """Create wallet listing tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="List Wallets")
        
        # Instructions
        inst_label = ttk.Label(tab, text="View all wallets",
                              font=('Helvetica', 11, 'bold'))
        inst_label.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky=tk.W)
        
        # Currency filter
        ttk.Label(tab, text="Filter by Currency:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.list_currency_var = tk.StringVar(value="All")
        currency_combo = ttk.Combobox(tab, textvariable=self.list_currency_var, 
                                     values=["All", "BTC", "ETH"], state="readonly", width=20)
        currency_combo.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        # List button
        list_btn = ttk.Button(tab, text="List Wallets", 
                             command=self.list_wallets)
        list_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Output area
        self.list_output = scrolledtext.ScrolledText(tab, height=25, width=80, wrap=tk.WORD)
        self.list_output.grid(row=3, column=0, columnspan=2, sticky='wens')

        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(3, weight=1)

    def create_export_tab(self):
        """Create export tab"""
        tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(tab, text="Export Addresses")

        # Instructions
        inst_label = ttk.Label(tab, text="Export wallet addresses to file",
                              font=('Helvetica', 11, 'bold'))
        inst_label.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky=tk.W)

        # Currency selection
        ttk.Label(tab, text="Currency:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.export_currency_var = tk.StringVar(value="ETH")
        currency_combo = ttk.Combobox(tab, textvariable=self.export_currency_var,
                                     values=["BTC", "ETH"], state="readonly", width=20)
        currency_combo.grid(row=1, column=1, sticky=tk.W, pady=5)

        # Output file
        ttk.Label(tab, text="Output File:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.export_file_var = tk.StringVar(value="wallet_addresses.txt")
        file_entry = ttk.Entry(tab, textvariable=self.export_file_var, width=40)
        file_entry.grid(row=2, column=1, sticky=tk.W, pady=5)

        browse_btn = ttk.Button(tab, text="Browse...", command=self.browse_export_file)
        browse_btn.grid(row=2, column=2, padx=(5, 0), pady=5)

        # Export button
        export_btn = ttk.Button(tab, text="Export Addresses",
                               command=self.export_addresses)
        export_btn.grid(row=3, column=0, columnspan=3, pady=20)

        # Output area
        ttk.Label(tab, text="Output:").grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(10, 5))
        self.export_output = scrolledtext.ScrolledText(tab, height=20, width=80, wrap=tk.WORD)
        self.export_output.grid(row=5, column=0, columnspan=3, sticky='wens')
        
        tab.columnconfigure(1, weight=1)
        tab.rowconfigure(5, weight=1)
    
    def init_platform_wallet(self):
        """Initialize platform wallet"""
        try:
            currency = self.init_currency_var.get()
            self.status_var.set(f"Initializing {currency} wallet...")
            self.init_output.delete('1.0', tk.END)
            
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
                    self.init_output.insert(tk.END, "Operation cancelled.\n")
                    self.status_var.set("Ready")
                    return
            
            # Create wallet
            wallet = self.wallet_manager.create_platform_wallet(currency)
            
            output = f"{'='*60}\n"
            output += f"Platform Wallet Created for {currency}\n"
            output += f"{'='*60}\n\n"
            output += f"✅ Platform wallet created successfully!\n\n"
            output += f"Currency: {currency}\n"
            output += f"Address:  {wallet['address']}\n"
            output += f"Mnemonic: {wallet.get('mnemonic', 'N/A')}\n\n"
            output += f"⚠️  IMPORTANT: Save your mnemonic phrase securely!\n"
            output += f"⚠️  Never share your private keys or mnemonic with anyone!\n\n"
            output += f"Wallet saved to: {self.config.config_dir}\n"
            
            self.init_output.insert(tk.END, output)
            self.status_var.set(f"{currency} wallet initialized successfully")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error")
    
    def generate_wallets(self):
        """Generate distribution wallets"""
        try:
            currency = self.gen_currency_var.get()
            count = int(self.gen_count_var.get())
            
            self.status_var.set(f"Generating {count} wallets...")
            self.gen_output.delete('1.0', tk.END)
            
            # Check if platform wallet exists
            platform_wallet = self.config.get_platform_wallet(currency)
            if not platform_wallet:
                messagebox.showerror(
                    "Error",
                    f"No platform wallet found for {currency}\n"
                    f"Please initialize a platform wallet first."
                )
                self.status_var.set("Ready")
                return
            
            # Generate wallets
            self.gen_output.insert(tk.END, f"Generating {count} wallets... This may take a moment.\n\n")
            self.root.update()  # type: ignore
            
            wallets = self.wallet_manager.generate_distribution_wallets(currency, count)
            
            output = f"✅ Successfully generated {count} wallets!\n\n"
            output += f"Sample addresses (showing first 5):\n\n"

            i = 0
            for i, wallet in enumerate(wallets[:5], 1):
                output += f"  {i}. {wallet['address']}\n"
            
            if count > 5:
                output += f"  ... and {count - 5} more\n"
            
            output += f"\n⚠️  All wallets saved securely to: {self.config.config_dir}\n"
            output += f"⚠️  Backup this directory to prevent loss of funds!\n"
            
            self.gen_output.delete('1.0', tk.END)
            self.gen_output.insert(tk.END, output)
            self.status_var.set(f"Generated {count} wallets successfully")
            
        except ValueError as e:
            messagebox.showerror("Error", "Please enter a valid number for wallet count")
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error")
    
    def create_distribution_plan(self):
        """Create distribution plan"""
        try:
            currency = self.dist_currency_var.get()
            amount = float(self.dist_amount_var.get())
            num_wallets = int(self.dist_wallets_var.get())
            randomize = self.dist_randomize_var.get()
            
            self.status_var.set("Creating distribution plan...")
            self.dist_output.delete('1.0', tk.END)
            
            # Get wallets
            wallets = self.config.get_generated_wallets(currency)
            
            if not wallets:
                messagebox.showerror(
                    "Error",
                    f"No generated wallets found for {currency}\n"
                    f"Generate wallets first."
                )
                self.status_var.set("Ready")
                return
            
            if num_wallets > len(wallets):
                num_wallets = len(wallets)
            
            wallets = wallets[:num_wallets]
            addresses = [w['address'] for w in wallets]
            
            # Estimate fees
            total_fees = FeeEstimator.calculate_total_fees(currency, len(addresses))
            
            output = f"Creating distribution plan...\n"
            output += f"Estimated total fees: {total_fees:.8f} {currency}\n"
            output += f"Amount after fees: {amount - total_fees:.8f} {currency}\n\n"
            
            self.dist_output.insert(tk.END, output)
            self.root.update()  # type: ignore
            
            # Create plan
            plan = self.distributor.create_distribution_plan(
                currency=currency,
                total_amount=amount,
                wallet_addresses=addresses,
                randomize_amounts=randomize,
                randomize_timing=randomize,
                min_amount=0.001,
                min_delay=60,
                max_delay=3600
            )
            
            # Format output
            output = f"{'='*60}\n"
            output += f"DISTRIBUTION PLAN - {plan['currency']}\n"
            output += f"{'='*60}\n"
            output += f"Total Amount: {plan['total_amount']} {plan['currency']}\n"
            output += f"Number of Wallets: {plan['num_wallets']}\n"
            output += f"Total Time: {plan['total_delay']} seconds ({plan['total_delay']/60:.1f} minutes)\n\n"
            output += f"Transactions:\n\n"
            
            for i, tx in enumerate(plan['transactions'], 1):
                output += f"Transaction {i}:\n"
                output += f"  → To: {tx['wallet_address'][:10]}...{tx['wallet_address'][-8:]}\n"
                output += f"  → Amount: {tx['amount']} {plan['currency']}\n"
                output += f"  → Delay: {tx['delay_seconds']} seconds\n"
                output += f"  → Cumulative Time: {tx['cumulative_delay']/60:.1f} minutes\n\n"
            
            output += f"✅ Distribution plan created!\n\n"
            output += f"⚠️  This is a simulation. Actual blockchain transactions require:\n"
            output += f"    - Sufficient funds in platform wallet\n"
            output += f"    - Network connection to blockchain\n"
            output += f"    - Gas/transaction fees\n"
            
            self.dist_output.delete('1.0', tk.END)
            self.dist_output.insert(tk.END, output)
            self.status_var.set("Distribution plan created")
            
        except ValueError as e:
            messagebox.showerror("Error", "Please enter valid numbers for amount and wallets")
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error")
    
    def list_wallets(self):
        """List all wallets"""
        try:
            filter_currency = self.list_currency_var.get()
            self.status_var.set("Listing wallets...")
            self.list_output.delete('1.0', tk.END)
            
            platform_wallets = self.config.config["platform_wallets"]
            
            if not platform_wallets:
                self.list_output.insert(tk.END, "No wallets found. Initialize a platform wallet first.\n")
                self.status_var.set("Ready")
                return
            
            currencies = [filter_currency] if filter_currency != "All" else platform_wallets.keys()
            
            output = f"{'='*60}\n"
            output += f"WALLET INFORMATION\n"
            output += f"{'='*60}\n\n"
            
            for curr in currencies:
                platform_wallet = self.config.get_platform_wallet(curr)
                if not platform_wallet:
                    continue
                
                generated_wallets = self.config.get_generated_wallets(curr)
                
                output += f"Currency: {curr}\n"
                output += f"{'─'*60}\n\n"
                output += f"  Platform Wallet:\n"
                output += f"    Address: {platform_wallet['address']}\n\n"
                output += f"  Generated Wallets: {len(generated_wallets)}\n"
                
                if generated_wallets:
                    output += f"\n  Addresses:\n"
                    for i, wallet in enumerate(generated_wallets[:10], 1):
                        output += f"    {i}. {wallet['address']}\n"
                    
                    if len(generated_wallets) > 10:
                        output += f"    ... and {len(generated_wallets) - 10} more\n"
                
                output += f"\n{'─'*60}\n\n"
            
            self.list_output.insert(tk.END, output)
            self.status_var.set("Wallets listed")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error")
    
    def browse_export_file(self):
        """Browse for export file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.export_file_var.set(filename)
    
    def export_addresses(self):
        """Export wallet addresses"""
        try:
            currency = self.export_currency_var.get()
            output_file = self.export_file_var.get()
            
            self.status_var.set("Exporting addresses...")
            self.export_output.delete('1.0', tk.END)
            
            wallets = self.config.get_generated_wallets(currency)
            
            if not wallets:
                messagebox.showerror("Error", f"No wallets found for {currency}")
                self.status_var.set("Ready")
                return
            
            # Export to file
            with open(output_file, 'w') as f:
                f.write(f"# {currency} Wallet Addresses\n")
                f.write(f"# Generated: {self.config.config.get('created_at', 'N/A')}\n\n")
                for wallet in wallets:
                    f.write(f"{wallet['address']}\n")
            
            output = f"✅ Exported {len(wallets)} addresses to:\n"
            output += f"   {output_file}\n\n"
            output += f"Addresses:\n\n"
            
            for i, wallet in enumerate(wallets[:10], 1):
                output += f"  {i}. {wallet['address']}\n"
            
            if len(wallets) > 10:
                output += f"  ... and {len(wallets) - 10} more\n"
            
            self.export_output.insert(tk.END, output)
            self.status_var.set(f"Exported {len(wallets)} addresses")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set("Error")
