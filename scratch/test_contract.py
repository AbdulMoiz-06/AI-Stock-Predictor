from web3 import Web3
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'Backend'))

from config import ALCHEMY_URL, CONTRACT_ADDRESS

CONTRACT_ABI = [
    {
        "inputs": [],
        "name": "getTotalPredictions",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def test_contract():
    print(f"Connecting to: {ALCHEMY_URL}")
    w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))
    if not w3.is_connected():
        print("Connection failed.")
        return

    print(f"Contract: {CONTRACT_ADDRESS}")
    contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=CONTRACT_ABI)
    
    try:
        total = contract.functions.getTotalPredictions().call()
        print(f"Total Predictions: {total}")
    except Exception as e:
        print(f"Error calling contract: {e}")

if __name__ == "__main__":
    test_contract()
