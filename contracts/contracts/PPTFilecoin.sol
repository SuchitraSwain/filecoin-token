// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Burnable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/draft-ERC20Permit.sol";

/**
 * @title PPTFilecoin
 * @dev ERC-20 token for PLDG project with subscription-based access control
 * 
 * Features:
 * - Standard ERC-20 functionality
 * - Permit approvals (EIP-2612) for gasless approvals
 * - Burnable tokens
 * - Ownable for admin functions
 * - Initial supply: 100,000,000 PPTFIL
 */
contract PPTFilecoin is ERC20, ERC20Burnable, ERC20Permit, Ownable {
    // Minimum token balance required for subscription access
    uint256 public constant MIN_SUBSCRIPTION_BALANCE = 1000 * 10**18; // 1000 PPTFIL
    
    // Subscription duration in seconds (30 days)
    uint256 public constant SUBSCRIPTION_DURATION = 30 days;
    
    // Mapping of user addresses to their subscription expiry
    mapping(address => uint256) public subscriptions;
    
    // Events
    event SubscriptionActivated(address indexed user, uint256 expiry);
    event SubscriptionRenewed(address indexed user, uint256 expiry);
    
    /**
     * @dev Constructor mints initial supply to deployer
     */
    constructor() 
        ERC20("PPT Filecoin", "PPTFIL") 
        ERC20Permit("PPT Filecoin")
        Ownable(msg.sender)
    {
        // Mint 100 million tokens to deployer
        _mint(msg.sender, 100000000 * 10**decimals());
    }
    
    /**
     * @dev Check if user has active subscription
     * @param user Address to check
     * @return bool True if user has active subscription
     */
    function hasActiveSubscription(address user) public view returns (bool) {
        return subscriptions[user] > block.timestamp;
    }
    
    /**
     * @dev Check if user has minimum balance for subscription
     * @param user Address to check
     * @return bool True if user has sufficient balance
     */
    function hasMinimumBalance(address user) public view returns (bool) {
        return balanceOf(user) >= MIN_SUBSCRIPTION_BALANCE;
    }
    
    /**
     * @dev Activate subscription for caller
     * Requires user to hold minimum balance
     */
    function activateSubscription() external {
        require(
            hasMinimumBalance(msg.sender),
            "PPTFilecoin: Insufficient balance for subscription"
        );
        
        uint256 newExpiry = block.timestamp + SUBSCRIPTION_DURATION;
        
        // If user already has active subscription, extend it
        if (subscriptions[msg.sender] > block.timestamp) {
            subscriptions[msg.sender] += SUBSCRIPTION_DURATION;
            emit SubscriptionRenewed(msg.sender, subscriptions[msg.sender]);
        } else {
            subscriptions[msg.sender] = newExpiry;
            emit SubscriptionActivated(msg.sender, newExpiry);
        }
    }
    
    /**
     * @dev Admin function to mint additional tokens
     * @param to Address to mint tokens to
     * @param amount Amount of tokens to mint
     */
    function mint(address to, uint256 amount) external onlyOwner {
        _mint(to, amount);
    }
    
    /**
     * @dev Get subscription expiry for a user
     * @param user Address to check
     * @return uint256 Timestamp of subscription expiry (0 if no subscription)
     */
    function getSubscriptionExpiry(address user) external view returns (uint256) {
        return subscriptions[user];
    }
}

