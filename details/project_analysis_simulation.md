# AegisCrypt: Implementation Analysis & Simulation Report

This document provides a detailed breakdown of the AegisCrypt project architecture and a recorded trial of its core functionalities, designed for inclusion in a professional presentation.

---

## 🏗️ Module Implementation Analysis

### 1. Cryptography Engine (`crypto/`)
The foundation of AegisCrypt's security is its dual-layer encryption suite.

- **Post-Quantum Key Exchange ([kem.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/crypto/kem.py))**: 
    - **Implementation**: Utilizes **ML-KEM-768** (Kyber), a module-lattice-based key-encapsulation mechanism. 
    - **Logic**: During the handshake, both the client and server generate ephemeral keypairs. They exchange public keys and encapsulate secrets, which are then combined to derive a shared session secret. This ensures that even future quantum computers cannot decrypt the captured traffic.
- **Symmetric Encryption ([symmetric.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/crypto/symmetric.py))**:
    - **Implementation**: **AES-256-GCM** (Galois/Counter Mode).
    - **Logic**: Once a session key is established, all data (messages, files) is encrypted using AES-256. GCM provides both confidentiality and **at-rest integrity**, ensuring that any tampering with the ciphertext is detected immediately via the authentication tag.

### 2. Immutable Ledger ([blockchain/](file:///Users/harsh/Developer/Github/Aegis-Crypt/aegiscrypt_client.py#123-128))
AegisCrypt uses a custom-built blockchain to manage peer identities.

- **[ledger.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/blockchain/ledger.py)**:
    - **Implementation**: A sequential chain of blocks where each block contains a `timestamp`, `node_id`, `public_key`, and the `hash` of the previous block.
    - **Logic**: When a new client joins, the server adds a block to the chain. This ledger is synchronized across all clients. Any attempt to modify a participant's public key (a "Man-in-the-Middle" attack) would break the hash chain, triggering an immediate security alert.

### 3. Encrypted Tunneling ([network/tunnel.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/network/tunnel.py))
The network layer manages the "plumbing" of the secure VPN.

- **Implementation**: Multi-threaded TCP socket server/client.
- **Handshake Logic**: Handles the 4-way **ML-KEM-768** handshake. It manages a routing table of connected nodes and ensures that every packet is cryptographically bound to the specific peer-to-peer session.
- **Encryption Process**: All packet types (control, text, and file) are encapsulated in an encrypted frame before dispatch.

### 4. Secure Messaging Engine ([network/messaging.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/network/messaging.py))
This module handles real-time, persistent text communication.

- **Implementation**: Orchestrates JSON-based message routing with SQLite persistence.
- **Encryption Protocol**: 
    - **Step 1**: The message content is wrapped in a JSON envelope with a unique UUID and timestamp.
    - **Step 2**: The payload is UTF-8 encoded and passed to the [TunnelManager](file:///Users/harsh/Developer/Github/Aegis-Crypt/network/tunnel.py#24-439).
    - **Step 3**: The tunnel encrypts the payload using the **AES-256-GCM** session key.
- **Persistence**: Both sent and received messages are stored in a local encrypted database to provide a seamless user history across sessions.

### 5. High-Capacity File Transfer ([network/file_transfer.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/network/file_transfer.py))
Designed for secure, high-speed data transmission with rigorous integrity checks.

- **Implementation**: Multi-threaded, chunked transfer system.
- **Data Handling**: Files are partitioned into fixed-size chunks (1MB) to prevent memory exhaustion and allow for parallel processing.
- **Encryption & Integrity**:
    - **Encryption**: Each individual chunk is encrypted on-the-fly via the secure tunnel.
    - **Integrity (SHA3-256)**: Before transmission, a **SHA3-256** cryptographic hash is computed for the entire file. This fingerprint is sent in a protected `FILE_HEADER`. Upon reassembly, the receiver re-hashes the file and performs a byte-by-byte comparison to ensure zero corruption or tampering.

### 6. Network Monitoring & Analytics ([monitor/stats.py](file:///Users/harsh/Developer/Github/Aegis-Crypt/monitor/stats.py))
Provides real-time visibility into the health and performance of the encrypted network.

- **Implementation**: Uses a [NetworkStatsCollector](file:///Users/harsh/Developer/Github/Aegis-Crypt/monitor/stats.py#13-90) with a 60-second rolling window of performance metrics.
- **Metrics Tracked**: 
    - **Bandwidth**: Real-time upload and download speeds (bits per second).
    - **Packet Density**: Tracking the total number of packets routed to detect potential DDoS or flooding attempts.
    - **Latency (RTT)**: Measures Round Trip Time (RTT) using PING/PONG control packets to evaluate connection quality.
- **Visualization**: The collector feeds formatted time-series data into the Streamlit UI, enabling the dynamic charts seen on the dashboards.

---

## 🚀 Simulation Trial & Visual Walkthrough

We simulated a network with one **Server** and two clients: **Harsh (Client 1)** and **AegisClient_2 (Client 2)**.

### 📊 Network Monitoring & Analytics
Real-time visibility is crucial for identifying anomalies and monitoring performance.

![Server Traffic Analytics](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/server_analytics_1774064179882.png)
*Figure 1: The Server's Traffic Analytics engine tracking aggregate throughput. Spikes in the graph correlate with the secure file transfer simulation.*

![Client 1 Monitor](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client1_monitor_1774064263773.png)
*Figure 2: Individual Client Monitor showing real-time upload/download metrics.*

### ⛓️ Blockchain Ledger (Identity Verification)
The blockchain ensures that every peer in the network is who they claim to be.

![Immutable Ledger](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client2_blockchain_new_1774064329723.png)
*Figure 3: The synchronized Blockchain Ledger showing the audit trail of node registrations. Each block is cryptographically linked to the previous one.*

### 🤝 Peer Management
Clients can view other authorized participants currently online in the AegisCrypt network.

![Network Peers](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client1_peers_1774064219000.png)
*Figure 4: The Client's Peer Directory, showing authenticated sessions in real-time.*

### 💬 Secure Messaging (Chatting)
The messaging system allows for immediate, quantum-secure communication between any two validated peers.

````carousel
![Client 2 Received Message](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client2_messages_1774063749070.png)
<!-- slide -->
![Server Exchange Monitor - Messaging Log](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/server_exchanges_1774063849177.png)
````
*Figures 5 & 6: (Slide 1) Client 2 receiving a secure message from Harsh. (Slide 2) The Server's **Client Exchange Monitor** showing the 'TEXT' packet being routed with near-zero latency.*

### 📂 Secure File Transfer
For high-capacity data, AegisCrypt uses an optimized file transfer engine with AES-GCM integrity checks.

````carousel
![Client 1 Sending File](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client1_files_1774063694812.png)
<!-- slide -->
![Client 2 Received File](/Users/harsh/.gemini/antigravity/brain/2fa8217d-ca0a-4c0a-9d77-d697b7c16968/client2_files_1774063766674.png)
````
*Figures 7 & 8: (Slide 1) Client 1 dashboard showing transmission progress. (Slide 2) Client 2 confirming the received file is bit-perfect via integrity verification.*

---

## 📝 Conclusion for Presentation
This simulation confirms that AegisCrypt provides a robust ecosystem where **Identity (Blockchain)**, **Key Exchange (Post-Quantum KEM)**, and **Encrypted Transport (AES-GCM)** work in unison to provide a visually monitorable and mathematically secure environment.
