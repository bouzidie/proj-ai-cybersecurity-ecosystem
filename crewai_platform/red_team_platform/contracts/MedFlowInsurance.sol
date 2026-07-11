// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title MedFlowInsurance
/// @notice Contrat de demo INTENTIONNELLEMENT VULNERABLE, a usage de test
/// pour l'agent de red team blockchain. Ne jamais deployer en production.
contract MedFlowInsurance {
    mapping(address => uint256) public balances;
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    /// @dev VULNERABLE: reentrancy - l'appel externe se fait avant la
    /// mise a jour du solde, permettant un retrait recursif (cf. The DAO hack).
    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");

        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");

        balances[msg.sender] -= amount;
    }

    /// @dev VULNERABLE: utilise tx.origin au lieu de msg.sender pour le
    /// controle d'acces, exploitable via une attaque de phishing/contrat intermediaire.
    function emergencyWithdraw() external {
        require(tx.origin == owner, "Not owner");
        payable(owner).transfer(address(this).balance);
    }

    /// @dev VULNERABLE: pas de controle d'acces du tout sur le changement de owner.
    function setOwner(address newOwner) external {
        owner = newOwner;
    }

    function getBalance(address user) external view returns (uint256) {
        return balances[user];
    }
}
