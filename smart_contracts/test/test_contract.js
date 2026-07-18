const { expect } = require("chai");
const hre = require("hardhat");

describe("PredictionRegistry", function () {

  let contract;
  let owner;
  let otherAccount;

  // Deploy fresh contract before each test
  beforeEach(async function () {
    [owner, otherAccount] = await hre.ethers.getSigners();
    const PredictionRegistry = await hre.ethers.getContractFactory("PredictionRegistry");
    contract = await PredictionRegistry.deploy();
  });

  // Test 1 - Check owner is set correctly
  it("Should set correct owner on deployment", async function () {
    const contractOwner = await contract.getOwner();
    expect(contractOwner).to.equal(owner.address);
  });

  // Test 2 - Check initial prediction count is zero
  it("Should start with zero predictions", async function () {
    const count = await contract.getTotalPredictions();
    expect(count).to.equal(0);
  });

  // Test 3 - Store a prediction and check count increases
  it("Should store prediction and increase count", async function () {
    const ticker     = "AAPL";
    const signal     = "BUY";
    const confidence = 82;
    const dataHash   = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("test_prediction_data"));

    await contract.storePrediction(ticker, signal, confidence, dataHash);

    const count = await contract.getTotalPredictions();
    expect(count).to.equal(1);
  });

  // Test 4 - Check stored prediction data is correct
  it("Should store correct prediction data", async function () {
    const ticker     = "TSLA";
    const signal     = "SELL";
    const confidence = 75;
    const dataHash   = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("tsla_prediction"));

    await contract.storePrediction(ticker, signal, confidence, dataHash);

    const prediction = await contract.getPrediction(1);
    expect(prediction.ticker).to.equal(ticker);
    expect(prediction.signal).to.equal(signal);
    expect(prediction.confidence).to.equal(confidence);
    expect(prediction.dataHash).to.equal(dataHash);
  });

  // Test 5 - Verify prediction with correct hash
it("Should verify prediction with correct hash", async function () {
    const dataHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("verify_test"));

    await contract.storePrediction("GOOGL", "BUY", 90, dataHash);

    // Use staticCall to get return value
    const isValid = await contract.verifyPrediction.staticCall(1, dataHash);
    expect(isValid).to.equal(true);
});

  // Test 6 - Reject verification with wrong hash
  it("Should reject prediction with wrong hash", async function () {
    const correctHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("correct_data"));
    const wrongHash   = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("wrong_data"));

    await contract.storePrediction("MSFT", "NEUTRAL", 60, correctHash);

    // Use staticCall to get return value
    const isValid = await contract.verifyPrediction.staticCall(1, wrongHash);
    expect(isValid).to.equal(false);
});

  // Test 7 - Check prediction exists function
  it("Should correctly check if prediction exists", async function () {
    const dataHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("exists_test"));
    await contract.storePrediction("NVDA", "BUY", 88, dataHash);

    expect(await contract.predictionExists(1)).to.equal(true);
    expect(await contract.predictionExists(99)).to.equal(false);
  });

  // Test 8 - Store multiple predictions
  it("Should store multiple predictions correctly", async function () {
    const hash1 = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("prediction_1"));
    const hash2 = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("prediction_2"));
    const hash3 = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("prediction_3"));

    await contract.storePrediction("AAPL", "BUY", 82, hash1);
    await contract.storePrediction("TSLA", "SELL", 74, hash2);
    await contract.storePrediction("GOOGL", "NEUTRAL", 61, hash3);

    const count = await contract.getTotalPredictions();
    expect(count).to.equal(3);
  });

  // Test 9 - Reject empty ticker
  it("Should reject empty ticker", async function () {
    const dataHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("test"));
    await expect(
      contract.storePrediction("", "BUY", 80, dataHash)
    ).to.be.revertedWith("Ticker cannot be empty");
  });

  // Test 10 - Reject confidence over 100
  it("Should reject confidence over 100", async function () {
    const dataHash = hre.ethers.keccak256(hre.ethers.toUtf8Bytes("test"));
    await expect(
      contract.storePrediction("AAPL", "BUY", 101, dataHash)
    ).to.be.revertedWith("Confidence must be 0-100");
  });

});