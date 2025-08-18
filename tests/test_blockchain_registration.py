#!/usr/bin/env python3
"""
Test direct blockchain product registration
"""

import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from app.services.blockchain_service import BlockchainService
import asyncio
import hashlib
import time

async def test_blockchain_registration():
    """Test direct blockchain product registration"""
    
    print(" Testing Direct Blockchain Product Registration...")
    print("-" * 50)
    
    try:
        # Create blockchain service
        print("1. Creating BlockchainService instance...")
        blockchain_service = BlockchainService()
        
        print("2. Initializing blockchain service...")
        await blockchain_service.initialize()
        
        print("3. Testing connection...")
        is_connected = await blockchain_service.is_connected()
        print(f"   Connected: {is_connected}")
        
        if is_connected:
            print("4. Getting network info...")
            network_info = await blockchain_service.get_network_info()
            print(f"   Network Info: {network_info}")
            
            print("5. Testing product registration on blockchain...")
            
            # Test data
            product_name = "Test Blockchain Product"
            product_description = "A test product registered directly on blockchain"
            manufacturing_date = int(time.time())
            batch_number = f"BATCH-{int(time.time())}"
            category = "electronics"
            qr_code_hash = hashlib.sha256(f"TEST-{int(time.time())}".encode()).hexdigest()
            wallet_address = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
            private_key = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
            
            print(f"Product Name: {product_name}")
            print(f"QR Code Hash: {qr_code_hash}")
            print(f"Wallet Address: {wallet_address}")
            
            # Register product on blockchain
            result = await blockchain_service.register_product(
                product_name=product_name,
                product_description=product_description,
                manufacturing_date=manufacturing_date,
                batch_number=batch_number,
                category=category,
                qr_code_hash=qr_code_hash,
                wallet_address=wallet_address,
                private_key=private_key
            )
            
            if result.get("success"):
                print(" Product registered on blockchain successfully!")
                print(f"   Blockchain ID: {result.get('blockchain_id')}")
                print(f"   Transaction Hash: {result.get('transaction_hash')}")
                print(f"   Block Number: {result.get('block_number')}")
                
                # Test getting the product from blockchain
                print("\n6. Testing product retrieval from blockchain...")
                blockchain_id = result.get('blockchain_id')
                if blockchain_id:
                    product = await blockchain_service.get_product(blockchain_id)
                    if product:
                        print("Product retrieved from blockchain successfully!")
                        print(f"   Product Details: {product}")
                    else:
                        print("Failed to retrieve product from blockchain")
                
                # Test QR code verification
                print("\n7. Testing QR code verification...")
                qr_product = await blockchain_service.get_product_by_qr_code(qr_code_hash)
                if qr_product:
                    print("QR code verification successful!")
                    print(f"QR Product Details: {qr_product}")
                else:
                    print("QR code verification failed")
                    
            else:
                print(f"Blockchain registration failed: {result.get('error')}")
                
        else:
            print("Blockchain service not connected")
            
    except Exception as e:
        print(f"Error during blockchain registration: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_blockchain_registration())
