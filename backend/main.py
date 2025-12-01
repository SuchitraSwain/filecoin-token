#!/usr/bin/env python3
"""
PLDG Backend Service
Token-gated access control using py-libp2p and Web3
"""

import json
import os
import secrets
import threading
from typing import Optional, Dict, Any
from flask import Flask, request, jsonify
from flask_cors import CORS
from web3 import Web3
from dotenv import load_dotenv
import trio
from libp2p import new_host
from libp2p.crypto.secp256k1 import create_new_key_pair
from libp2p.custom_types import TProtocol
from libp2p.network.stream.net_stream import INetStream
from libp2p.network.stream.exceptions import StreamEOF
from libp2p.utils.address_validation import get_available_interfaces

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
CONTRACT_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "user", "type": "address"}],
        "name": "hasActiveSubscription",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "user", "type": "address"}],
        "name": "hasMinimumBalance",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "user", "type": "address"}],
        "name": "getSubscriptionExpiry",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "account", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    }
]

# Environment variables
RPC_URL = os.getenv("RPC_URL", "http://localhost:8545")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS", "")
LIBP2P_PORT = int(os.getenv("LIBP2P_PORT", "9000"))

# Initialize Web3
w3 = Web3(Web3.HTTPProvider(RPC_URL))

# libp2p configuration
PROTOCOL_ID = TProtocol("/pldg/1.0.0")
libp2p_host = None
libp2p_initialized = False
libp2p_thread = None


async def handle_stream(stream: INetStream):
    """Handle individual libp2p stream"""
    try:
        peer_id = stream.muxed_conn.peer_id
        print(f"Received libp2p connection from {peer_id}")
        
        # Read message
        MAX_READ_LEN = 2**32 - 1
        data = await stream.read(MAX_READ_LEN)
        message = json.loads(data.decode())
        
        # Process token-gated request
        if message.get("type") == "access_request":
            user_address = message.get("address")
            if user_address:
                has_access = check_token_access_sync(user_address)
                response = {
                    "type": "access_response",
                    "granted": has_access,
                    "address": user_address
                }
                await stream.write(json.dumps(response).encode())
        
        await stream.close()
    except StreamEOF:
        print("Stream closed by remote peer")
    except Exception as e:
        print(f"Error handling stream: {e}")


async def run_libp2p_node():
    """Run libp2p node with trio"""
    global libp2p_host, libp2p_initialized
    
    try:
        # Create host
        secret = secrets.token_bytes(32)
        host = new_host(key_pair=create_new_key_pair(secret))
        libp2p_host = host
        
        listen_addr = get_available_interfaces(LIBP2P_PORT)
        
        async with host.run(listen_addrs=listen_addr), trio.open_nursery() as nursery:
            # Start peer-store cleanup
            nursery.start_soon(host.get_peerstore().start_cleanup_task, 60)
            
            # Set stream handler
            host.set_stream_handler(PROTOCOL_ID, handle_stream)
            
            peer_id = host.get_id().to_string()
            print(f"libp2p node initialized. Peer ID: {peer_id}")
            print("Listening on:")
            for addr in listen_addr:
                print(f"  {addr}/p2p/{peer_id}")
            
            libp2p_initialized = True
            print("libp2p node ready for connections")
            
            # Keep running
            await trio.sleep_forever()
            
    except Exception as e:
        print(f"Error in libp2p node: {e}")
        libp2p_initialized = False


def start_libp2p_thread():
    """Start libp2p node in a separate thread"""
    global libp2p_thread
    libp2p_thread = threading.Thread(target=lambda: trio.run(run_libp2p_node), daemon=True)
    libp2p_thread.start()


def get_contract():
    """Get contract instance"""
    if not CONTRACT_ADDRESS:
        raise ValueError("CONTRACT_ADDRESS not set in environment")
    
    return w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=CONTRACT_ABI)




