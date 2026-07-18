const hre = require("hardhat");

async function main() {

  console.log("Starting deployment to Sepolia...");

  // Get deployer wallet info
  const [deployer] = await hre.ethers.getSigners();
  console.log("Deploying with wallet:", deployer.address);

  // Check wallet balance
  const balance = await hre.ethers.provider.getBalance(deployer.address);
  console.log("Wallet balance:", hre.ethers.formatEther(balance), "ETH");

  // Get contract factory
  const PredictionRegistry = await hre.ethers.getContractFactory("PredictionRegistry");

  // Deploy contract
  console.log("Deploying PredictionRegistry contract...");
  const contract = await PredictionRegistry.deploy();

  // Wait for deployment to complete
  await contract.waitForDeployment();

  // Get deployed contract address
  const contractAddress = await contract.getAddress();

  console.log("--------------------------------------------------");
  console.log("Contract deployed successfully!");
  console.log("Contract address:", contractAddress);
  console.log("--------------------------------------------------");
  console.log("Copy this address and paste in your .env file as:");
  console.log(`CONTRACT_ADDRESS=${contractAddress}`);
  console.log("--------------------------------------------------");
  console.log("View on Etherscan:");
  console.log(`https://sepolia.etherscan.io/address/${contractAddress}`);
  console.log("--------------------------------------------------");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error("Deployment failed:", error);
    process.exit(1);
  });