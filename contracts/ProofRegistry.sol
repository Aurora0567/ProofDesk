// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract ProofRegistry {
    struct DeliveryProof {
        uint256 timestamp;
        address agentWallet;
        bytes32 paymentAmountHash;
        bytes32 evidenceBundleHash;
        bytes32 reportHash;
    }

    mapping(bytes32 => DeliveryProof) public proofs;

    event ProofSubmitted(
        bytes32 indexed taskId,
        address indexed agentWallet,
        bytes32 reportHash,
        bytes32 evidenceBundleHash,
        bytes32 paymentAmountHash
    );

    function submitProof(
        bytes32 taskId,
        bytes32 paymentAmountHash,
        bytes32 evidenceBundleHash,
        bytes32 reportHash
    ) external {
        require(taskId != bytes32(0), "taskId is empty");
        require(paymentAmountHash != bytes32(0), "paymentAmountHash is empty");
        require(evidenceBundleHash != bytes32(0), "evidenceBundleHash is empty");
        require(reportHash != bytes32(0), "reportHash is empty");
        require(proofs[taskId].timestamp == 0, "proof already submitted");

        proofs[taskId] = DeliveryProof({
            timestamp: block.timestamp,
            agentWallet: msg.sender,
            paymentAmountHash: paymentAmountHash,
            evidenceBundleHash: evidenceBundleHash,
            reportHash: reportHash
        });

        emit ProofSubmitted(
            taskId,
            msg.sender,
            reportHash,
            evidenceBundleHash,
            paymentAmountHash
        );
    }

    function getProof(bytes32 taskId)
        external
        view
        returns (
            uint256 timestamp,
            address agentWallet,
            bytes32 paymentAmountHash,
            bytes32 evidenceBundleHash,
            bytes32 reportHash
        )
    {
        DeliveryProof memory proof = proofs[taskId];
        return (
            proof.timestamp,
            proof.agentWallet,
            proof.paymentAmountHash,
            proof.evidenceBundleHash,
            proof.reportHash
        );
    }

    function verifyReport(bytes32 taskId, bytes32 reportHash)
        external
        view
        returns (bool)
    {
        DeliveryProof memory proof = proofs[taskId];
        return proof.timestamp != 0 && proof.reportHash == reportHash;
    }

    function proofExists(bytes32 taskId) external view returns (bool) {
        return proofs[taskId].timestamp != 0;
    }
}
