# Quick Start Guide

Get your PLDG token-gated dapp running in 5 minutes!

## Prerequisites Check

```bash
# Check Node.js (need 18+)
node --version

# Check Python (need 3.9+)
python3 --version

# Check if you have MetaMask installed in your browser
```

## Step 1: Install Dependencies

Run the setup script:

```bash
cd ~/Documents/PLDG
./scripts/setup.sh
```

Or manually:

```bash
# Contracts
cd contracts && npm install && cd ..

# Backend
cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && cd ..

# Frontend
cd frontend && npm install && cd ..
```

## Step 2: Deploy Token Contract (Local Testing)

### Option A: Local Hardhat Network (Recommended for Testing)

1. **Start local Hardhat node:**
```bash
cd contracts
npx hardhat node
# Keep this terminal open!
```

2. **In a new terminal, deploy the contract:**
```bash
cd contracts
npx hardhat run scripts/deploy.js --network localhost
```

3. **Copy the contract address** from the output (e.g., `0x5FbDB2315678afecb367f032d93F642f64180aa3`)

### Option B: Filecoin FEVM (Production-like)

1. **Set up environment:**
```bash
cd contracts
cp .env.example .env
# Edit .env with your private key and Filecoin RPC URL
```

2. **Deploy:**
```bash
npx hardhat run scripts/deploy.js --network filecoin
```

## Step 3: Configure Backend

```bash
cd backend
cp .env.example .env
```

Edit `.env`:
```env
RPC_URL=http://localhost:8545  # For local Hardhat
# OR
RPC_URL=https://api.node.glif.io/rpc/v1  # For Filecoin

CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3  # Your deployed address
LIBP2P_PORT=9000
```

## Step 4: Configure Frontend

```bash
cd frontend
cp .env.example .env
```

Edit `.env`:
```env
REACT_APP_API_URL=http://localhost:5000
REACT_APP_CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3  # Your deployed address
```

## Step 5: Start Services

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

You should see:
```
libp2p node initialized. Listening on: ...
Backend service started!
Flask API: http://localhost:5000
libp2p node: listening on port 9000
```

### Terminal 2: Frontend
```bash
cd frontend
npm start
```

The browser should open at `http://localhost:3000`

## Step 6: Test the Application

1. **Connect Wallet:**
   - Click "Connect Wallet" in the frontend
   - Approve MetaMask connection
   - Make sure you're on the correct network (localhost:8545 for Hardhat)

2. **Get Test Tokens:**
   - If using local Hardhat, the deployer account already has tokens
   - Transfer some tokens to your MetaMask account:
   ```bash
   # In Hardhat console or via script
   npx hardhat console --network localhost
   # Then transfer tokens to your address
   ```

3. **Activate Subscription:**
   - You need at least 1000 PPTFIL tokens
   - Click "Activate Subscription"
   - Approve the transaction in MetaMask

4. **Access Premium Content:**
   - Click "Access Premium Content"
   - You should see the premium content if you have access!

## Troubleshooting

### "Cannot connect to backend"
- Make sure backend is running on port 5000
- Check `REACT_APP_API_URL` in frontend `.env`

### "Contract not found"
- Verify contract address is correct
- Make sure you're on the right network (localhost for Hardhat)
- Check RPC_URL in backend `.env`

### "libp2p initialization failed"
- Check if port 9000 is available
- Try changing `LIBP2P_PORT` in backend `.env`

### "Insufficient balance"
- Make sure you have at least 1000 PPTFIL tokens
- Transfer tokens from deployer account if using local Hardhat

## Next Steps

- Read `docs/ARCHITECTURE.md` for system design
- Read `docs/DEPLOYMENT.md` for production deployment
- Customize the token contract in `contracts/contracts/PPTFilecoin.sol`
- Extend the backend API in `backend/main.py`
- Customize the frontend UI in `frontend/src/App.js`

## Development Tips

- Use Hardhat console for testing: `npx hardhat console --network localhost`
- Check backend logs for API requests
- Use browser DevTools to debug frontend
- Test libp2p connections between multiple nodes

Happy coding! 🚀

