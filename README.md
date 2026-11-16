# AI-Powered Red & Blue Team Platform

### Plateforme intelligente multi-agents pour l'analyse des menaces et l'automatisation des opérations de cybersécurité

## 📌 Présentation du projet

**AI-Powered Red & Blue Team Platform** est une plateforme de cybersécurité basée sur une architecture multi-agents IA, développée avec **CrewAI** et **FastAPI**.

Elle vise à assister les opérations de cybersécurité en combinant deux approches complémentaires :

- **Blue Team :** analyse et enrichissement des menaces, exploitation des référentiels de sécurité et Threat Intelligence.
- **Red Team :** automatisation de tâches d'audit et d'analyse de sécurité sur les applications Web, les réseaux, les environnements Active Directory et les smart contracts.

La plateforme intègre également un système **RAG (Retrieval-Augmented Generation)** basé sur Ollama et ChromaDB afin de fournir aux agents un accès à des connaissances spécialisées en cybersécurité.

## 🎯 Objectifs du projet

- Développer une architecture multi-agents spécialisée dans différents domaines de la cybersécurité.
- Automatiser certaines tâches d'analyse et d'audit de sécurité.
- Enrichir les événements et indicateurs de compromission à partir de sources de Threat Intelligence.
- Exploiter les connaissances techniques grâce à un moteur de recherche sémantique.
- Centraliser l'orchestration et l'accès aux fonctionnalités via une API.

## 🛡️ Threat Intelligence — Blue Team

Le volet Blue Team s'appuie sur des agents IA dédiés à l'analyse et à l'enrichissement des informations relatives aux menaces.

### Enrichissement des IOC
- Analyse et enrichissement des indicateurs de compromission (IOC).
- Exploitation des informations de sécurité pour apporter du contexte aux événements analysés.

### Analyse des vulnérabilités
- Interrogation des référentiels **CVE**, à partir de données locales ou d'API.
- Mise en correspondance des vulnérabilités et des techniques associées au référentiel **MITRE ATT&CK**.
- Fourniture d'un contexte technique facilitant l'analyse des menaces.

## 📚 IA & RAG — Retrieval-Augmented Generation

La plateforme intègre un moteur RAG permettant aux agents IA de rechercher et d'exploiter des connaissances spécialisées en cybersécurité.

### Moteur de recherche sémantique
- Utilisation de **ChromaDB** comme base de données vectorielle.
- Génération et exploitation d'**embeddings** pour représenter les documents.
- Recherche sémantique afin de retrouver les informations les plus pertinentes.

### Génération de réponses contextualisées
- Intégration de modèles de langage locaux avec **Ollama**.
- Consultation de documentations techniques, de rapports de menaces et de politiques de sécurité.
- Transmission du contexte pertinent aux agents pour produire des réponses plus précises et adaptées aux informations disponibles.

## ⚔️ Sécurité Offensive — Red Team

Le volet Red Team repose sur l'orchestration d'agents spécialisés avec **CrewAI** afin d'assister différentes tâches d'audit et de test de sécurité.

| Domaine | Fonctionnalités |
|---|---|
| 🌐 **Tests Web** | Analyse de sécurité basée sur les vulnérabilités de l'OWASP Top 10. |
| 🗺️ **Cartographie réseau** | Reconnaissance et énumération des actifs du réseau. |
| 🏢 **Audit Active Directory** | Analyse des configurations, des stratégies de groupe (GPO) et identification des mauvaises configurations. |
| 🔗 **Smart Contracts** | Analyse du code Solidity et recherche de vulnérabilités, notamment les attaques de type Reentrancy. |

> Les opérations d'analyse et de test sont destinées à des environnements autorisés.

## 🏗️ Architecture technique

La plateforme s'articule autour de plusieurs composants :

- **Orchestration multi-agents :** CrewAI coordonne les agents spécialisés selon leurs rôles et leurs tâches.
- **API Backend :** FastAPI expose les fonctionnalités de la plateforme et facilite les échanges avec les agents.
- **Intelligence artificielle :** Ollama permet l'exécution de modèles de langage locaux.
- **Base vectorielle :** ChromaDB assure le stockage et la recherche sémantique des connaissances.
- **Conteneurisation :** Docker facilite le déploiement et l'isolation des composants.

## 🛠️ Technologies utilisées

| Catégorie | Technologies |
|---|---|
| Langage | Python |
| Orchestration IA | CrewAI |
| Backend API | FastAPI |
| LLM | Ollama |
| RAG & recherche sémantique | ChromaDB, Embeddings |
| Conteneurisation | Docker |
| Référentiels de sécurité | CVE, MITRE ATT&CK, OWASP Top 10 |
| Domaines d'analyse | Web, Réseau, Active Directory, Solidity |

## 🚀 Résultats et réalisations

- Développement d'une plateforme de cybersécurité basée sur une architecture multi-agents.
- Intégration de fonctionnalités de Threat Intelligence pour l'enrichissement des IOC et l'analyse des vulnérabilités.
- Mise en place d'un système RAG pour exploiter des connaissances spécialisées en cybersécurité.
- Orchestration d'agents IA dédiés à plusieurs domaines d'audit et d'analyse offensive.
- Exposition des fonctionnalités à travers une API développée avec FastAPI.
