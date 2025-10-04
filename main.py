#!/usr/bin/env python3
"""
Crypto Wallet Mixer - Main CLI Interface
"""
import os
import argparse
import sys
from typing import Optional
from config import Config
from wallet import WalletManager
from transaction import TransactionDistributor, FeeEstimator

# Set Tk deprecation warning environment variable
os.environ['TK_SILENCE_DEPRECATION'] = '1'

# Check for GUI availability
has_gui: bool
try:
    import tkinter as tk  # type: ignore
    has_gui = True
except ImportError:
    has_gui = False

class CryptoWalletMixer:
    """Main application class"""
    
    def __init__(self):
        self.config = Config()
        self.wallet_manager = WalletManager(self.config)
        self.distributor = TransactionDistributor(self.config)
    
    def init_platform_wallet(self, currency: str) -> None:
        """Initialize a platform wallet"""
        print(f"\n{'='*60}")
        print(f"Initializing Platform Wallet for {currency.upper()}")
        print(f"{'='*60}\n")
        
        # Check if platform wallet already exists
        existing = self.config.get_platform_wallet(currency.upper())
        if existing:
            print(f"⚠️  Platform wallet for {currency.upper()} already exists!")
            print(f"Address: {existing['address']}")
            
            response = input("\nOverwrite existing wallet? (yes/no): ")
            if response.lower() != 'yes':
                print("Cancelled.")
                return
        
        # Create new wallet
        wallet = self.wallet_manager.create_platform_wallet(currency.upper())
        
        print(f"✅ Platform wallet created successfully!\n")
        print(f"Currency: {currency.upper()}")
        print(f"Address:  {wallet['address']}")
        print(f"Mnemonic: {wallet.get('mnemonic', 'N/A')}")
        print(f"\n⚠️  IMPORTANT: Save your mnemonic phrase securely!")
        print(f"⚠️  Never share your private keys or mnemonic with anyone!")
        print(f"\nWallet saved to: {self.config.config_dir}")
    
    def generate_wallets(self, currency: str, count: int) -> None:
        """Generate multiple distribution wallets"""
        print(f"\n{'='*60}")
        print(f"Generating {count} Distribution Wallets for {currency.upper()}")
        print(f"{'='*60}\n")
        
        # Check if platform wallet exists
        platform_wallet = self.config.get_platform_wallet(currency.upper())
        if not platform_wallet:
            print(f"❌ Error: No platform wallet found for {currency.upper()}")
            print(f"Please initialize a platform wallet first: python main.py init --currency {currency.upper()}")
            return
        
        # Generate wallets
        print(f"Generating wallets... This may take a moment.\n")
        wallets = self.wallet_manager.generate_distribution_wallets(currency.upper(), count)
        
        print(f"✅ Successfully generated {count} wallets!\n")
        
        # Display first few addresses
        display_count = min(5, count)
        print(f"Sample addresses (showing {display_count} of {count}):\n")
        for i, wallet in enumerate(wallets[:display_count], 1):
            print(f"  {i}. {wallet['address']}")
        
        if count > display_count:
            print(f"  ... and {count - display_count} more")
        
        print(f"\n⚠️  All wallets saved securely to: {self.config.config_dir}")
        print(f"⚠️  Backup this directory to prevent loss of funds!")
    
    def list_wallets(self, currency: Optional[str] = None) -> None:
        """List all wallets"""
        print(f"\n{'='*60}")
        print(f"Wallet Information")
        print(f"{'='*60}\n")
        
        # Get all currencies
        platform_wallets = self.config.config["platform_wallets"]
        
        if not platform_wallets:
            print("No wallets found. Initialize a platform wallet first.")
            return
        
        currencies = [currency.upper()] if currency else platform_wallets.keys()
        
        for curr in currencies:
            platform_wallet = self.config.get_platform_wallet(curr)
            if not platform_wallet:
                continue
            
            generated_wallets = self.config.get_generated_wallets(curr)
            
            print(f"Currency: {curr}")
            print(f"{'─'*60}")
            print(f"\n  Platform Wallet:")
            print(f"    Address: {platform_wallet['address']}")
            
            print(f"\n  Generated Wallets: {len(generated_wallets)}")
            if generated_wallets:
                print(f"    (Use 'list --currency {curr} --verbose' to see all addresses)")
            
            print(f"\n{'─'*60}\n")
    
    def create_distribution_plan(
        self,
        currency: str,
        amount: float,
        num_wallets: Optional[int] = None,
        randomize: bool = True
    ) -> None:
        """Create a distribution plan"""
        currency = currency.upper()
        
        print(f"\n{'='*60}")
        print(f"Creating Distribution Plan for {currency}")
        print(f"{'='*60}\n")
        
        # Get generated wallets
        wallets = self.config.get_generated_wallets(currency)
        
        if not wallets:
            print(f"❌ Error: No generated wallets found for {currency}")
            print(f"Generate wallets first: python main.py generate --currency {currency} --count 10")
            return
        
        # Use specified number or all wallets
        if num_wallets:
            wallets = wallets[:num_wallets]
        
        if len(wallets) == 0:
            print(f"❌ Error: Not enough wallets available")
            return
        
        # Get wallet addresses
        addresses = [w['address'] for w in wallets]
        
        # Estimate fees
        total_fees = FeeEstimator.calculate_total_fees(currency, len(addresses))
        print(f"Estimated total fees: {total_fees:.8f} {currency}")
        print(f"Amount after fees: {amount - total_fees:.8f} {currency}\n")
        
        # Create distribution plan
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
        
        # Display plan
        self.distributor.simulate_distribution(plan)
        
        print(f"\n✅ Distribution plan created!")
        print(f"\n⚠️  This is a simulation. Actual blockchain transactions require:")
        print(f"    - Sufficient funds in platform wallet")
        print(f"    - Network connection to blockchain")
        print(f"    - Gas/transaction fees")
        print(f"\nTo execute real transactions, you would integrate with:")
        print(f"  • Web3.py for Ethereum")
        print(f"  • BitcoinLib or similar for Bitcoin")
    
    def export_addresses(self, currency: str, output_file: str) -> None:
        """Export wallet addresses to file"""
        currency = currency.upper()
        wallets = self.config.get_generated_wallets(currency)
        
        if not wallets:
            print(f"❌ No wallets found for {currency}")
            return
        
        with open(output_file, 'w') as f:
            f.write(f"# {currency} Wallet Addresses\n")
            f.write(f"# Generated: {self.config.config.get('created_at', 'N/A')}\n\n")
            for wallet in wallets:
                f.write(f"{wallet['address']}\n")
        
        print(f"✅ Exported {len(wallets)} addresses to {output_file}")