def check_token_access_sync(user_address: str) -> bool:
    """Synchronous version for Flask routes"""
    try:
        contract = get_contract()
        user_address = Web3.to_checksum_address(user_address)
        
        has_subscription = contract.functions.hasActiveSubscription(user_address).call()
        has_balance = contract.functions.hasMinimumBalance(user_address).call()
        
        return has_subscription or has_balance
    except Exception as e:
        print(f"Error checking token access: {e}")
        return False


# Flask Routes

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "libp2p_initialized": libp2p_initialized,
        "web3_connected": w3.is_connected()
    })


@app.route("/api/check-access", methods=["POST"])
def check_access():
    """Check if user has token-gated access"""
    data = request.json
    user_address = data.get("address")
    
    if not user_address:
        return jsonify({"error": "Address required"}), 400
    
    try:
        has_access = check_token_access_sync(user_address)
        
        # Get additional info
        contract = get_contract()
        user_address = Web3.to_checksum_address(user_address)
        balance = contract.functions.balanceOf(user_address).call()
        expiry = contract.functions.getSubscriptionExpiry(user_address).call()
        
        return jsonify({
            "has_access": has_access,
            "address": user_address,
            "balance": str(balance),
            "subscription_expiry": expiry
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/subscription-status", methods=["GET"])
def subscription_status():
    """Get subscription status for a user"""
    user_address = request.args.get("address")
    
    if not user_address:
        return jsonify({"error": "Address required"}), 400
    
    try:
        contract = get_contract()
        user_address = Web3.to_checksum_address(user_address)
        
        has_subscription = contract.functions.hasActiveSubscription(user_address).call()
        has_balance = contract.functions.hasMinimumBalance(user_address).call()
        balance = contract.functions.balanceOf(user_address).call()
        expiry = contract.functions.getSubscriptionExpiry(user_address).call()
        
        return jsonify({
            "address": user_address,
            "has_active_subscription": has_subscription,
            "has_minimum_balance": has_balance,
            "balance": str(balance),
            "subscription_expiry": expiry,
            "has_access": has_subscription or has_balance
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/premium-content", methods=["GET"])
def premium_content():
    """Token-gated premium content endpoint"""
    user_address = request.args.get("address")
    
    if not user_address:
        return jsonify({"error": "Address required"}), 400
    
    has_access = check_token_access_sync(user_address)
    
    if not has_access:
        return jsonify({
            "error": "Access denied",
            "message": "You need to hold PPT tokens to access this content"
        }), 403
    
    # Return premium content
    return jsonify({
        "content": "This is premium content only accessible with PPT tokens!",
        "features": [
            "Advanced libp2p networking",
            "Token-gated access control",
            "Decentralized coordination"
        ],
        "access_granted": True
    })


@app.route("/api/libp2p-info", methods=["GET"])
def libp2p_info():
    """Get libp2p node information"""
    if not libp2p_host:
        return jsonify({"error": "libp2p node not initialized"}), 500
    
    try:
        peer_id = libp2p_host.get_id().to_string()
        addrs = [str(addr) for addr in libp2p_host.get_addrs()]
        
        return jsonify({
            "peer_id": peer_id,
            "addresses": addrs,
            "port": LIBP2P_PORT,
            "protocol": "/pldg/1.0.0"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    # Start libp2p node in background thread
    print("Starting libp2p node...")
    start_libp2p_thread()
    
    # Give libp2p a moment to initialize
    import time
    time.sleep(2)
    
    print("\n" + "="*50)
    print("PLDG Backend Service")
    print("="*50)
    print(f"Flask API: http://localhost:5000")
    print(f"libp2p node: listening on port {LIBP2P_PORT}")
    print(f"Web3 connected: {w3.is_connected()}")
    print(f"Contract address: {CONTRACT_ADDRESS or 'Not set'}")
    print("="*50 + "\n")
    
    # Run Flask app
    app.run(host="0.0.0.0", port=5000, debug=True)

