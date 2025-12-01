# Deployment Guide

## Step-by-Step Deployment Instructions

### 1. Deploy Smart Contract

#### Prerequisites
- Node.js 18+
- Hardhat installed
- Wallet with testnet tokens (for gas)

#### Steps

1. **Navigate to contracts directory:**
```bash
cd contracts
```

2. **Install dependencies:**
```bash
npm install
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your private key and RPC URLs
```

4. **Deploy to local network (for testing):**
```bash
# Start local Hardhat node in one terminal
npx hardhat node

# Deploy in another terminal
npx hardhat run scripts/deploy.js --network localhost
```

5. **Deploy to Filecoin (FEVM):**
```bash
npx hardhat run scripts/deploy.js --network filecoin
```

6. **Save the contract address** - you'll need it for backend and frontend configuration.

### 2. Configure Backend

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with:
# - RPC_URL (blockchain RPC endpoint)
# - CONTRACT_ADDRESS (from step 1)
# - LIBP2P_PORT (default: 9000)
```

5. **Start backend service:**
```bash
python main.py
```

The backend will:
- Start Flask API on port 5000
- Initialize libp2p node on port 9000
- Connect to blockchain to check token balances

### 3. Configure Frontend

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with:
# - REACT_APP_API_URL (backend URL, default: http://localhost:5000)
# - REACT_APP_CONTRACT_ADDRESS (from step 1)
```

4. **Start frontend:**
```bash
npm start
```

The frontend will open at http://localhost:3000

### 4. Testing the Integration

1. **Connect Wallet:**
   - Open the frontend in browser
   - Click "Connect Wallet"
   - Approve MetaMask connection

2. **Check Token Balance:**
   - The app will automatically check your token balance
   - If you have tokens, you'll see your balance

3. **Activate Subscription:**
   - Click "Activate Subscription" (requires minimum 1000 PPTFIL)
   - Approve the transaction in MetaMask

4. **Access Premium Content:**
   - Click "Access Premium Content"
   - If you have active subscription or minimum balance, you'll see the content

### 5. Network-Specific Instructions

#### Filecoin FEVM
- RPC URL: `https://api.node.glif.io/rpc/v1`
- Chain ID: 314
- Get testnet FIL from: https://faucet.calibration.fildev.network/

#### Ethereum Sepolia
- RPC URL: Use Infura or Alchemy
- Chain ID: 11155111
- Get testnet ETH from: https://sepoliafaucet.com/

#### Local Hardhat Network
- RPC URL: `http://localhost:8545`
- Chain ID: 1337
- Automatically funded accounts available

## Troubleshooting

### Contract deployment fails
- Check you have sufficient gas tokens
- Verify RPC URL is correct
- Ensure private key is set in .env

### Backend can't connect to blockchain
- Verify RPC_URL is accessible
- Check contract address is correct
- Ensure contract is deployed on the same network

### Frontend can't connect to backend
- Check backend is running on port 5000
- Verify CORS is enabled in backend
- Check REACT_APP_API_URL in frontend .env

### libp2p initialization fails
- Check port 9000 is not in use
- Verify firewall settings
- Check network connectivity

## Production Deployment

For production deployment:

1. **Use production RPC endpoints**
2. **Enable HTTPS for frontend and backend**
3. **Set up proper CORS policies**
4. **Use environment-specific configuration**
5. **Enable contract verification on block explorers**
6. **Set up monitoring and logging**
7. **Use multi-sig wallets for contract ownership**

