// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract PredictionRegistry {

    // Single prediction structure
    struct Prediction {
        uint256 id;
        string ticker;
        string signal;
        uint256 confidence;
        bytes32 dataHash;
        uint256 timestamp;
        address submitter;
    }

    // Store all predictions
    mapping(uint256 => Prediction) public predictions;

    // Total prediction count
    uint256 public predictionCount;

    // Contract owner
    address public owner;

    // Event fired when prediction is stored
    event PredictionStored(
        uint256 indexed id,
        string ticker,
        string signal,
        uint256 confidence,
        bytes32 dataHash,
        uint256 timestamp,
        address submitter
    );

    // Event fired when prediction is verified
    event PredictionVerified(
        uint256 indexed id,
        bool isValid
    );

    // Set contract owner on deployment
    constructor() {
        owner = msg.sender;
    }

    // Only owner can call this
    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner can call this");
        _;
    }

    // Store new prediction on blockchain
    function storePrediction(
        string memory ticker,
        string memory signal,
        uint256 confidence,
        bytes32 dataHash
    ) public returns (uint256) {

        // Validate inputs
        require(bytes(ticker).length > 0, "Ticker cannot be empty");
        require(bytes(signal).length > 0, "Signal cannot be empty");
        require(confidence <= 100, "Confidence must be 0-100");

        // Increment count
        predictionCount++;

        // Save prediction
        predictions[predictionCount] = Prediction({
            id: predictionCount,
            ticker: ticker,
            signal: signal,
            confidence: confidence,
            dataHash: dataHash,
            timestamp: block.timestamp,
            submitter: msg.sender
        });

        // Fire event
        emit PredictionStored(
            predictionCount,
            ticker,
            signal,
            confidence,
            dataHash,
            block.timestamp,
            msg.sender
        );

        return predictionCount;
    }

    // Verify if prediction hash matches stored hash
    function verifyPrediction(
        uint256 predictionId,
        bytes32 hashToVerify
    ) public returns (bool) {

        // Check prediction exists
        require(predictionId > 0 && predictionId <= predictionCount, "Prediction not found");

        // Compare hashes
        bool isValid = predictions[predictionId].dataHash == hashToVerify;

        // Fire event
        emit PredictionVerified(predictionId, isValid);

        return isValid;
    }

    // Get single prediction details
    function getPrediction(uint256 predictionId)
        public
        view
        returns (
            uint256 id,
            string memory ticker,
            string memory signal,
            uint256 confidence,
            bytes32 dataHash,
            uint256 timestamp,
            address submitter
        )
    {
        require(predictionId > 0 && predictionId <= predictionCount, "Prediction not found");

        Prediction memory p = predictions[predictionId];
        return (
            p.id,
            p.ticker,
            p.signal,
            p.confidence,
            p.dataHash,
            p.timestamp,
            p.submitter
        );
    }

    // Get total number of predictions stored
    function getTotalPredictions() public view returns (uint256) {
        return predictionCount;
    }

    // Check if prediction exists
    function predictionExists(uint256 predictionId) public view returns (bool) {
        return predictionId > 0 && predictionId <= predictionCount;
    }

    // Get contract owner address
    function getOwner() public view returns (address) {
        return owner;
    }
}