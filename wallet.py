"""
Wallet generation and management for multiple cryptocurrencies
"""
import os
import secrets
from typing import Dict, List, Tuple
from mnemonic import Mnemonic
from bip32 import BIP32
import hashlib
from ecdsa import SigningKey, SECP256k1
from web3 import Web3

class WalletGenerator:
    """Generates wallets for various cryptocurrencies"""
    
    def __init__(self):
        self.mnemo = Mnemonic("english")
    
    def generate_mnemonic(self) -> str:
        """Generate a BIP39 mnemonic phrase"""
        return self.mnemo.generate(strength=256)
    
    def mnemonic_to_seed(self, mnemonic: str, passphrase: str = "") -> bytes:
        """Convert mnemonic to seed"""
        return self.mnemo.to_seed(mnemonic, passphrase)
    
    def generate_ethereum_wallet(self, mnemonic: str = None) -> Dict[str, str]:
        """
        Generate an Ethereum wallet
        Returns: {address, private_key, mnemonic}
        """
        if mnemonic is None:
            mnemonic = self.generate_mnemonic()
        
        seed = self.mnemonic_to_seed(mnemonic)
        bip32_ctx = BIP32.from_seed(seed)
        
        # ETH derivation path: m/44'/60'/0'/0/0
        derived_key = bip32_ctx.get_privkey_from_path("m/44'/60'/0'/0/0")
        
        # Create Web3 account
        account = Web3().eth.account.from_key(derived_key)
        
        return {
            "address": account.address,
            "private_key": derived_key.hex(),
            "mnemonic": mnemonic,
            "currency": "ETH"
        }
    
    def generate_bitcoin_wallet(self, mnemonic: str = None) -> Dict[str, str]:
        """
        Generate a Bitcoin wallet
        Returns: {address, private_key, mnemonic}
        """
        if mnemonic is None:
            mnemonic = self.generate_mnemonic()
        
        seed = self.mnemonic_to_seed(mnemonic)
        bip32_ctx = BIP32.from_seed(seed)
        
        # BTC derivation path: m/44'/0'/0'/0/0
        derived_key = bip32_ctx.get_privkey_from_path("m/44'/0'/0'/0/0")
        pubkey = bip32_ctx.get_pubkey_from_path("m/44'/0'/0'/0/0")
        
        # Generate P2PKH address
        address = self._pubkey_to_p2pkh_address(pubkey)
        
        return {
            "address": address,
            "private_key": derived_key.hex(),
            "mnemonic": mnemonic,
            "currency": "BTC"
        }
    
    def _pubkey_to_p2pkh_address(self, pubkey: bytes) -> str:
        """Convert public key to Bitcoin P2PKH address"""
        # SHA256 hash
        sha256_hash = hashlib.sha256(pubkey).digest()
        
        # RIPEMD160 hash
        ripemd160 = hashlib.new('ripemd160')
        ripemd160.update(sha256_hash)
        pubkey_hash = ripemd160.digest()
        
        # Add version byte (0x00 for mainnet)
        versioned_hash = b'\x00' + pubkey_hash
        
        # Double SHA256 for checksum
        checksum = hashlib.sha256(hashlib.sha256(versioned_hash).digest()).digest()[:4]
        
        # Combine and encode
        address_bytes = versioned_hash + checksum
        
        # Base58 encode
        return self._base58_encode(address_bytes)
    
    def _base58_encode(self, data: bytes) -> str:
        """Base58 encoding"""
        alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
        
        # Convert bytes to integer
        num = int.from_bytes(data, 'big')
        
        if num == 0:
            return alphabet[0]
        
        encoded = ""
        while num > 0:
            num, remainder = divmod(num, 58)
            encoded = alphabet[remainder] + encoded
        
        # Add '1' for each leading zero byte
        for byte in data:
            if byte == 0:
                encoded = alphabet[0] + encoded
            else:
                break
        
        return encoded
    
    def generate_multiple_wallets(self, currency: str, count: int) -> List[Dict[str, str]]:
        """
        Generate multiple independent wallets for a currency
        Each wallet has a unique mnemonic for maximum privacy
        """
        wallets = []
        
        for i in range(count):
            if currency.upper() == "ETH":
                wallet = self.generate_ethereum_wallet()
            elif currency.upper() == "BTC":
                wallet = self.generate_bitcoin_wallet()
            else:
                raise ValueError(f"Unsupported currency: {currency}")
            
            wallet["index"] = i
            wallets.append(wallet)
        
        return wallets
    
    def generate_wallet(self, currency: str, mnemonic: str = None) -> Dict[str, str]:
        """Generate a single wallet for the specified currency"""
        currency = currency.upper()
        
        if currency == "ETH":
            return self.generate_ethereum_wallet(mnemonic)
        elif currency == "BTC":
            return self.generate_bitcoin_wallet(mnemonic)
        else:
            raise ValueError(f"Unsupported currency: {currency}")


class WalletManager:
    """Manages platform and generated wallets"""
    
    def __init__(self, config):
        self.config = config
        self.generator = WalletGenerator()
    
    def create_platform_wallet(self, currency: str) -> Dict[str, str]:
        """Create the main platform wallet"""
        wallet = self.generator.generate_wallet(currency)
        
        self.config.add_platform_wallet(
            currency=currency,
            address=wallet["address"],
            private_key=wallet["private_key"],
            mnemonic=wallet.get("mnemonic")
        )
        
        return wallet
    
    def generate_distribution_wallets(self, currency: str, count: int) -> List[Dict[str, str]]:
        """Generate multiple wallets for distribution"""
        wallets = self.generator.generate_multiple_wallets(currency, count)
        
        for wallet in wallets:
            self.config.add_generated_wallet(currency, {
                "address": wallet["address"],
                "private_key": wallet["private_key"],
                "mnemonic": wallet.get("mnemonic"),
                "index": wallet["index"]
            })
        
        return wallets
    
    def get_all_wallets(self, currency: str) -> Dict[str, any]:
        """Get all wallets for a currency"""
        return {
            "platform_wallet": self.config.get_platform_wallet(currency),
            "generated_wallets": self.config.get_generated_wallets(currency)
        }
