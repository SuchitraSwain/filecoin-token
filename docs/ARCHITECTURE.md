# Architecture Documentation

## System Overview

The PLDG token-gated dapp consists of three main components:

1. **Smart Contract** (Solidity) - Token contract with subscription logic
2. **Backend Service** (Python) - Token validation and libp2p networking
3. **Frontend** (React) - User interface and Web3 integration

## Component Details

### 1. Smart Contract (PPTFilecoin.sol)

**Location:** `contracts/contracts/PPTFilecoin.sol`

**Features:**
- ERC-20 standard token implementation
- EIP-2612 Permit for gasless approvals
- Burnable tokens
- Subscription management
- Minimum balance checking

**Key Functions:**
- `activateSubscription()` - Activate 30-day subscription
- `hasActiveSubscription(address)` - Check if user has active subscription
- `hasMinimumBalance(address)` - Check if user has minimum tokens (1000 PPTFIL)
- `getSubscriptionExpiry(address)` - Get subscription expiry timestamp

**Subscription Model:**
- Minimum balance: 1000 PPTFIL
- Subscription duration: 30 days
- Users can renew/extend subscriptions

### 2. Backend Service (main.py)

**Location:** `backend/main.py`

**Technologies:**
- Flask - REST API
- py-libp2p - Peer-to-peer networking
- Web3.py - Blockchain interaction

**API Endpoints:**
- `GET /health` - Health check
- `POST /api/check-access` - Check token-gated access
- `GET /api/subscription-status` - Get subscription details
- `GET /api/premium-content` - Token-gated content access
- `GET /api/libp2p-info` - Get libp2p node information

**libp2p Integration:**
- Initializes libp2p node on startup
- Listens for peer connections
- Handles token-gated access requests via libp2p streams
- Protocol: `/pldg/1.0.0`

**Token Validation Flow:**
1. Receive user address
2. Query smart contract for subscription status
3. Check minimum balance as fallback
4. Return access status

### 3. Frontend (React)

**Location:** `frontend/src/`

**Technologies:**
- React 18
- Web3.js - Blockchain interaction
- Axios - HTTP requests
- MetaMask integration

**Features:**
- Wallet connection
- Token balance display
- Subscription activation
- Access status checking
- Premium content access

**User Flow:**
1. User connects wallet
2. Frontend checks token balance
3. User can activate subscription
4. User can access premium content
5. Backend validates access via API

## Data Flow

```
User (Browser)
    │
    ├─► MetaMask (Wallet)
    │       │
    │       └─► Smart Contract (Blockchain)
    │               │
    │               └─► Token Balance/Subscription
    │
    └─► Frontend (React)
            │
            ├─► Backend API (Flask)
            │       │
            │       ├─► Smart Contract (Web3)
            │       │       └─► Token Validation
            │       │
            │       └─► libp2p Node
            │               └─► P2P Communication
            │
            └─► Premium Content
```

## Security Considerations

### Smart Contract
- Uses OpenZeppelin contracts (audited)
- Access control via Ownable
- No reentrancy vulnerabilities
- Safe math operations (Solidity 0.8.20)

### Backend
- Validates all user inputs
- Checks token ownership on-chain
- CORS enabled for frontend
- Error handling for failed requests

### Frontend
- No private keys stored
- All transactions via MetaMask
- API calls to validated backend
- User address verification

## Token-Gated Access Logic

Access is granted if **either**:
1. User has active subscription (subscription expiry > current time)
2. User has minimum balance (≥ 1000 PPTFIL)

This dual-check ensures:
- Users with subscriptions get access
- Users with sufficient tokens get access
- Flexibility for different use cases

## libp2p Protocol

**Protocol ID:** `/pldg/1.0.0`

**Message Format:**
```json
{
  "type": "access_request",
  "address": "0x..."
}
```

**Response Format:**
```json
{
  "type": "access_response",
  "granted": true/false,
  "address": "0x..."
}
```

## Future Enhancements

1. **Multi-chain support** - Deploy on multiple chains
2. **NFT integration** - Add NFT-based access
3. **Time-based subscriptions** - Different subscription tiers
4. **Governance** - Token holder voting
5. **Staking** - Lock tokens for enhanced access
6. **libp2p mesh** - Connect multiple nodes
7. **Decentralized storage** - Store content on IPFS/Filecoin

