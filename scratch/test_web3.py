from web3 import Web3
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'Backend'))

from config import ALCHEMY_URL, CONTRACT_ADDRESS

def test_connection():
    print(f"Testing connection to: {ALCHEMY_URL}")
    w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))
    if w3.is_connected():
        print(f"✓ Connected! Chain ID: {w3.eth.chain_id}")
        return True
    else:
        print("❌ Connection failed.")
        return False

if __name__ == "__main__":
    test_connection()
