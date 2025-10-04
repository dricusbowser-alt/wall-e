# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

A privacy-focused educational cryptocurrency wallet mixer that allows distributing crypto across multiple generated wallets to obfuscate transaction patterns. **This is for EDUCATIONAL PURPOSES ONLY.**

## Setup and Common Commands

### Initial Setup
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Launch GUI
```bash
# Launch graphical interface (recommended for beginners)
python gui.py
# OR
python3 gui.py
```

### Common Commands (CLI)
```bash
# Initialize platform wallet for a currency
python main.py init --currency BTC
python main.py init --currency ETH

# Generate distribution wallets
python main.py generate --currency ETH --count 10

# Create distribution plan (simulated)
python main.py distribute --currency ETH --amount 1.0 --wallets 10
python main.py distribute --currency BTC --amount 0.5 --wallets 20 --no-randomize

# List all wallets
python main.py list
python main.py list --currency ETH

# Export wallet addresses
python main.py export --currency ETH --output addresses.txt

# Get help
python main.py --help
python main.py <command> --help
```

## Architecture Overview

### High-Level Structure

The application is organized into five main modules that work together:

1. **main.py** - CLI interface and orchestration
   - `CryptoWalletMixer` class coordinates all operations
   - Uses argparse for command-line interface
   - Subcommands: init, generate, list, distribute, export

2. **gui.py** - Graphical user interface (tkinter-based)
   - `CryptoWalletMixerGUI` class provides tabbed GUI
   - Five tabs: Initialize, Generate, Distribute, List, Export
   - User-friendly alternative to CLI with same functionality

3. **wallet.py** - Wallet generation and cryptography
   - `WalletGenerator` - Creates BIP32/BIP39 HD wallets for ETH and BTC
   - `WalletManager` - Manages platform and distribution wallets
   - Each wallet generated with unique mnemonic (not derived from same seed)

4. **transaction.py** - Transaction distribution logic
   - `TransactionDistributor` - Calculates randomized amounts and timing
   - `FeeEstimator` - Estimates gas/transaction fees
   - Creates distribution plans with privacy-focused randomization

5. **config.py** - Configuration persistence
   - `Config` class manages JSON-based storage
   - Stores platform wallets, generated wallets, transaction history
   - Default location: `~/.crypto-wallet-mixer/config.json`

### Key Design Patterns

**Wallet Independence for Privacy:**
- Each distribution wallet has a unique mnemonic phrase
- Wallets are NOT derived from a single seed
- No cryptographic relationship between wallets
- Makes it difficult to trace that wallets belong to same owner

**Randomization Strategy:**
- Amount distribution uses random weights (not equal splits)
- Transaction timing includes random delays (60-3600 seconds)
- Transaction order is shuffled
- Prevents pattern detection in blockchain analysis

**Simulation vs. Real Mode:**
- Currently operates in simulation mode only
- Generates valid wallet addresses but doesn't broadcast transactions
- Real implementation would require Web3.py (ETH) or BitcoinLib (BTC) integration
- Transaction signing and broadcasting not yet implemented

### Cryptocurrency Support

**Bitcoin (BTC):**
- Derivation path: `m/44'/0'/0'/0/0`
- Generates P2PKH addresses
- Fee estimation: ~250 bytes at 10 sat/byte

**Ethereum (ETH):**
- Derivation path: `m/44'/60'/0'/0/0`
- Generates standard Ethereum addresses (0x...)
- Fee estimation: 21000 gas at 30 gwei

### Data Flow

1. **Platform Wallet Initialization:** User initializes a main receiving wallet → WalletManager creates wallet → Config stores to JSON
2. **Distribution Wallet Generation:** User generates N wallets → WalletGenerator creates N unique wallets → Config appends to JSON
3. **Distribution Planning:** User creates plan → TransactionDistributor calculates randomized amounts/delays → Plan displayed and saved to history

## Important Security Notes

- **Storage Location:** All wallet data stored in `~/.crypto-wallet-mixer/` in home directory
- **Private Keys:** Stored in plaintext in config.json (NEVER commit to git)
- **Backup Critical:** Loss of config.json = loss of all wallet access
- **.gitignore:** Configured to exclude all wallet data, private keys, and config files
- **Mnemonic Phrases:** Each wallet's mnemonic is the recovery mechanism

## Testing and Development

**No automated tests currently exist.** To test:
```bash
# Test wallet creation
python main.py init --currency ETH

# Test wallet generation
python main.py generate --currency ETH --count 5

# Test distribution plan
python main.py distribute --currency ETH --amount 0.1 --wallets 5

# Verify data
cat ~/.crypto-wallet-mixer/config.json | python -m json.tool
```

## Known Limitations

- **Educational/Simulation Tool:** Does not perform actual blockchain transactions
- **No Web3 Integration:** Would need Web3.py for Ethereum or BitcoinLib for Bitcoin
- **No Transaction Broadcasting:** Cannot sign or broadcast real transactions
- **Limited Currencies:** Only BTC and ETH currently supported
- **No Fee Market Integration:** Uses static fee estimates instead of dynamic gas prices
- **No Error Recovery:** Limited error handling for network issues
