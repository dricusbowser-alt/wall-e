# Usage Guide - Crypto Wallet Mixer

This guide provides detailed instructions on how to use the Crypto Wallet Mixer.

You can use the tool in two ways:
- **Command Line Interface (CLI)**: `python main.py [command]`
- **Graphical User Interface (GUI)**: `python main.py gui` (CLI recommended for macOS users)

## ⚠️ Important Security Notice

- **Never share your private keys or mnemonic phrases**
- **Always backup your wallet data** (stored in `~/.crypto-wallet-mixer/`)
- **Test on testnet first** before using real funds
- **Use at your own risk** - ensure compliance with local laws

## Installation

### Step 1: Clone and Setup

```bash
cd ~/crypto-wallet-mixer

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Verify Installation

```bash
python main.py --help
```

## Basic Workflow

### 1. Initialize Platform Wallet

Create the main receiving wallet for a cryptocurrency:

```bash
python main.py init --currency ETH
```

This will:
- Generate a new wallet with a unique mnemonic phrase
- Display the wallet address and mnemonic
- Save the wallet securely to `~/.crypto-wallet-mixer/`

**Example Output:**
```
============================================================
Initializing Platform Wallet for ETH
============================================================

✅ Platform wallet created successfully!

Currency: ETH
Address:  0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb0
Mnemonic: abandon abandon abandon abandon abandon abandon...

⚠️  IMPORTANT: Save your mnemonic phrase securely!
⚠️  Never share your private keys or mnemonic with anyone!
```

### 2. Generate Distribution Wallets

Generate multiple independent wallets for distributing funds:

```bash
python main.py generate --currency ETH --count 10
```

This creates 10 separate wallets, each with:
- Unique mnemonic phrase
- Unique private key
- Unique address

**Why multiple wallets?**
Each wallet appears completely independent, making it difficult to trace that they're all controlled by the same person.

### 3. View Your Wallets

```bash
python main.py list
```

Or for a specific currency:

```bash
python main.py list --currency ETH
```

### 4. Create Distribution Plan

Plan how to distribute funds across generated wallets:

```bash
# Distribute 1.0 ETH across 10 wallets with randomization
python main.py distribute --currency ETH --amount 1.0 --wallets 10
```

This will:
- Calculate randomized amounts for each wallet
- Generate random delays between transactions
- Estimate transaction fees
- Display a complete distribution plan

**Example Output:**
```
============================================================
DISTRIBUTION SIMULATION - ETH
============================================================
Total Amount: 1.0 ETH
Number of Wallets: 10
Total Time: 18420 seconds (307.0 minutes)

Transactions:

Transaction 1:
  → To: 0x1a2b3c...ef4d5e6f
  → Amount: 0.15234567 ETH
  → Delay: 2145 seconds
  → Cumulative Time: 35.8 minutes
...
```

### 5. Export Addresses

Export all wallet addresses to a file:

```bash
python main.py export --currency ETH --output eth_addresses.txt
```

## Advanced Usage

### Bitcoin Wallet

```bash
# Initialize Bitcoin platform wallet
python main.py init --currency BTC

# Generate Bitcoin distribution wallets
python main.py generate --currency BTC --count 20

# Create distribution plan
python main.py distribute --currency BTC --amount 0.5 --wallets 20
```

### Disable Randomization

If you want equal distribution without randomization:

```bash
python main.py distribute --currency ETH --amount 1.0 --wallets 10 --no-randomize
```

## Privacy Best Practices

### 1. Amount Randomization
Always use randomization to avoid patterns:
```bash
# Good: Randomized amounts
python main.py distribute --currency ETH --amount 1.0 --wallets 10

# Risky: Equal amounts (creates pattern)
python main.py distribute --currency ETH --amount 1.0 --wallets 10 --no-randomize
```

### 2. Timing Distribution
The tool automatically adds random delays (60-3600 seconds) between transactions to avoid timing analysis attacks.

### 3. Wallet Independence
Each generated wallet has:
- Unique mnemonic (not derived from same seed)
- No on-chain connection to other wallets
- Can be used independently

### 4. Number of Wallets
More wallets = better privacy, but higher fees:
- **Minimum**: 5-10 wallets
- **Recommended**: 10-20 wallets
- **Maximum**: Limited only by transaction costs

## Understanding the Output

### Distribution Plan

When you create a distribution plan, you'll see:

1. **Total Amount**: The amount you want to distribute
2. **Estimated Fees**: Transaction costs for all distributions
3. **Amount After Fees**: What recipients actually receive
4. **Transaction List**: 
   - Wallet addresses (truncated for privacy)
   - Amount sent to each
   - Delay before transaction
   - Cumulative time

### Fee Estimates

The tool estimates fees based on:
- **Ethereum**: ~21000 gas at 30 gwei
- **Bitcoin**: ~250 bytes at 10 sat/byte

Actual fees vary based on network conditions.

## Data Storage

All wallet data is stored in:
```
~/.crypto-wallet-mixer/
├── config.json          # Platform wallets and generated wallets
└── wallets/             # Additional wallet data
```

### Backup Your Data

**CRITICAL**: Backup this directory regularly!

```bash
# Create backup
tar -czf crypto-wallet-backup-$(date +%Y%m%d).tar.gz ~/.crypto-wallet-mixer/

# Restore backup
tar -xzf crypto-wallet-backup-20250104.tar.gz -C ~/
```

## Limitations

This is a **simulation and educational tool**. To use with real blockchain transactions, you would need to:

1. **Integrate Web3 Provider**: Connect to Ethereum/Bitcoin networks
2. **Fund Platform Wallet**: Send real crypto to platform wallet
3. **Implement Transaction Signing**: Sign and broadcast transactions
4. **Handle Gas/Fees**: Manage transaction fees dynamically
5. **Error Handling**: Handle network errors, nonce management, etc.

## Example Workflow

Complete example from start to finish:

```bash
# 1. Setup
python main.py init --currency ETH

# 2. Generate wallets
python main.py generate --currency ETH --count 15

# 3. View what was created
python main.py list --currency ETH

# 4. Plan distribution
python main.py distribute --currency ETH --amount 2.5 --wallets 15

# 5. Export addresses for reference
python main.py export --currency ETH --output my_eth_addresses.txt
```

## Troubleshooting

### "No platform wallet found"
Initialize a platform wallet first:
```bash
python main.py init --currency ETH
```

### "No generated wallets found"
Generate distribution wallets:
```bash
python main.py generate --currency ETH --count 10
```

### Import errors
Activate virtual environment and install dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Next Steps

To use this with real transactions:

1. Study Web3.py documentation for Ethereum
2. Study BitcoinLib or similar for Bitcoin
3. Implement transaction signing and broadcasting
4. Test thoroughly on testnet
5. Consider using Tor or VPN for additional privacy
6. Understand gas price optimization
7. Implement proper error handling

## Security Reminders

- ✅ Backup wallet data regularly
- ✅ Use strong passphrases for encryption
- ✅ Test on testnet first
- ✅ Understand transaction fees
- ✅ Keep software updated
- ❌ Never share private keys
- ❌ Never commit wallet files to git
- ❌ Never use on untrusted computers