def launch_gui():
    """Launch Qt6 GUI with native macOS support"""
    try:
        # Import Qt GUI module
        from gui_qt import launch_qt_gui  # type: ignore

        print("🚀 Launching Crypto Wallet Mixer Qt GUI...")
        print("This is a native macOS application built with PyQt6")

        # Launch Qt application
        launch_qt_gui()

    except ImportError as e:
        print(f"❌ PyQt6 not available: {e}")
        print("Install PyQt6: pip install PyQt6 PyQt6-Qt6")
        print("Then try again: python main.py gui")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error launching Qt GUI: {e}")
        print("This shouldn't happen with a properly installed PyQt6.")
        print("Try using the CLI commands instead: python main.py --help")
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Crypto Wallet Mixer - Privacy-focused wallet management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Initialize platform wallet
  python main.py init --currency BTC

  # Generate 10 distribution wallets
  python main.py generate --currency BTC --count 10

  # Create distribution plan
  python main.py distribute --currency BTC --amount 1.0 --wallets 10

  # List all wallets
  python main.py list

  # Export addresses
  python main.py export --currency BTC --output addresses.txt

  # Launch GUI
  python main.py gui
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize platform wallet')
    init_parser.add_argument('--currency', '-c', required=True, help='Currency (BTC, ETH, etc.)')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate distribution wallets')
    gen_parser.add_argument('--currency', '-c', required=True, help='Currency')
    gen_parser.add_argument('--count', '-n', type=int, required=True, help='Number of wallets to generate')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List wallets')
    list_parser.add_argument('--currency', '-c', help='Filter by currency')
    
    # Distribute command
    dist_parser = subparsers.add_parser('distribute', help='Create distribution plan')
    dist_parser.add_argument('--currency', '-c', required=True, help='Currency')
    dist_parser.add_argument('--amount', '-a', type=float, required=True, help='Amount to distribute')
    dist_parser.add_argument('--wallets', '-w', type=int, help='Number of wallets to use')
    dist_parser.add_argument('--no-randomize', action='store_true', help='Disable randomization')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export wallet addresses')
    export_parser.add_argument('--currency', '-c', required=True, help='Currency')
    export_parser.add_argument('--output', '-o', required=True, help='Output file')

    # GUI command
    _ = subparsers.add_parser('gui', help='Launch graphical user interface')

    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Create app instance
    app = CryptoWalletMixer()
    
    # Execute command
    try:
        if args.command == 'init':
            app.init_platform_wallet(args.currency)

        elif args.command == 'generate':
            app.generate_wallets(args.currency, args.count)

        elif args.command == 'list':
            app.list_wallets(args.currency)

        elif args.command == 'distribute':
            app.create_distribution_plan(
                args.currency,
                args.amount,
                args.wallets,
                randomize=not args.no_randomize
            )

        elif args.command == 'export':
            app.export_addresses(args.currency, args.output)

        elif args.command == 'gui':
            if not has_gui:
                print("❌ GUI dependencies not available. Please install tkinter or run on a system with GUI support.")
                sys.exit(1)

            # Launch GUI with improved error handling
            launch_gui()

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
