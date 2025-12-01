import React, { useState, useEffect } from 'react';
import './App.css';
import Web3 from 'web3';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';
const CONTRACT_ADDRESS = process.env.REACT_APP_CONTRACT_ADDRESS || '';

function App() {
  const [account, setAccount] = useState(null);
  const [web3, setWeb3] = useState(null);
  const [tokenBalance, setTokenBalance] = useState('0');
  const [hasAccess, setHasAccess] = useState(false);
  const [subscriptionStatus, setSubscriptionStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // ERC-20 ABI (minimal)
  const ERC20_ABI = [
    {
      constant: true,
      inputs: [{ name: '_owner', type: 'address' }],
      name: 'balanceOf',
      outputs: [{ name: 'balance', type: 'uint256' }],
      type: 'function',
    },
    {
      constant: false,
      inputs: [],
      name: 'activateSubscription',
      outputs: [],
      type: 'function',
    },
  ];

  const connectWallet = async () => {
    try {
      if (window.ethereum) {
        const web3Instance = new Web3(window.ethereum);
        await window.ethereum.request({ method: 'eth_requestAccounts' });
        const accounts = await web3Instance.eth.getAccounts();
        
        setWeb3(web3Instance);
        setAccount(accounts[0]);
        setError(null);
      } else {
        setError('Please install MetaMask or another Web3 wallet');
      }
    } catch (err) {
      setError('Failed to connect wallet: ' + err.message);
    }
  };

  const checkTokenBalance = async () => {
    if (!web3 || !account || !CONTRACT_ADDRESS) return;

    try {
      const contract = new web3.eth.Contract(ERC20_ABI, CONTRACT_ADDRESS);
      const balance = await contract.methods.balanceOf(account).call();
      const formattedBalance = web3.utils.fromWei(balance, 'ether');
      setTokenBalance(formattedBalance);
    } catch (err) {
      setError('Failed to check token balance: ' + err.message);
    }
  };

  const checkAccess = async () => {
    if (!account) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/check-access`, {
        address: account,
      });
      
      setHasAccess(response.data.has_access);
      setSubscriptionStatus(response.data);
    } catch (err) {
      setError('Failed to check access: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const activateSubscription = async () => {
    if (!web3 || !account || !CONTRACT_ADDRESS) return;

    setLoading(true);
    try {
      const contract = new web3.eth.Contract(ERC20_ABI, CONTRACT_ADDRESS);
      await contract.methods.activateSubscription().send({ from: account });
      
      // Refresh status after activation
      setTimeout(() => {
        checkAccess();
        checkTokenBalance();
      }, 2000);
    } catch (err) {
      setError('Failed to activate subscription: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const accessPremiumContent = async () => {
    if (!account) return;

    setLoading(true);
    try {
      const response = await axios.get(`${API_URL}/api/premium-content`, {
        params: { address: account },
      });
      
      alert('Premium Content:\n' + JSON.stringify(response.data, null, 2));
    } catch (err) {
      if (err.response?.status === 403) {
        alert('Access Denied: You need to hold PPT tokens to access this content');
      } else {
        setError('Failed to access premium content: ' + err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (account) {
      checkTokenBalance();
      checkAccess();
    }
  }, [account]);

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>PLDG Token-Gated DApp</h1>
          <p>Access premium features with PPT Filecoin tokens</p>
        </header>

        <div className="card">
          {!account ? (
            <div className="connect-section">
              <h2>Connect Your Wallet</h2>
              <p>Connect your Web3 wallet to get started</p>
              <button onClick={connectWallet} className="btn btn-primary">
                Connect Wallet
              </button>
            </div>
          ) : (
            <div className="wallet-section">
              <div className="wallet-info">
                <h2>Wallet Connected</h2>
                <p className="address">{account}</p>
              </div>

              <div className="token-info">
                <h3>Token Balance</h3>
                <p className="balance">{tokenBalance} PPTFIL</p>
                <button onClick={checkTokenBalance} className="btn btn-secondary">
                  Refresh Balance
                </button>
              </div>

              <div className="subscription-section">
                <h3>Subscription Status</h3>
                {subscriptionStatus && (
                  <div className="status-details">
                    <p>
                      Active Subscription:{' '}
                      <span className={subscriptionStatus.has_active_subscription ? 'success' : 'error'}>
                        {subscriptionStatus.has_active_subscription ? 'Yes' : 'No'}
                      </span>
                    </p>
                    <p>
                      Minimum Balance:{' '}
                      <span className={subscriptionStatus.has_minimum_balance ? 'success' : 'error'}>
                        {subscriptionStatus.has_minimum_balance ? 'Yes' : 'No'}
                      </span>
                    </p>
                    <p>
                      Access Granted:{' '}
                      <span className={hasAccess ? 'success' : 'error'}>
                        {hasAccess ? 'Yes' : 'No'}
                      </span>
                    </p>
                  </div>
                )}
                
                <div className="actions">
                  <button 
                    onClick={checkAccess} 
                    className="btn btn-secondary"
                    disabled={loading}
                  >
                    Check Access
                  </button>
                  <button 
                    onClick={activateSubscription} 
                    className="btn btn-primary"
                    disabled={loading}
                  >
                    Activate Subscription
                  </button>
                </div>
              </div>

              <div className="premium-section">
                <h3>Premium Content</h3>
                <p>Access token-gated premium features</p>
                <button 
                  onClick={accessPremiumContent} 
                  className="btn btn-premium"
                  disabled={loading}
                >
                  Access Premium Content
                </button>
              </div>
            </div>
          )}

          {error && (
            <div className="error-message">
              <p>{error}</p>
            </div>
          )}

          {loading && (
            <div className="loading">
              <p>Loading...</p>
            </div>
          )}
        </div>

        <footer className="footer">
          <p>Built with py-libp2p, Web3, and React</p>
        </footer>
      </div>
    </div>
  );
}

export default App;

