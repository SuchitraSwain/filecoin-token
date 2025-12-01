const hre = require("hardhat");

async function main() {
  console.log("Deploying PPTFilecoin token...");
  
  const [deployer] = await hre.ethers.getSigners();
  console.log("Deploying with account:", deployer.address);
  
  const balance = await hre.ethers.provider.getBalance(deployer.address);
  console.log("Account balance:", hre.ethers.formatEther(balance), "ETH");
  
  // Deploy contract
  const PPTFilecoin = await hre.ethers.getContractFactory("PPTFilecoin");
  const pptToken = await PPTFilecoin.deploy();
  
  await pptToken.waitForDeployment();
  const address = await pptToken.getAddress();
  
  console.log("PPTFilecoin deployed to:", address);
  console.log("Token name:", await pptToken.name());
  console.log("Token symbol:", await pptToken.symbol());
  console.log("Total supply:", hre.ethers.formatEther(await pptToken.totalSupply()), "PPTFIL");
  
  // Verify contract on Etherscan (if on supported network)
  if (hre.network.name !== "hardhat" && hre.network.name !== "localhost") {
    console.log("\nWaiting for block confirmations...");
    await pptToken.deploymentTransaction()?.wait(5);
    
    try {
      await hre.run("verify:verify", {
        address: address,
        constructorArguments: [],
      });
      console.log("Contract verified on Etherscan!");
    } catch (error) {
      console.log("Verification failed:", error.message);
    }
  }
  
  // Save deployment info
  const deploymentInfo = {
    network: hre.network.name,
    contractAddress: address,
    deployer: deployer.address,
    timestamp: new Date().toISOString(),
  };
  
  console.log("\nDeployment Info:");
  console.log(JSON.stringify(deploymentInfo, null, 2));
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });

