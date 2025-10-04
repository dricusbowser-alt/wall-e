"""
Transaction distribution system for obfuscating fund origins
"""
import random
from typing import List, Dict, Tuple, Any, TypedDict, cast
from decimal import Decimal, ROUND_DOWN
from datetime import datetime

class Transaction(TypedDict):
    wallet_index: int
    wallet_address: str
    amount: float
    delay_seconds: int
    cumulative_delay: int
    estimated_time: float

class DistributionPlan(TypedDict):
    currency: str
    total_amount: float
    num_wallets: int
    transactions: List[Transaction]
    total_delay: int
    created_at: str

class TransactionDistributor:
    """Handles distribution of funds across multiple wallets"""

    def __init__(self, config: Any) -> None:
        self.config = config
    
    def calculate_distribution(
        self,
        total_amount: float,
        num_wallets: int,
        randomize: bool = True,
        min_amount: float = 0.001
    ) -> List[Tuple[int, float]]:
        """
        Calculate how to distribute funds across wallets

        Args:
            total_amount: Total amount to distribute
            num_wallets: Number of wallets to distribute to
            randomize: Whether to randomize amounts (recommended for privacy)
            min_amount: Minimum amount per wallet

        Returns:
            List of (wallet_index, amount) tuples
        """
        if total_amount <= 0:
            raise ValueError("Total amount must be positive")

        if num_wallets <= 0:
            raise ValueError("Number of wallets must be positive")

        if min_amount * num_wallets > total_amount:
            raise ValueError("Total amount too small for minimum distribution")

        distributions: List[Tuple[int, float]] = []
        
        if randomize:
            # Generate random weights
            weights = [random.random() for _ in range(num_wallets)]
            total_weight = sum(weights)
            
            # Normalize weights to sum to total_amount
            remaining = total_amount
            
            for i in range(num_wallets - 1):
                # Calculate proportional amount
                proportion = weights[i] / total_weight
                amount = total_amount * proportion
                
                # Ensure minimum amount
                amount = max(amount, min_amount)
                
                # Round to 8 decimal places (standard for crypto)
                amount = float(Decimal(str(amount)).quantize(
                    Decimal('0.00000001'), 
                    rounding=ROUND_DOWN
                ))
                
                distributions.append((i, amount))
                remaining -= amount
            
            # Give remainder to last wallet
            remaining = float(Decimal(str(remaining)).quantize(
                Decimal('0.00000001'), 
                rounding=ROUND_DOWN
            ))
            distributions.append((num_wallets - 1, remaining))
        else:
            # Equal distribution
            amount_per_wallet = total_amount / num_wallets
            amount_per_wallet = float(Decimal(str(amount_per_wallet)).quantize(
                Decimal('0.00000001'), 
                rounding=ROUND_DOWN
            ))
            
            for i in range(num_wallets):
                distributions.append((i, amount_per_wallet))
        
        return distributions
    
    def generate_transaction_timing(
        self,
        num_transactions: int,
        min_delay: int = 60,
        max_delay: int = 3600,
        randomize: bool = True
    ) -> List[int]:
        """
        Generate delays between transactions for privacy
        
        Args:
            num_transactions: Number of transactions
            min_delay: Minimum delay in seconds
            max_delay: Maximum delay in seconds
            randomize: Whether to randomize delays
        
        Returns:
            List of delays in seconds
        """
        if not randomize:
            return [min_delay] * num_transactions

        delays: List[int] = []
        for _ in range(num_transactions):
            delay = random.randint(min_delay, max_delay)
            delays.append(delay)

        return delays
    
    def create_distribution_plan(
        self,
        currency: str,
        total_amount: float,
        wallet_addresses: List[str],
        randomize_amounts: bool = True,
        randomize_timing: bool = True,
        min_amount: float = 0.001,
        min_delay: int = 60,
        max_delay: int = 3600
    ) -> DistributionPlan:
        """
        Create a complete distribution plan
        
        Returns:
            Dictionary with distribution details
        """
        num_wallets = len(wallet_addresses)
        
        # Calculate amount distribution
        distributions = self.calculate_distribution(
            total_amount,
            num_wallets,
            randomize=randomize_amounts,
            min_amount=min_amount
        )
        
        # Generate timing
        delays = self.generate_transaction_timing(
            num_wallets,
            min_delay=min_delay,
            max_delay=max_delay,
            randomize=randomize_timing
        )
        
        # Shuffle order for additional privacy
        if randomize_amounts:
            indices = list(range(num_wallets))
            random.shuffle(indices)
        else:
            indices = list(range(num_wallets))
        
        # Create transaction plan
        transactions: List[Transaction] = []
        cumulative_delay = 0
        
        for idx in indices:
            wallet_idx, amount = distributions[idx]
            delay = delays[idx]
            cumulative_delay += delay
            
            transactions.append({
                "wallet_index": wallet_idx,
                "wallet_address": wallet_addresses[wallet_idx],
                "amount": amount,
                "delay_seconds": delay,
                "cumulative_delay": cumulative_delay,
                "estimated_time": datetime.now().timestamp() + cumulative_delay
            })
        
        plan = cast(DistributionPlan, {
            "currency": currency,
            "total_amount": total_amount,
            "num_wallets": num_wallets,
            "transactions": transactions,
            "total_delay": cumulative_delay,
            "created_at": datetime.now().isoformat()
        })

        return plan
    
    def simulate_distribution(self, plan: DistributionPlan) -> None:
        """
        Simulate the distribution (for testing/demonstration)
        This would be replaced with actual blockchain transactions
        """
        print(f"\n{'='*60}")
        print(f"DISTRIBUTION SIMULATION - {plan['currency']}")
        print(f"{'='*60}")
        print(f"Total Amount: {plan['total_amount']} {plan['currency']}")
        print(f"Number of Wallets: {plan['num_wallets']}")
        print(f"Total Time: {plan['total_delay']} seconds ({plan['total_delay']/60:.1f} minutes)")
        print(f"\nTransactions:\n")
        
        for i, tx in enumerate(plan['transactions'], 1):
            print(f"Transaction {i}:")
            print(f"  → To: {tx['wallet_address'][:10]}...{tx['wallet_address'][-8:]}")
            print(f"  → Amount: {tx['amount']} {plan['currency']}")
            print(f"  → Delay: {tx['delay_seconds']} seconds")
            print(f"  → Cumulative Time: {tx['cumulative_delay']/60:.1f} minutes")
            print()
        
        # Record in transaction history
        self.config.add_transaction({
            "plan": plan,
            "status": "simulated",
            "timestamp": datetime.now().isoformat()
        })
    
    def get_transaction_history(self) -> List[Dict[str, Any]]:
        """Get all transaction history"""
        return self.config.config.get("transaction_history", [])


class FeeEstimator:
    """Estimates transaction fees for different networks"""
    
    @staticmethod
    def estimate_ethereum_fee(gas_price_gwei: float = 30) -> float:
        """
        Estimate Ethereum transaction fee
        Standard transfer is ~21000 gas
        """
        gas_limit = 21000
        gas_price_eth = gas_price_gwei / 1e9
        fee = gas_limit * gas_price_eth
        return fee
    
    @staticmethod
    def estimate_bitcoin_fee(tx_size_bytes: int = 250, fee_rate_sat_byte: float = 10) -> float:
        """
        Estimate Bitcoin transaction fee
        Average transaction is ~250 bytes
        """
        fee_satoshis = tx_size_bytes * fee_rate_sat_byte
        fee_btc = fee_satoshis / 1e8
        return fee_btc
    
    @staticmethod
    def calculate_total_fees(currency: str, num_transactions: int) -> float:
        """Calculate total fees for distribution"""
        if currency.upper() == "ETH":
            return FeeEstimator.estimate_ethereum_fee() * num_transactions
        elif currency.upper() == "BTC":
            return FeeEstimator.estimate_bitcoin_fee() * num_transactions
        else:
            return 0.0
