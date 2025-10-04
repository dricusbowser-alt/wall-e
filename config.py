"""
Configuration management for crypto wallet mixer
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional

class Config:
    """Manages application configuration"""
    
    def __init__(self, config_dir: Optional[str] = None):
        if config_dir is None:
            config_dir = os.path.join(os.path.expanduser("~"), ".crypto-wallet-mixer")

        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True, parents=True)
        
        self.config_file = self.config_dir / "config.json"
        self.wallets_dir = self.config_dir / "wallets"
        self.wallets_dir.mkdir(exist_ok=True)
        
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {
            "platform_wallets": {},
            "generated_wallets": {},
            "transaction_history": []
        }
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def add_platform_wallet(self, currency: str, address: str, private_key: str, mnemonic: Optional[str] = None) -> None:
        """Add a platform wallet"""
        self.config["platform_wallets"][currency] = {
            "address": address,
            "private_key": private_key,
            "mnemonic": mnemonic
        }
        self.save_config()

    def add_generated_wallet(self, currency: str, wallet_data: Dict[str, Any]) -> None:
        """Add a generated wallet"""
        if currency not in self.config["generated_wallets"]:
            self.config["generated_wallets"][currency] = []

        self.config["generated_wallets"][currency].append(wallet_data)
        self.save_config()

    def get_platform_wallet(self, currency: str) -> Dict[str, Any]:
        """Get platform wallet for currency"""
        return self.config["platform_wallets"].get(currency)

    def get_generated_wallets(self, currency: str) -> List[Dict[str, Any]]:
        """Get all generated wallets for currency"""
        return self.config["generated_wallets"].get(currency, [])

    def add_transaction(self, transaction_data: Dict[str, Any]) -> None:
        """Add transaction to history"""
        self.config["transaction_history"].append(transaction_data)
        self.save_config()
