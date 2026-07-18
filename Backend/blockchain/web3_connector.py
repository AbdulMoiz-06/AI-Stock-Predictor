"""
Web3 Connector - Blockchain interaction layer
Handles connection to Ethereum network and smart contract operations via Alchemy
"""

import sys
import os
from typing import Optional, Dict, Any

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from web3 import Web3
from config import ALCHEMY_URL, PRIVATE_KEY, CONTRACT_ADDRESS

# ============================================================================
# SMART CONTRACT ABI (Application Binary Interface)
# This is the interface to interact with PredictionRegistry.sol
# ============================================================================

CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "string", "name": "ticker", "type": "string"},
            {"internalType": "string", "name": "signal", "type": "string"},
            {"internalType": "uint256", "name": "confidence", "type": "uint256"},
            {"internalType": "bytes32", "name": "dataHash", "type": "bytes32"}
        ],
        "name": "storePrediction",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint256", "name": "id", "type": "uint256"}
        ],
        "name": "getPrediction",
        "outputs": [
            {"internalType": "uint256", "name": "", "type": "uint256"},
            {"internalType": "string", "name": "", "type": "string"},
            {"internalType": "string", "name": "", "type": "string"},
            {"internalType": "uint256", "name": "", "type": "uint256"},
            {"internalType": "bytes32", "name": "", "type": "bytes32"},
            {"internalType": "uint256", "name": "", "type": "uint256"},
            {"internalType": "address", "name": "", "type": "address"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getTotalPredictions",
        "outputs": [
            {"internalType": "uint256", "name": "", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "string", "name": "ticker", "type": "string"}
        ],
        "name": "getLatestPredictionForTicker",
        "outputs": [
            {"internalType": "uint256", "name": "", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# ============================================================================
# WEB3 CONNECTOR CLASS
# ============================================================================

class Web3Connector:
    """
    Manages all blockchain operations via Web3.py
    Handles:
    - Connection to Ethereum network via Alchemy RPC
    - Transaction signing and submission
    - Smart contract interaction
    - Data verification
    """
    
    def __init__(self):
        """Initialize Web3 connection and contract instance"""
        self.w3 = None
        self.contract = None
        self.account = None
        self.connected = False
        
        try:
            self._initialize_connection()
        except Exception as e:
            print(f"Warning: Web3 initialization failed: {e}")
            print(f"Blockchain features will be limited")
    
    def _initialize_connection(self):
        """Initialize Web3 connection and smart contract"""
        try:
            # Connect to Ethereum network via Alchemy
            self.w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))
            
            # Verify connection
            if not self.w3.is_connected():
                raise Exception(f"Cannot connect to Alchemy: {ALCHEMY_URL}")
            
            self.connected = True
            print(f"✓ Connected to network: {self.w3.eth.chain_id}")
            
            # Load smart contract
            if not Web3.is_address(CONTRACT_ADDRESS):
                raise ValueError(f"Invalid contract address: {CONTRACT_ADDRESS}")
            
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(CONTRACT_ADDRESS),
                abi=CONTRACT_ABI
            )
            
            print(f"✓ Smart contract loaded: {CONTRACT_ADDRESS}")
            
            # Load account from private key
            if not PRIVATE_KEY:
                print(f"⚠️  Warning: PRIVATE_KEY not set - read-only mode")
                self.account = None
            else:
                self.account = self.w3.eth.account.from_key(PRIVATE_KEY)
                print(f"✓ Account loaded: {self.account.address}")
        
        except Exception as e:
            self.connected = False
            print(f"❌ Web3 initialization error: {e}")
            raise
    
    def is_connected(self) -> bool:
        """Check if Web3 is connected to blockchain"""
        try:
            if self.w3 is None:
                return False
            return self.w3.is_connected()
        except:
            return False
    
    def store_prediction_on_chain(
        self,
        ticker: str,
        signal: str,
        confidence: int,
        data_hash: str
    ) -> Dict[str, Any]:
        """
        Store a prediction on the blockchain
        
        Args:
            ticker (str): Stock ticker symbol
            signal (str): BUY/SELL/NEUTRAL
            confidence (int): Confidence 0-100
            data_hash (str): SHA-256 hash of prediction data
        
        Returns:
            dict: Transaction result with status and hash
        """
        
        try:
            if not self.is_connected():
                return {"success": False, "error": "Not connected to blockchain"}
            
            if not self.account:
                return {"success": False, "error": "Account not configured (PRIVATE_KEY missing)"}
            
            if not all([ticker, signal, confidence is not None]):
                return {"success": False, "error": "Missing required parameters"}
            
            if confidence < 0 or confidence > 100:
                return {"success": False, "error": "Confidence must be 0-100"}
            
            # Convert string hash to bytes32
            if len(data_hash) == 64:  # Hex string
                data_hash_bytes = bytes.fromhex(data_hash)
            else:
                return {"success": False, "error": f"Invalid hash format (expected 64 hex chars)"}
            
            print(f"\n[Blockchain] Submitting: {ticker} {signal} ({confidence}%)")
            
            # Build transaction
            tx = self.contract.functions.storePrediction(
                ticker,
                signal,
                confidence,
                data_hash_bytes
            ).build_transaction({
                'from': self.account.address,
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price,
                'chainId': self.w3.eth.chain_id,
            })
            
            # Sign and send transaction
            signed_tx = self.w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
            
            tx_hash_hex = tx_hash.hex()
            print(f"[Blockchain] Transaction sent: {tx_hash_hex[:16]}...")
            
            # Wait for receipt (optional - can be removed for async)
            try:
                receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
                
                if receipt['status'] == 1:
                    print(f"[Blockchain] ✓ Transaction confirmed in block {receipt['blockNumber']}")
                    return {
                        "success": True,
                        "tx_hash": tx_hash_hex,
                        "block_number": receipt['blockNumber'],
                        "gas_used": receipt['gasUsed']
                    }
                else:
                    print(f"[Blockchain] ✗ Transaction failed")
                    return {
                        "success": False,
                        "error": "Transaction reverted on chain",
                        "tx_hash": tx_hash_hex
                    }
            
            except Exception as timeout_error:
                # Transaction sent but not yet confirmed
                print(f"[Blockchain] Transaction pending: {tx_hash_hex}")
                return {
                    "success": True,
                    "tx_hash": tx_hash_hex,
                    "status": "pending",
                    "message": "Transaction sent, waiting for confirmation"
                }
        
        except Exception as e:
            error_msg = str(e)
            print(f"[Blockchain] ✗ Error: {error_msg[:100]}")
            return {
                "success": False,
                "error": error_msg
            }
    
    def get_prediction_by_id(self, prediction_id: int) -> Dict[str, Any]:
        """
        Retrieve prediction from blockchain by ID
        
        Args:
            prediction_id (int): Prediction ID on chain
        
        Returns:
            dict: Prediction data or error
        """
        
        try:
            if not self.is_connected():
                return {"success": False, "error": "Not connected"}
            
            data = self.contract.functions.getPrediction(prediction_id).call()
            
            return {
                "success": True,
                "data": {
                    "id": data[0],
                    "ticker": data[1],
                    "signal": data[2],
                    "confidence": data[3],
                    "hash": data[4].hex(),
                    "timestamp": data[5],
                    "submitter": data[6]
                }
            }
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_total_predictions(self) -> int:
        """Get total number of predictions on blockchain"""
        try:
            if not self.is_connected():
                return 0
            return self.contract.functions.getTotalPredictions().call()
        except:
            return 0
    
    def get_prediction_from_contract(self, ticker: str) -> Dict[str, Any]:
        """Get latest prediction for a ticker from contract"""
        try:
            if not self.is_connected():
                return {"success": False, "error": "Not connected"}
            
            pred_id = self.contract.functions.getLatestPredictionForTicker(ticker).call()
            
            if pred_id == 0:
                return {"success": False, "error": f"No predictions for {ticker}"}
            
            return self.get_prediction_by_id(pred_id)
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_transaction_receipt(self, tx_hash: str) -> Optional[Dict]:
        """Get transaction receipt from blockchain"""
        try:
            if not self.is_connected():
                return None
            
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return receipt
        
        except:
            return None
    
    def verify_hash_on_chain(self, prediction_id: int, expected_hash: str) -> bool:
        """
        Verify that a hash matches the one stored on blockchain
        
        Args:
            prediction_id (int): Prediction ID
            expected_hash (str): Hash to verify (64 hex chars)
        
        Returns:
            bool: True if hash matches
        """
        
        try:
            if not self.is_connected():
                return False
            
            result = self.get_prediction_by_id(prediction_id)
            
            if not result.get("success"):
                return False
            
            chain_hash = result["data"]["hash"]
            return chain_hash.lower() == expected_hash.lower()
        
        except:
            return False
    
    def estimate_gas(self, ticker: str, signal: str, confidence: int, data_hash: str) -> int:
        """Estimate gas cost for storing prediction"""
        try:
            if not self.is_connected():
                return 0
            
            if len(data_hash) == 64:
                data_hash_bytes = bytes.fromhex(data_hash)
            else:
                return 0
            
            gas_estimate = self.contract.functions.storePrediction(
                ticker,
                signal,
                confidence,
                data_hash_bytes
            ).estimate_gas({'from': self.account.address if self.account else '0x0'})
            
            return gas_estimate
        
        except:
            return 0


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

_connector = None

def get_web3_connector() -> Web3Connector:
    """Get or create global Web3 connector instance"""
    global _connector
    if _connector is None:
        _connector = Web3Connector()
    return _connector


# ============================================================================
# TEST SECTION
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("TESTING WEB3 CONNECTOR")
    print("="*60)
    
    # Test 1: Initialize connector
    print("\n[TEST 1] Initializing Web3 connector...")
    try:
        connector = Web3Connector()
        print(f"  Connected: {connector.is_connected()}")
        if connector.is_connected():
            print(f"  ✓ Successfully initialized")
        else:
            print(f"  ⚠️  Not connected - check ALCHEMY_URL")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 2: Contract information
    print("\n[TEST 2] Checking contract...")
    try:
        connector = Web3Connector()
        if connector.is_connected():
            total = connector.get_total_predictions()
            print(f"  Total predictions on chain: {total}")
            print(f"  Contract address: {CONTRACT_ADDRESS}")
            print(f"  ✓ Contract accessible")
        else:
            print(f"  ⚠️  Cannot access contract - not connected")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 3: Account check
    print("\n[TEST 3] Checking account...")
    try:
        connector = Web3Connector()
        if connector.account:
            print(f"  Account: {connector.account.address}")
            print(f"  ✓ Account ready for transactions")
        else:
            print(f"  ℹ️  No account configured (read-only mode)")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 4: Gas estimation
    print("\n[TEST 4] Estimating gas for prediction...")
    try:
        connector = Web3Connector()
        if connector.is_connected() and connector.account:
            test_hash = "a" * 64
            gas = connector.estimate_gas("TEST", "BUY", 75, test_hash)
            if gas > 0:
                print(f"  Estimated gas: {gas}")
                print(f"  ✓ Gas estimation successful")
            else:
                print(f"  ℹ️  Gas estimation returned 0")
        else:
            print(f"  ℹ️  Skipping - not fully connected")
    except Exception as e:
        print(f"  ℹ️  Gas estimation not available: {str(e)[:50]}")
    
    # Test 5: Retrieve existing prediction
    print("\n[TEST 5] Retrieving prediction from chain...")
    try:
        connector = Web3Connector()
        if connector.is_connected():
            total = connector.get_total_predictions()
            if total > 0:
                result = connector.get_prediction_by_id(1)
                if result['success']:
                    pred = result['data']
                    print(f"  Prediction #1: {pred['ticker']} - {pred['signal']}")
                    print(f"  ✓ Retrieved successfully")
                else:
                    print(f"  ℹ️  Could not retrieve: {result.get('error')}")
            else:
                print(f"  ℹ️  No predictions on chain yet")
        else:
            print(f"  ⚠️  Not connected")
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    print("\n" + "="*60)
    print("WEB3 CONNECTOR TESTS COMPLETE")
    print("="*60 + "\n")
