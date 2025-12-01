# PLDG Token-Gated DApp with py-libp2p

A decentralized application that integrates py-libp2p networking with token-gated subscription access using ERC-20 tokens.

## Project Overview

This project demonstrates:
- **Token-gated access**: Users must hold PPT tokens to access premium features
- **py-libp2p integration**: Peer-to-peer networking for decentralized communication
- **Smart contract**: ERC-20 token with subscription logic
- **Backend service**: Python service that validates token ownership via libp2p
- **Frontend**: Web interface to interact with the service

## Architecture

```
┌─────────────┐
│   Frontend  │ (React/Web3)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Backend   │ (Python + py-libp2p)
│  Service    │
└──────┬──────┘
       │
       ├──► Ethereum/Filecoin (Token Contract)
       └──► libp2p Network (P2P Communication)
```

## Project Structure

```
PLDG/
├── contracts/          # Solidity smart contracts
├── backend/            # Python backend with py-libp2p
├── frontend/           # React frontend application
├── scripts/            # Deployment and utility scripts
└── docs/               # Documentation

```

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.9+
- Hardhat
- MetaMask or Web3 wallet

### 1. Install Dependencies

**Smart Contracts:**
```bash
cd contracts
npm install
```

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 2. Deploy Token Contract

```bash
cd contracts
npx hardhat run scripts/deploy.js --network <network>
```

### 3. Start Backend Service

```bash
cd backend
python main.py
```

### 4. Start Frontend

```bash
cd frontend
npm start
```

## Token-Gated Access Flow

1. User connects wallet to frontend
2. Frontend checks token balance via smart contract
3. User requests access to premium service
4. Backend validates token ownership via blockchain query
5. If valid, backend grants access via libp2p connection
6. User can access premium features

## Features

- ✅ ERC-20 token with subscription model
- ✅ Token balance validation
- ✅ py-libp2p peer-to-peer networking
- ✅ Web3 wallet integration
- ✅ Token-gated API endpoints
- ✅ Real-time access control

## Development

See individual README files in each directory for detailed setup instructions.

## License

MIT

