# Crypto Wallet Mixer

A privacy-focused cryptocurrency wallet system that allows you to receive crypto and distribute it across multiple generated wallets, making it difficult to trace transactions back to a single source.

## ⚠️ Legal Disclaimer

This tool is for **educational purposes only**. Users are responsible for compliance with all applicable laws and regulations in their jurisdiction. The use of this software for illegal activities, money laundering, or tax evasion is strictly prohibited.

## Features

- **Multi-Currency Support**: Works with Bitcoin, Ethereum, and other major cryptocurrencies
- **Wallet Generation**: Automatically generate multiple unique wallet addresses
- **Transaction Distribution**: Split and distribute funds across multiple wallets with randomized amounts
- **Privacy Protection**: Makes transaction patterns harder to analyze
- **HD Wallet Support**: Uses BIP32/BIP44 hierarchical deterministic wallets

## How It Works

1. **Platform Wallet**: Create a main receiving wallet for incoming crypto
2. **Generate Sub-Wallets**: Automatically generate multiple unique wallet addresses
3. **Distribution**: Split incoming funds across generated wallets with varying amounts and timing
4. **Obfuscation**: Each wallet appears independent with no obvious connection

## Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd crypto-wallet-mixer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## macOS Notes

**Important:** The GUI is only available via `python main.py gui`. Direct execution of `python gui.py` will fail due to macOS Tkinter compatibility issues. The CLI commands work reliably on all platforms.

## Usage

### Command Line Interface

#### Initialize the Platform Wallet

```bash
python main.py init --currency BTC
```

#### Generate Multiple Wallets

```bash
python main.py generate --count 10 --currency BTC
```

#### Distribute Funds

```bash
python main.py distribute --amount 1.0 --currency BTC --wallets 10
```

#### View Wallet Information

```bash
python main.py list
```

#### Export Addresses

```bash
python main.py export --currency BTC --output addresses.txt
```

### Graphical User Interface (GUI)

Launch the user-friendly GUI application:

```bash
python main.py gui
```

**MAC OS COMPATIBILITY NOTE**: The GUI has known compatibility issues on macOS due to Tkinter limitations. If you encounter errors like "this isn't a Tk applicationNULL main window", the CLI interface will work reliably. The CLI commands provide full functionality equivalent to the GUI.

The GUI provides an intuitive tabbed interface for all wallet management functions when available.

## Security Considerations

- **Private Keys**: Never share your private keys or mnemonic phrases
- **Backup**: Always backup your wallet data securely
- **Test First**: Use testnet before real transactions
- **Legal Compliance**: Ensure compliance with local regulations
- **Timing Analysis**: Consider adding random delays between transactions
- **Amount Variation**: Use random distribution amounts to avoid patterns

## Architecture

```
crypto-wallet-mixer/
├── main.py              # CLI interface
├── wallet.py            # Wallet generation and management
├── transaction.py       # Transaction distribution logic
├── config.py            # Configuration management
├── utils.py             # Helper functions
└── requirements.txt     # Dependencies
```

## Supported Cryptocurrencies

- Bitcoin (BTC)
- Ethereum (ETH)
- Litecoin (LTC)
- And more through library support

## Contributing

Contributions are welcome! Please ensure all code follows ethical guidelines and includes appropriate warnings about legal compliance.

## License

MIT License - See LICENSE file for details
