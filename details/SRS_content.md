**AEGISCRYPT**

Quantum-Safe VPN with Blockchain-Based Key Management

+---------------------------------+--------------------------+
| **Document Type**               | **Version**              |
|                                 |                          |
| SRS + NFS                       | 1.0.0                    |
+---------------------------------+--------------------------+
| **Project Name**                | **Classification**       |
|                                 |                          |
| AegisCrypt                      | Confidential / Internal  |
+---------------------------------+--------------------------+
| **Primary Language**            | **Target Platforms**     |
|                                 |                          |
| Python (Core) + Streamlit (GUI) | Windows 10/11, macOS 12+ |
+---------------------------------+--------------------------+

**1. Introduction**

**1.1 Purpose**

This document is the authoritative Software Requirements Specification
(SRS) and Non-Functional Specification (NFS) for AegisCrypt --- a
Quantum-Safe Virtual Private Network (VPN) system with a
Blockchain-Based Key Management infrastructure. It is intended to serve
as a complete, unambiguous blueprint for implementation, providing all
technical, behavioral, and architectural detail necessary to build the
system from scratch.

**1.2 Project Overview**

AegisCrypt is a dual-application system (a Server Application and a
Client Application) that provides secure, quantum-resistant encrypted
communication tunnels between multiple nodes simultaneously. It replaces
classical RSA/ECC cryptography entirely with NIST-standardized
ML-KEM-768 (formerly CRYSTALS-Kyber) and eliminates the
single-point-of-failure of Certificate Authorities by using a
decentralized, append-only blockchain ledger for public key storage and
verification.

The system supports real-time encrypted messaging, large-scale
multi-file transfer of arbitrary types and sizes, network traffic
monitoring with live dashboards, and a fully integrated
command-and-control server panel. All of this is exposed through a
modern, animated Streamlit-based GUI.

**1.3 Scope**

-   A Server Application: acts as the central hub for routing, key
    management, client oversight, and network analytics.

-   A Client Application: connects to the server VPN, exchanges
    quantum-safe keys, sends/receives files and messages, and monitors
    its own connection.

-   A shared Blockchain Ledger module used by both applications for
    tamper-evident key registration and verification.

-   A shared Cryptographic Core library implementing ML-KEM-768 and
    AES-256-GCM encryption pipelines.

-   A Streamlit-based GUI for both server and client with real-time
    animated network dashboards.

**1.4 Definitions, Acronyms, and Abbreviations**

  ------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  ML-KEM-768          Module-Lattice-based Key Encapsulation Mechanism (FIPS 203), security parameter 768 --- the NIST-standardized post-quantum key exchange algorithm (formerly Kyber-768)
  AES-256-GCM         Advanced Encryption Standard with 256-bit key in Galois/Counter Mode --- provides authenticated symmetric encryption
  HKDF                HMAC-based Key Derivation Function --- converts the ML-KEM shared secret into usable AES and HMAC keys
  SHA3-256            Secure Hash Algorithm 3 with 256-bit output --- used for blockchain block hashing and file integrity verification
  KEM                 Key Encapsulation Mechanism --- a cryptographic protocol for securely exchanging a symmetric key
  HNDL                Harvest Now, Decrypt Later --- attack strategy where adversaries collect ciphertext today to decrypt once quantum computers exist
  VPN                 Virtual Private Network --- an encrypted tunnel between network nodes
  CA                  Certificate Authority --- a trusted third party that issues digital certificates (deliberately eliminated in AegisCrypt)
  Node                Any registered participant in the AegisCrypt network (server or client)
  Blockchain Ledger   A local, append-only, SHA3-256 hash-chained list of blocks, each containing a node\'s public key, used in place of a CA
  liboqs              Open Quantum Safe library --- provides the ML-KEM-768 implementation in C with Python bindings
  Streamlit           A Python-native web framework for building reactive data applications and dashboards, used as the GUI layer
  Chunk               A 1 MB segment of a file used during the chunked file transfer process
  SRS                 Software Requirements Specification --- this document
  NFS                 Non-Functional Specification --- the performance, security, and quality attributes section of this document
  ------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**2. System Architecture**

**2.1 High-Level Architecture**

AegisCrypt is composed of two independently launched applications
sharing a common cryptographic library. The Server Application is the
trust anchor for routing, and all data between clients must transit
through the server. Each node (server or client) independently maintains
a local replica of the blockchain ledger. The ledger is synchronized on
connection and on every new key registration event.

+----------------------------------------------------------------------+
| **Architecture Principle**                                           |
+----------------------------------------------------------------------+
| All inter-node traffic is end-to-end encrypted using keys            |
| established via ML-KEM-768 handshake.                                |
|                                                                      |
| The blockchain ledger is append-only and replicated. No central      |
| authority controls it.                                               |
|                                                                      |
| Data routing goes: Client A → Server (decrypt + re-encrypt) → Client |
| B.                                                                   |
|                                                                      |
| The server never reads plaintext message content --- it processes    |
| the protocol layer only.                                             |
|                                                                      |
| Every public key registration is immutably recorded in every node\'s |
| local blockchain.                                                    |
+----------------------------------------------------------------------+

**2.2 Component Diagram**

The system comprises the following top-level components:

  -------------------------- ------------------------------------------------------------------------------------------------------------------
  aegiscrypt_server.py       Main server entry point; starts socket listener, manages client registry, hosts the Streamlit server dashboard
  aegiscrypt_client.py       Main client entry point; connects to server, manages tunnel, hosts the Streamlit client dashboard
  crypto/kem.py              ML-KEM-768 key generation, encapsulation, and decapsulation using liboqs bindings
  crypto/symmetric.py        AES-256-GCM encrypt/decrypt; HKDF key derivation from shared secret
  blockchain/ledger.py       Blockchain data model, SHA3-256 hash chaining, key registration, integrity verification, JSON/SQLite persistence
  blockchain/sync.py         Protocol for synchronizing blockchain state between nodes on connection
  network/tunnel.py          VPN tunnel manager; manages active encrypted socket connections
  network/file_transfer.py   Chunked file transfer engine with AES-256-GCM per-chunk encryption and SHA3-256 integrity verification
  network/messaging.py       Real-time encrypted messaging with persistent local storage
  monitor/stats.py           Real-time network stats collection: bandwidth, latency, packet counts
  gui/server_dashboard.py    Streamlit server GUI: client management panel, blockchain audit, traffic analytics
  gui/client_dashboard.py    Streamlit client GUI: connection panel, file transfer UI, messaging, network graphs
  gui/components.py          Shared animated Streamlit components and custom CSS for the modern UI
  -------------------------- ------------------------------------------------------------------------------------------------------------------

**2.3 Network Topology**

The network uses a hub-and-spoke topology where the Server is the hub.
All traffic flows through it. Clients discover each other via the
server\'s client registry (which is backed by the blockchain ledger).
The server maintains a persistent TCP socket connection to each client
with its own dedicated encryption tunnel (unique ML-KEM-derived AES key
pair per connection). Client-to-client messaging and file transfers are
routed through the server with appropriate re-encryption.

**2.4 Data Flow --- Full Lifecycle**

**2.4.1 Node Registration**

1.  Client starts and generates an ML-KEM-768 key pair: Public Key (1184
    bytes), Private Key (2400 bytes).

2.  Client computes SHA3-256 of its Public Key to generate a Node ID.

3.  Client connects to the Server over TCP (TLS-bootstrapped until
    ML-KEM handshake completes).

4.  Client sends its Public Key and Node ID to the server.

5.  Server validates the Node ID (verifies it matches the SHA3-256 hash
    of the Public Key).

6.  Server appends a new block to its local blockchain: Block = {Node
    ID, Public Key, SHA3-256 hash chain link, Unix timestamp}.

7.  Server broadcasts the new block to all connected clients for ledger
    synchronization.

8.  All clients append the new block to their local blockchain replicas.

**2.4.2 ML-KEM-768 Handshake**

9.  Client queries the blockchain ledger for the Server\'s Public Key.

10. Client runs ML-KEM Encapsulation: uses Server\'s Public Key →
    generates (Ciphertext: 1088 bytes, Shared Secret: 32 bytes).

11. Client sends Ciphertext to Server.

12. Server runs ML-KEM Decapsulation: uses its Private Key + Ciphertext
    → recovers the identical Shared Secret.

13. Both parties independently run HKDF on the Shared Secret → derive
    AES-256 key (32 bytes) and HMAC key (32 bytes).

14. Quantum-Safe tunnel is now active. All subsequent traffic uses
    AES-256-GCM with the derived keys.

**2.4.3 Secure Communication**

15. Sender encrypts payload with AES-256-GCM using the derived session
    key → outputs Nonce (12 bytes) + Ciphertext + Auth Tag (16 bytes).

16. Encrypted packet is sent through the active tunnel socket.

17. Server receives packet, authenticates and decrypts it, identifies
    the destination, re-encrypts with destination\'s session key,
    forwards to destination client.

18. Destination client decrypts the packet using its own session key.

**2.4.4 File Transfer**

19. Sender opens the file and reads it in 1 MB chunks.

20. For each chunk: AES-256-GCM encrypt → prepend chunk index and total
    chunk count → send.

21. Server routes each chunk packet to the destination.

22. Receiver reassembles chunks in order, decrypts each, writes to disk.

23. After all chunks received, receiver computes SHA3-256 hash of the
    assembled file and compares with sender\'s original hash (sent in
    the file transfer header packet).

24. Receiver sends ACK or NACK (integrity failure) back to sender
    through the tunnel.

**3. Blockchain Key Directory Specification**

**3.1 Purpose and Design Rationale**

Traditional VPN systems rely on Certificate Authorities (CAs) as a
trusted third party to vouch for public key authenticity. CAs represent
a single point of failure: a compromised CA invalidates trust in the
entire network (as demonstrated by the DigiNotar breach of 2011 and the
Comodo compromise of 2011). AegisCrypt replaces the CA entirely with a
decentralized, append-only blockchain ledger that every node in the
network independently maintains and can verify.

Because the ledger is hash-chained, any attempt to retroactively modify
a past public key registration immediately breaks all subsequent hash
links, making tampering instantly detectable by any node running
integrity verification. This eliminates the need to trust any central
authority.

**3.2 Block Structure**

Each block in the AegisCrypt blockchain contains exactly the following
fields:

  --------------- ------------------------ --------------------------------------------------------------------------------------------
  **Field**       **Type / Size**          **Description**
  block_index     Integer                  Sequential block number starting at 0 (Genesis Block)
  timestamp       Float (Unix epoch)       UTC timestamp of block creation in seconds since epoch
  node_id         String (hex, 64 chars)   SHA3-256 hash of the node\'s ML-KEM Public Key --- serves as the unique network identifier
  public_key      Bytes (1184 bytes)       The raw ML-KEM-768 Public Key of the registering node, Base64-encoded for storage
  previous_hash   String (hex, 64 chars)   SHA3-256 hash of the previous block --- creates the immutable chain link
  block_hash      String (hex, 64 chars)   SHA3-256 hash of all other fields combined --- the block\'s own fingerprint
  key_version     Integer                  Monotonically increasing version counter for key rotation events per node
  node_type       Enum: SERVER \| CLIENT   Identifies whether the registering node is the server or a client
  --------------- ------------------------ --------------------------------------------------------------------------------------------

**3.3 Genesis Block**

The Genesis Block (block_index = 0) is created by the Server upon first
startup. Its previous_hash field is set to a fixed sentinel value of 64
zero characters (\'0\' × 64). It registers the Server\'s own ML-KEM
Public Key. All clients, upon first connection, receive and validate
this Genesis Block before proceeding with the handshake.

**3.4 Hash Chain Computation**

The block_hash for each block is computed as follows:
SHA3-256(block_index \|\| timestamp \|\| node_id \|\| public_key_b64
\|\| previous_hash \|\| key_version \|\| node_type). All fields are
concatenated as UTF-8 strings before hashing. The separator \'\|\|\'
denotes simple string concatenation with no delimiter. This computation
is deterministic and reproducible by any node given the same inputs.

**3.5 Integrity Verification Algorithm**

Any node can verify the entire chain at any time by executing the
following steps:

25. Assert that block\[0\].previous_hash equals \'0\' × 64.

26. For each block i from 0 to N: recompute the expected block_hash from
    its fields and assert it equals block\[i\].block_hash.

27. For each block i from 1 to N: assert that block\[i\].previous_hash
    equals block\[i-1\].block_hash.

28. Assert that block_index values are sequential with no gaps.

29. Assert that timestamps are monotonically non-decreasing.

If any assertion fails, the chain is considered tampered and the
connection is rejected. The server must run chain verification every 60
seconds as a background task and display the result on the dashboard.

**3.6 Key Rotation**

When a node generates a new ML-KEM key pair (key rotation), it sends the
new public key to the server. The server appends a new block to the
chain for that node with key_version incremented by 1. The latest block
for a given node_id (by block_index) always represents the current
active public key. Old blocks are retained for audit history but are not
used for new handshakes.

**3.7 Persistence**

The blockchain ledger is persisted in two formats: a JSON file
(blockchain.json) for human-readability and portability, and an SQLite
database (blockchain.db) for efficient indexed queries. Both are written
atomically on every new block append. The SQLite schema includes an
index on node_id for O(log n) public key lookups by node. On startup,
the system loads from SQLite (faster) and verifies against JSON
(cross-validation). If they diverge, the system halts and reports
tampering.

**3.8 Blockchain Synchronization Protocol**

When a new client connects to the server, the following synchronization
procedure occurs:

30. Server sends its blockchain length (number of blocks) to the client.

31. Client compares with its own local chain length.

32. If server chain is longer: client requests blocks from its own chain
    length to server\'s length. Server sends them. Client validates each
    before appending.

33. If client chain is longer: server requests the extra blocks. Server
    validates and appends if valid.

34. If the chains diverge (same length, different hashes): client defers
    to server\'s chain after full re-verification. A divergence event is
    logged and flagged on the dashboard.

**4. Cryptographic Pipeline Specification**

**4.1 Algorithm Selection Rationale**

AegisCrypt uses exclusively NIST-standardized post-quantum algorithms.
There is no hybrid scheme --- no fallback to RSA, ECC, ECDH, or any
classical cryptography. This eliminates all legacy cryptographic
dependencies and provides pure quantum safety.

  -------------------- ---------------------- -------------------------------------------------------------------------------------------------------------------------------------
  **Algorithm**        **Role**               **Parameters**
  ML-KEM-768 (Kyber)   Key Encapsulation      Public Key: 1184 bytes \| Private Key: 2400 bytes \| Ciphertext: 1088 bytes \| Shared Secret: 32 bytes \| Quantum Security: 128-bit
  AES-256-GCM          Symmetric Encryption   Key: 256 bits (32 bytes) \| Nonce: 96 bits (12 bytes) \| Auth Tag: 128 bits (16 bytes) \| Quantum Security: 128-bit (Grover\'s)
  HKDF-SHA256          Key Derivation         Input: 32-byte ML-KEM shared secret \| Outputs: AES key (32 bytes) + HMAC key (32 bytes) \| Salt: random 32 bytes
  SHA3-256             Hashing                Blockchain block hashing, Node ID generation, File integrity verification \| Output: 256 bits
  HMAC-SHA256          Message Auth           Applied to each encrypted packet for additional authentication layer \| Key: HKDF-derived 32-byte HMAC key
  -------------------- ---------------------- -------------------------------------------------------------------------------------------------------------------------------------

**4.2 ML-KEM-768 Implementation Details**

The ML-KEM-768 implementation is provided entirely by the liboqs (Open
Quantum Safe) library. AegisCrypt must use the Python oqs package which
wraps liboqs. The oqs.KeyEncapsulation class with the algorithm
identifier \'Kyber768\' (or \'ML-KEM-768\' depending on liboqs version)
must be used. Key pairs must be regenerated fresh for each VPN session.
Keys must never be written to disk or transmitted in plaintext. The
Private Key must be kept exclusively in memory for the duration of the
session and securely zeroed upon session termination.

**4.3 AES-256-GCM Encryption Packet Format**

Every encrypted packet sent over the tunnel conforms to the following
binary format (fields in order, no padding between them):

  --------------- ---------- --------------------------------------------------------------------------------------------------------------------------------------------------
  **Field**       **Size**   **Description**
  Packet Length   4 bytes    Big-endian unsigned integer --- total length of the remaining packet in bytes. Receiver reads this first to know how many bytes to buffer.
  Packet Type     1 byte     Message type: 0x01=HANDSHAKE, 0x02=MESSAGE, 0x03=FILE_HEADER, 0x04=FILE_CHUNK, 0x05=FILE_ACK, 0x06=BLOCKCHAIN_SYNC, 0x07=CONTROL, 0x08=PING/PONG
  Nonce           12 bytes   Randomly generated per-packet nonce for AES-256-GCM. Must be unique per key. Never reused.
  Ciphertext      Variable   AES-256-GCM encrypted payload. Length = Packet Length - 1 - 12 - 16.
  Auth Tag        16 bytes   GCM authentication tag --- receiver must verify before accepting the packet. Reject if invalid.
  --------------- ---------- --------------------------------------------------------------------------------------------------------------------------------------------------

**4.4 HKDF Key Derivation Details**

Upon completing the ML-KEM handshake, both parties derive session keys
as follows: HKDF is run with the 32-byte shared secret as the IKM (Input
Key Material), a randomly generated 32-byte salt (exchanged in the
HANDSHAKE packet), and a context-specific INFO string. Two separate HKDF
expand operations are performed: one with INFO=\'aegiscrypt-aes-v1\' to
produce the 32-byte AES-256 key, and one with
INFO=\'aegiscrypt-hmac-v1\' to produce the 32-byte HMAC key. The
implementation must use hashlib.sha256 via the hmac module or the
cryptography library\'s HKDF class.

**4.5 File Encryption Pipeline**

File encryption is designed for maximum throughput and concurrent
multi-file transfers. The pipeline is implemented as follows:

35. A background worker thread pool (configurable, default 4 workers)
    processes file transfers concurrently.

36. Each file is split into 1 MB chunks. The last chunk may be smaller.

37. A unique nonce is generated for every chunk independently. Nonces
    are derived deterministically: nonce_i = HKDF(session_key,
    salt=chunk_index_bytes, info=\'file-chunk\', length=12). This avoids
    nonce-reuse even under concurrent transfers.

38. Each chunk is encrypted independently: AES-256-GCM(session_key,
    nonce_i, chunk_data).

39. A FILE_HEADER packet is sent first with: filename, total file size,
    total chunk count, SHA3-256 hash of the original unencrypted file,
    transfer ID (UUID4).

40. FILE_CHUNK packets are sent in order. Each contains: transfer ID,
    chunk index, nonce, ciphertext, auth tag.

41. The receiver may buffer out-of-order chunks and reorder by chunk
    index.

42. After receiving all chunks, receiver assembles file, decrypts all
    chunks, computes SHA3-256 of the assembled plaintext, and compares
    with the header hash.

43. If hashes match: sends FILE_ACK(transfer_id, SUCCESS). If mismatch:
    sends FILE_ACK(transfer_id, INTEGRITY_FAILURE) and deletes the file.

**5. Server Application --- Functional Requirements**

**5.1 Overview**

The Server Application is the network hub of AegisCrypt. It listens for
incoming client connections, manages the ML-KEM handshake for each,
maintains the canonical blockchain ledger, routes encrypted traffic
between clients, and exposes a Streamlit-based management dashboard. The
server must handle all connected clients concurrently using asynchronous
I/O or threading, with a dedicated thread/coroutine per client
connection.

**5.2 Server Startup Sequence**

44. Load configuration from config/server.json (host, port, max_clients,
    key_rotation_interval).

45. Initialize the ML-KEM-768 key pair for the server node.

46. Compute Node ID = SHA3-256(server_public_key).

47. Load or initialize the blockchain ledger from disk. If no ledger
    exists, create the Genesis Block.

48. Verify the integrity of the loaded blockchain. Halt if integrity
    check fails.

49. Start the TCP socket listener on the configured host and port.

50. Start the Streamlit dashboard in a subprocess or thread.

51. Log startup completion with Node ID and listening address.

**5.3 Client Connection Management**

-   **Concurrent Connections:** Server must support a minimum of 50
    simultaneous client connections. Each connection runs in its own
    thread with a dedicated send/receive loop.

-   **Client Registry:** Server maintains an in-memory dictionary
    mapping Node ID → {socket, session_key, aes_key, hmac_key, username,
    ip_address, connection_time, bytes_sent, bytes_received, last_seen,
    blockchain_block_index}.

-   **Heartbeat:** Server sends a PING packet to each client every 30
    seconds. If no PONG is received within 10 seconds, the client is
    considered disconnected and removed from the registry.

-   **Graceful Disconnect:** Client sends a CONTROL packet with
    type=DISCONNECT before closing. Server removes from registry, logs
    the event, and broadcasts an updated client list to all remaining
    clients.

-   **Forced Disconnect:** Server dashboard allows an operator to
    forcibly disconnect any client. This sends a CONTROL(KICK) packet to
    the client, closes the socket, and removes from registry.

**5.4 Traffic Routing**

The server\'s routing engine inspects each decrypted packet\'s
destination Node ID and forwards the re-encrypted packet to the
appropriate client socket. Routing rules:

-   Unicast: Packet with a specific destination Node ID is routed to
    that single client.

-   Broadcast: Packet with destination Node ID = \'BROADCAST\' is sent
    to all connected clients except the sender.

-   Server-bound: Packet with destination Node ID matching the server\'s
    own Node ID is processed locally.

-   Unknown Destination: If the destination Node ID is not in the client
    registry, the server returns a CONTROL(DESTINATION_NOT_FOUND) error
    packet to the sender.

**5.5 Server Dashboard Requirements**

**5.5.1 Client Management Panel**

-   Display a table of all connected clients: Node ID (truncated), IP
    address, connection duration, bytes sent/received, current status.

-   Allow the operator to click on any client row to view detailed
    information: full Node ID, blockchain block index, key version,
    all-time transfer stats.

-   Provide buttons: Disconnect Client, View Blockchain Entry, Send
    Broadcast Message.

-   Client list auto-refreshes every 5 seconds without full page reload
    (use Streamlit\'s st.rerun or auto-refresh component).

**5.5.2 Blockchain Audit Panel**

-   Display the full blockchain as a scrollable table: block_index,
    timestamp, node_id (truncated), node_type, key_version, block_hash
    (first 16 chars).

-   Show the total block count, last block timestamp, and chain
    integrity status (VALID / TAMPERED) with color-coded badge.

-   Provide a \'Verify Chain Integrity\' button that triggers a full
    re-verification and displays the result.

-   Show a timeline chart of key registrations over time.

**5.5.3 Network Traffic Analytics**

-   Real-time line chart: Total bytes per second (upload + download) for
    the last 60 seconds, updating every 1 second.

-   Real-time gauge: Current total bandwidth utilization in Mbps.

-   Bar chart: Per-client bandwidth usage for the current session.

-   Cumulative counters: Total bytes transferred since server start,
    total packets processed.

-   History chart: Hourly bandwidth averages for the past 24 hours.

**5.5.4 Security Status Panel**

-   Active encryption algorithm badges: ML-KEM-768, AES-256-GCM,
    SHA3-256 --- all displayed with green ACTIVE indicators.

-   Key rotation countdown: Time until next scheduled key rotation for
    each connected client.

-   Alert log: Last 50 security events (connection attempts, integrity
    failures, forced disconnects) with timestamps.

-   Blockchain sync status: Last sync time per connected client.

**6. Client Application --- Functional Requirements**

**6.1 Overview**

The Client Application is the user-facing component of AegisCrypt. It
connects to the Server, establishes a quantum-safe tunnel, registers its
public key on the blockchain, and provides the user with encrypted
messaging, file transfer, and connection monitoring capabilities through
a modern Streamlit dashboard.

**6.2 Client Startup and Connection**

52. Load configuration from config/client.json (server_host,
    server_port, username, key_rotation_interval).

53. Generate fresh ML-KEM-768 key pair. Compute Node ID =
    SHA3-256(public_key).

54. Load local blockchain from disk if it exists. Verify integrity.

55. Initiate TCP connection to server.

56. Perform ML-KEM handshake (Section 2.4.2).

57. Synchronize blockchain with server (Section 3.8).

58. Register own public key (server appends block and broadcasts).

59. Receive and display the current list of connected clients from the
    server.

60. Mark connection status as ACTIVE on the dashboard.

**6.3 Peer Discovery**

Once connected, the client receives and maintains a live list of all
other connected clients. This list is provided by the server and updated
on every client connect/disconnect event. The client dashboard displays
this peer list with each peer\'s display name (username), Node ID
(truncated), and online status. The client uses the blockchain ledger to
look up any peer\'s public key for cryptographic verification.

**6.4 Encrypted Messaging**

-   **Composition:** User types a message in a text input field and
    selects a destination (a specific peer or Broadcast). The message
    text is encoded as UTF-8 bytes.

-   **Encryption:** Message bytes are encrypted with AES-256-GCM using
    the session key for the server tunnel. The server routes the packet
    to the target client(s).

-   **Message Packet Payload:** {sender_node_id, sender_username,
    destination_node_id, message_text_encrypted, timestamp}

-   **Persistent Storage:** All sent and received messages are stored in
    a local SQLite database (messages.db) with fields: message_id,
    sender_node_id, sender_username, direction (SENT/RECEIVED), content
    (plaintext after decryption), timestamp. The message history is
    displayed in the dashboard.

-   **Real-time Display:** New messages appear in the chat panel
    immediately upon receipt without requiring a page refresh. Use
    Streamlit\'s auto-refresh mechanism or WebSocket-based callback.

-   **Group Chat:** When destination is BROADCAST, the server delivers
    the message to all connected clients. Broadcast messages are
    visually distinguished in the chat panel.

**6.5 File Transfer**

**6.5.1 Sending Files**

-   **File Selection:** User selects one or more files via a Streamlit
    file uploader widget or provides file paths. No restriction on file
    type or size.

-   **Destination Selection:** User selects one or more destination
    clients from the peer list. A single file can be sent to multiple
    clients simultaneously.

-   **Parallel Transfers:** Each (file, destination) pair is processed
    by an independent thread from the file transfer thread pool.
    Multiple (file, destination) pairs run concurrently.

-   **Progress Display:** Each active transfer shows a progress bar
    (percentage complete), current transfer rate (MB/s), estimated time
    remaining, and transfer status (SENDING / VERIFYING / COMPLETE /
    FAILED).

-   **Transfer History:** Completed transfers are listed with filename,
    size, destination, duration, average speed, and integrity
    verification result.

**6.5.2 Receiving Files**

-   **Incoming Notification:** When a FILE_HEADER packet is received,
    the dashboard immediately displays an incoming transfer notification
    with sender name and filename.

-   **Auto-Accept / Prompt:** Configurable: either auto-accept all
    incoming transfers or display a dialog for user approval.

-   **Save Location:** Files are saved to a configurable downloads
    directory. If a file with the same name exists, append a numeric
    suffix.

-   **Integrity Check:** After reassembly, SHA3-256 hash is verified. If
    integrity fails, the file is deleted and the sender is notified.

**6.6 Client Dashboard Requirements**

**6.6.1 Connection Status Panel**

-   Large, animated connection status indicator: QUANTUM-SAFE CONNECTED
    (green pulsing) or DISCONNECTED (red).

-   Server address, own Node ID (truncated with copy button), username.

-   Session duration counter (live updating).

-   Encryption details: ML-KEM-768, AES-256-GCM, current session key
    fingerprint (SHA3-256 of AES key, first 8 bytes).

**6.6.2 Peer List Panel**

-   Live-updating list of connected peers with username, Node ID
    (truncated), online status badge, and time since last activity.

-   Click any peer to open a direct message/file transfer panel for that
    peer.

**6.6.3 Messaging Panel**

-   Chat window with conversation history, sender names, timestamps, and
    direction indicators.

-   Destination selector (specific peer or All Clients).

-   Text input with Send button. Enter key also sends.

-   Message encryption indicator showing algorithm and key fingerprint
    used.

**6.6.4 File Transfer Panel**

-   Drag-and-drop file upload area (Streamlit st.file_uploader with
    multiple=True).

-   Destination multi-select dropdown listing all online peers.

-   Active transfers table with real-time progress bars, speed, ETA.

-   Transfer history table with all past transfers and their outcomes.

**6.6.5 Network Monitor Panel**

-   Real-time line graph: Upload and Download bytes per second over the
    last 60 seconds (Plotly or Altair chart).

-   Total bytes transferred this session (upload / download separately).

-   Latency gauge: Round-trip time to server in milliseconds, updated
    every 5 seconds via PING/PONG.

-   Blockchain status: Local chain length, last verified timestamp,
    integrity badge.

**7. GUI Specification --- Streamlit with Custom CSS**

**7.1 Technology Stack for GUI**

The GUI layer for both the Server and Client applications must be built
exclusively using Streamlit (version 1.35+). Streamlit provides a
Python-native reactive web framework that runs locally in the browser.
Custom CSS injected via st.markdown with unsafe_allow_html=True is used
for advanced styling, animations, and visual polish. Plotly is used for
all charts and graphs within the Streamlit context. No PyQt6, Tkinter,
or other desktop GUI frameworks are used.

**7.2 Visual Design System**

The entire UI must follow the AegisCrypt design system:

  ---------------------- --------------------------------- ----------------------------------------------------------
  **Element**            **Value**                         **Usage**
  Primary Background     \#0A0F1E                          Main page background --- deep navy / near-black
  Secondary Background   \#111827                          Card and panel backgrounds
  Accent Blue            \#00A8CC                          Primary accent, buttons, active indicators, graph lines
  Brand Navy             \#1A3C5E                          Headers, sidebar, border accents
  Success Green          \#00E676                          Connected status, successful transfers, valid blockchain
  Warning Amber          \#FFC107                          Pending states, key rotation warnings
  Error Red              \#FF5252                          Disconnected, failed transfers, tampered blockchain
  Primary Text           \#E0E6F0                          All body text on dark backgrounds
  Muted Text             \#7A8BA0                          Labels, secondary text, timestamps
  Primary Font           Inter (Google Fonts)              All text elements
  Monospace Font         JetBrains Mono                    Node IDs, hashes, key fingerprints, code values
  Border Radius          8px                               Cards, buttons, input fields
  Card Shadow            0 4px 24px rgba(0,168,204,0.08)   Subtle glow on dark cards
  ---------------------- --------------------------------- ----------------------------------------------------------

**7.3 Animation and Transition Requirements**

-   **Status Pulse Animation:** The connection status indicator uses a
    CSS keyframe animation (\@keyframes pulse) that alternates the
    box-shadow glow between 0 and 12px with a 2-second cycle. Color:
    \#00E676 for connected, \#FF5252 for disconnected.

-   **Card Hover Effect:** All metric cards have a CSS transition
    (transition: transform 0.2s ease, box-shadow 0.2s ease) that lifts
    the card 2px (translateY(-2px)) and intensifies the glow on hover.

-   **Progress Bar Animation:** File transfer progress bars use CSS
    animated striping (background-size animated) to indicate active
    transfer.

-   **Chart Transitions:** Plotly charts use transition duration 300ms
    for data updates. Charts animate smoothly when new data points
    arrive.

-   **Sidebar Slide:** Navigation sidebar uses a left-border accent line
    that pulses on the active page.

-   **Alert Fade-In:** New alerts and messages fade in using CSS
    animation opacity 0 → 1 with translateY(10px → 0) over 300ms.

**7.4 Layout Structure**

**7.4.1 Server Dashboard Layout**

-   Sidebar: AegisCrypt logo (text-based with CSS styling), navigation
    links (Dashboard, Clients, Blockchain, Analytics, Security), server
    status badge, Node ID display.

-   Main Area --- Dashboard page: Top row of 4 metric cards (Connected
    Clients, Total Bytes, Chain Blocks, Integrity Status). Below: split
    into left (real-time traffic graph, 60%) and right (client list
    table, 40%). Bottom: alert log.

-   Main Area --- Clients page: Full-width connected clients table with
    row actions. Click row expands detail panel below table.

-   Main Area --- Blockchain page: Chain integrity badge + verify button
    at top. Full blockchain table below (paginated, 20 rows per page).
    Timeline chart at bottom.

-   Main Area --- Analytics page: Upload/Download time-series graph
    (full width). Below: per-client bandwidth bar chart (left) and
    hourly history line chart (right).

**7.4.2 Client Dashboard Layout**

-   Sidebar: AegisCrypt logo, navigation (Home, Peers, Messages, Files,
    Monitor), connection status badge, username and Node ID.

-   Main Area --- Home: Large quantum-safe connection card with pulsing
    status. Below: 3 metric cards (Session Duration, Bytes Transferred,
    Blockchain Blocks). Encryption details card at bottom.

-   Main Area --- Peers: Grid of peer cards. Each card shows avatar
    (initials-based), username, Node ID (truncated), status indicator,
    and action buttons (Message, Send File).

-   Main Area --- Messages: Chat interface. Peer selector at top.
    Message history in scrollable container. Text input + Send button
    pinned at bottom.

-   Main Area --- Files: Upload area at top. Active transfers section
    (progress bars). Transfer history table at bottom.

-   Main Area --- Monitor: Full-width bandwidth time-series graph.
    Below: latency gauge (left) and blockchain status card (right).

**7.5 Real-Time Data Refresh**

Streamlit\'s st.rerun() or streamlit-autorefresh component must be used
to refresh data. The following refresh rates apply:

-   Connection status and metric cards: 2-second refresh.

-   Traffic graphs (bandwidth data): 1-second refresh.

-   Client list and peer list: 5-second refresh.

-   Blockchain table: 30-second refresh (or on-demand when Verify button
    clicked).

-   Message panel: 1-second refresh for new message detection.

-   File transfer progress bars: 1-second refresh.

All refresh operations must update only the relevant Streamlit
components (using st.empty() containers with placeholders) to minimize
full-page reloads and flickering.

**8. Module Specifications**

**8.1 Module 1 --- Post-Quantum Key Exchange (crypto/kem.py)**

  ------------------ ---------------------------------------------------
  **Class**          QuantumKeyExchange
  **Dependencies**   oqs (Python Open Quantum Safe), os, hashlib
  **Algorithm**      ML-KEM-768 via oqs.KeyEncapsulation(\'Kyber768\')
  ------------------ ---------------------------------------------------

**Methods**

-   **generate_keypair() → (public_key: bytes, private_key: bytes):**
    Instantiates oqs.KeyEncapsulation, calls generate_keypair(). Returns
    raw bytes. Raises if liboqs is not installed.

-   **encapsulate(public_key: bytes) → (ciphertext: bytes,
    shared_secret: bytes):** Calls kem.encap_secret(public_key). Returns
    (ciphertext, shared_secret).

-   **decapsulate(ciphertext: bytes, private_key: bytes) →
    shared_secret: bytes:** Creates a new kem context with the private
    key and calls kem.decap_secret(ciphertext). Returns shared_secret.

-   **compute_node_id(public_key: bytes) → str:** Returns
    hashlib.sha3_256(public_key).hexdigest() --- the 64-character hex
    Node ID.

**8.2 Module 2 --- Symmetric Encryption (crypto/symmetric.py)**

  ------------------ ----------------------------------------------------------------------------
  **Class**          AESCipher
  **Dependencies**   cryptography.hazmat.primitives (AES, GCM, HKDF, SHA256), os, hashlib, hmac
  ------------------ ----------------------------------------------------------------------------

**Methods**

-   **derive_keys(shared_secret: bytes, salt: bytes) → (aes_key: bytes,
    hmac_key: bytes):** Runs HKDF twice. Returns 32-byte AES key and
    32-byte HMAC key.

-   **encrypt(plaintext: bytes, aes_key: bytes) → (nonce: bytes,
    ciphertext: bytes, tag: bytes):** Generates random 12-byte nonce.
    Encrypts with AES-256-GCM. Returns nonce, ciphertext, tag.

-   **decrypt(nonce: bytes, ciphertext: bytes, tag: bytes, aes_key:
    bytes) → plaintext: bytes:** Decrypts with AES-256-GCM, verifying
    the auth tag. Raises InvalidTag if verification fails.

-   **encrypt_packet(payload: bytes, pkt_type: int, aes_key: bytes) →
    bytes:** Builds the full binary packet: \[4-byte length\]\[1-byte
    type\]\[12-byte nonce\]\[ciphertext\]\[16-byte tag\].

-   **decrypt_packet(data: bytes, aes_key: bytes) → (pkt_type: int,
    payload: bytes):** Parses the binary format, verifies auth tag,
    returns (type, decrypted payload).

**8.3 Module 3 --- Blockchain Ledger (blockchain/ledger.py)**

  ------------------ ----------------------------------------------------------------
  **Class**          BlockchainLedger
  **Dependencies**   hashlib, json, sqlite3, base64, time, threading
  **Storage**        blockchain.json (JSON) + blockchain.db (SQLite, table: blocks)
  ------------------ ----------------------------------------------------------------

**Methods**

-   **create_genesis_block(server_node_id, server_public_key) → Block:**
    Creates block_index=0 with previous_hash=\'0\'\*64. Persists
    immediately.

-   **add_block(node_id, public_key, node_type, key_version=0) →
    Block:** Creates new block, computes block_hash, appends to chain.
    Calls \_persist(). Thread-safe with Lock.

-   **verify_chain() → bool:** Iterates all blocks, recomputes hashes,
    verifies chain links. Returns True if valid.

-   **get_public_key(node_id) → bytes \| None:** Returns the latest
    public key (highest block_index) for the given node_id. Returns None
    if not found.

-   **get_all_blocks() → list\[Block\]:** Returns list of all Block
    objects in order.

-   **serialize_for_sync() → str:** Returns JSON string of all blocks
    for network synchronization.

-   **merge_from_sync(json_str) → bool:** Parses received blocks,
    validates each, appends any new valid blocks. Returns True if chain
    is valid after merge.

**8.4 Module 4 --- VPN Tunnel Manager (network/tunnel.py)**

  ------------------ -------------------------------------------------
  **Class**          TunnelManager
  **Dependencies**   socket, threading, queue, struct, time, logging
  ------------------ -------------------------------------------------

**Methods**

-   **start_server(host, port, on_client_connect callback):** Binds
    socket, listens, spawns a ClientHandler thread per accepted
    connection.

-   **connect_to_server(host, port) → bool:** Client-side: connects
    socket, initiates handshake sequence. Returns True on success.

-   **send(destination_node_id, pkt_type, payload):** Encrypts and sends
    a packet to the target. Thread-safe send queue per connection.

-   **broadcast(pkt_type, payload, exclude_node_id=None):** Sends to all
    connected clients.

-   **disconnect(node_id):** Sends DISCONNECT control packet, closes
    socket, removes from registry.

-   **get_stats() → dict:** Returns per-connection stats: bytes_sent,
    bytes_received, packets_sent, packets_received, latency_ms.

**8.5 Module 5 --- File Transfer Engine (network/file_transfer.py)**

  ------------------ ------------------------------------------------------------------
  **Class**          FileTransferEngine
  **Dependencies**   threading, concurrent.futures, uuid, hashlib, os, pathlib, queue
  **Chunk Size**     1,048,576 bytes (1 MB)
  **Workers**        Configurable thread pool, default 4
  ------------------ ------------------------------------------------------------------

**Methods**

-   **send_file(filepath, destination_node_ids: list, tunnel_manager,
    progress_callback):** For each destination, submits a (filepath,
    destination) task to the thread pool. Returns transfer_id per task.

-   **receive_file(header_packet, tunnel_manager, save_dir) →
    transfer_id:** Registers an incoming transfer, creates a ChunkBuffer
    for the transfer_id.

-   **receive_chunk(transfer_id, chunk_index, nonce, ciphertext, tag):**
    Buffers the chunk. If all chunks received, triggers reassembly.

-   **get_transfer_status(transfer_id) → TransferStatus:** Returns
    status object with progress (0.0-1.0), speed_mbps, eta_seconds,
    state.

**8.6 Module 6 --- Statistics Collector (monitor/stats.py)**

  ------------------ ------------------------------------------------
  **Class**          NetworkStatsCollector
  **Dependencies**   collections.deque, threading, time
  **History**        60-second sliding window of per-second samples
  ------------------ ------------------------------------------------

**Methods**

-   **record_bytes(direction: \'send\'\|\'recv\', count: int):**
    Thread-safe accumulator. Called by TunnelManager on every
    send/receive.

-   **get_bandwidth_series() → dict:** Returns {\'timestamps\':
    \[\...\], \'upload_bps\': \[\...\], \'download_bps\': \[\...\]} for
    last 60 seconds.

-   **get_totals() → dict:** Returns {\'total_sent\': int,
    \'total_received\': int, \'session_duration\': float}.

-   **measure_latency(node_id, tunnel_manager) → float:** Sends PING,
    awaits PONG, returns RTT in milliseconds.

**9. Technology Stack**

**9.1 Python Core Libraries**

  ----------------------- ------------- ----------------------------------------------------------------------
  **Library**             **Version**   **Purpose**
  oqs                     \>=0.9.0      Open Quantum Safe Python bindings for liboqs --- provides ML-KEM-768
  cryptography            \>=42.0.0     AES-256-GCM, HKDF, HMAC --- from hazmat primitives
  streamlit               \>=1.35.0     GUI framework for both server and client dashboards
  plotly                  \>=5.20.0     Interactive charts: line graphs, gauges, bar charts
  pandas                  \>=2.2.0      Data manipulation for chart datasets and transfer history
  streamlit-autorefresh   \>=1.0.1      Auto-refresh Streamlit pages at configurable intervals
  sqlite3                 stdlib        Blockchain and message persistence
  socket                  stdlib        TCP networking
  threading               stdlib        Concurrent connection handling and background tasks
  concurrent.futures      stdlib        Thread pool for file transfer workers
  hashlib                 stdlib        SHA3-256 for blockchain and file integrity
  struct                  stdlib        Binary packet format packing/unpacking
  uuid                    stdlib        Transfer ID and session ID generation
  logging                 stdlib        Structured application logging
  pathlib                 stdlib        Cross-platform file path handling (Windows and macOS compatible)
  json                    stdlib        Configuration files and blockchain JSON persistence
  ----------------------- ------------- ----------------------------------------------------------------------

**9.2 External System Dependencies**

-   **liboqs (C library):** Must be installed on the system. The oqs
    Python package includes precompiled wheels for Windows (x64) and
    macOS (arm64, x86_64). No manual compilation required on supported
    platforms.

-   **Python:** 3.10 or higher required. 3.11 recommended for
    performance. Must be available in system PATH.

-   **pip:** For dependency installation via requirements.txt.

**9.3 Installation and Setup**

The project must include a requirements.txt file listing all
dependencies with pinned minimum versions. A setup script (setup.py or
start_server.bat / start_server.sh) must automate: pip install -r
requirements.txt, validation that liboqs is importable, and launching
the respective application. The scripts must work on both Windows
(PowerShell/CMD) and macOS (zsh/bash) without modification to the core
Python code.

**10. Non-Functional Specifications (NFS)**

**10.1 Performance Requirements**

  ---------------------------- ---------------------------- --------------------------------------------------------------------------
  **Metric**                   **Target**                   **Notes**
  ML-KEM-768 Key Generation    \< 5ms                       Per key pair on modern hardware (Intel i5/M1 equivalent)
  ML-KEM Handshake (total)     \< 50ms                      Includes key gen, encapsulation, decapsulation, HKDF over LAN
  Encryption overhead vs raw   \< 30%                       AES-256-GCM throughput must not exceed 30% overhead vs unencrypted
  File transfer throughput     \> 100 MB/s                  On localhost/LAN. Network-bound on WAN. Thread pool enables parallelism.
  Concurrent file transfers    Unlimited (pool)             Thread pool queues all requests. Default 4 workers, configurable.
  Message delivery latency     \< 100ms                     LAN round-trip for a short text message from client to client via server
  Max simultaneous clients     50 (min)                     Server must handle 50 concurrent clients without degradation
  Blockchain verification      \< 500ms for 10,000 blocks   Full chain re-verification of a 10,000-block chain
  Dashboard refresh lag        \< 200ms                     GUI updates must appear within 200ms of data change
  Server memory per client     \< 5 MB                      Per-connection overhead including session keys and buffers
  ---------------------------- ---------------------------- --------------------------------------------------------------------------

**10.2 Security Requirements**

-   **NFS-SEC-01 --- No Classical Cryptography:** The system must
    contain zero usage of RSA, ECC, ECDH, DH, or any classical
    asymmetric cryptography for key exchange. Violation of this
    requirement is a critical defect.

-   **NFS-SEC-02 --- Private Key Isolation:** Private keys must never be
    serialized to disk or transmitted over any network interface. They
    exist only in process memory during the session lifetime.

-   **NFS-SEC-03 --- Nonce Uniqueness:** AES-256-GCM nonces must be
    unique per (key, message) pair. Nonce reuse breaks GCM security.
    Implementation must use cryptographically secure random nonces
    (os.urandom(12)) per packet.

-   **NFS-SEC-04 --- Authentication Tag Verification:** Every received
    encrypted packet must have its GCM authentication tag verified
    before the plaintext is used. Packets with invalid tags must be
    silently dropped and logged.

-   **NFS-SEC-05 --- Blockchain Integrity on Startup:** Both server and
    client must verify the full blockchain integrity on every startup.
    If verification fails, the application must halt with an error and
    not proceed to accept connections.

-   **NFS-SEC-06 --- Key Rotation:** Session keys (AES-256 and HMAC)
    must be rotated on a configurable schedule (default: 1 hour). Key
    rotation is performed by executing a new ML-KEM handshake without
    dropping the connection.

-   **NFS-SEC-07 --- No Plaintext Logging:** Log files must never
    contain plaintext message content, private keys, or AES session
    keys. Only metadata (node IDs, timestamps, byte counts, status
    codes) is logged.

-   **NFS-SEC-08 --- Input Validation:** All received packets must be
    validated for correct size, type field, and structure before
    processing. Malformed packets are dropped and the sender is flagged.

**10.3 Reliability Requirements**

-   **NFS-REL-01 --- Connection Recovery:** If the TCP connection drops
    unexpectedly, the client must automatically attempt reconnection
    with exponential backoff (1s, 2s, 4s, 8s, up to 60s). After
    reconnection, a full new ML-KEM handshake is performed.

-   **NFS-REL-02 --- File Transfer Resume:** If a connection drops
    mid-transfer, the transfer is marked as FAILED. The user is notified
    and can manually retry. Automatic resume is not required but the
    transfer state must be cleanly cleared.

-   **NFS-REL-03 --- Data Integrity Guarantee:** Every file transfer is
    integrity-verified with SHA3-256. A transfer is only marked COMPLETE
    after hash verification passes.

-   **NFS-REL-04 --- Blockchain Persistence:** The blockchain is
    persisted atomically (write to temp file then rename) on every block
    append to prevent corruption from crashes.

-   **NFS-REL-05 --- Server Uptime:** The server application must remain
    stable under continuous operation for 72+ hours without memory leaks
    or performance degradation.

**10.4 Compatibility Requirements**

-   **NFS-COM-01 --- Operating Systems:** The application must run
    without code changes on Windows 10 (build 1903+), Windows 11, macOS
    12 (Monterey), and macOS 13/14. No OS-specific code paths are
    permitted except in startup scripts.

-   **NFS-COM-02 --- Python Version:** Must support Python 3.10, 3.11,
    and 3.12. Must not use any syntax or APIs specific to 3.13+.

-   **NFS-COM-03 --- File System Paths:** All file path operations must
    use pathlib.Path for cross-platform compatibility. No hardcoded path
    separators (/ or \\\\).

-   **NFS-COM-04 --- Port Compatibility:** Default server port is 5555
    (configurable). The application must handle the case where the port
    is already in use and report a clear error.

-   **NFS-COM-05 --- Browser Compatibility:** Streamlit opens in the
    system default browser. GUI must function correctly in Chrome 120+,
    Firefox 120+, Edge 120+, and Safari 17+.

-   **NFS-COM-06 --- Architecture:** The oqs package provides
    precompiled wheels for x86_64 and arm64 (Apple Silicon). Both
    architectures must be supported.

**10.5 Scalability Requirements**

-   **NFS-SCA-01 --- Client Threads:** Thread-per-client model with
    Python threading. The threading module with daemon threads must be
    used. The design must accommodate migration to asyncio in the future
    without architectural changes.

-   **NFS-SCA-02 --- File Transfer Pool:** The thread pool size for file
    transfers is configurable via config. Increasing the pool size
    linearly increases concurrent transfer throughput up to network
    saturation.

-   **NFS-SCA-03 --- Blockchain Growth:** The blockchain is append-only.
    With 50 clients doing daily key rotations, the blockchain grows by
    \~50 blocks/day. At 1184 bytes per public key plus metadata, this is
    approximately 65 KB/day. The SQLite-backed storage handles millions
    of blocks efficiently.

**10.6 Maintainability Requirements**

-   **NFS-MNT-01 --- Logging:** All modules must log via Python\'s
    logging module to a rotating file handler (max 10 MB per file, keep
    5 files) and optionally to stdout. Log levels: DEBUG, INFO, WARNING,
    ERROR, CRITICAL.

-   **NFS-MNT-02 --- Configuration:** All tunable parameters (port,
    host, chunk size, pool size, refresh intervals, key rotation
    interval) must be in JSON configuration files. No hardcoded
    operational parameters.

-   **NFS-MNT-03 --- Error Handling:** All network operations,
    cryptographic operations, and file I/O must be wrapped in try-except
    blocks with specific exception types. Generic bare except clauses
    are prohibited.

-   **NFS-MNT-04 --- Code Structure:** Each Python module must be under
    500 lines. Functionality must be separated into the modules defined
    in Section 2.2. No circular imports.

**11. Configuration File Specification**

**11.1 Server Configuration (config/server.json)**

The following JSON structure defines all server configuration
parameters:

+-----------------------------------------------------+
| **config/server.json --- Required Fields**          |
+-----------------------------------------------------+
| { \"host\": \"0.0.0.0\",                            |
|                                                     |
| \"port\": 5555,                                     |
|                                                     |
| \"max_clients\": 50,                                |
|                                                     |
| \"key_rotation_interval_seconds\": 3600,            |
|                                                     |
| \"file_transfer_workers\": 4,                       |
|                                                     |
| \"heartbeat_interval_seconds\": 30,                 |
|                                                     |
| \"heartbeat_timeout_seconds\": 10,                  |
|                                                     |
| \"blockchain_verify_interval_seconds\": 60,         |
|                                                     |
| \"blockchain_json_path\": \"data/blockchain.json\", |
|                                                     |
| \"blockchain_db_path\": \"data/blockchain.db\",     |
|                                                     |
| \"log_file\": \"logs/server.log\",                  |
|                                                     |
| \"log_level\": \"INFO\",                            |
|                                                     |
| \"dashboard_port\": 8501                            |
|                                                     |
| }                                                   |
+-----------------------------------------------------+

**11.2 Client Configuration (config/client.json)**

+------------------------------------------------------------+
| **config/client.json --- Required Fields**                 |
+------------------------------------------------------------+
| { \"server_host\": \"127.0.0.1\",                          |
|                                                            |
| \"server_port\": 5555,                                     |
|                                                            |
| \"username\": \"client_display_name\",                     |
|                                                            |
| \"auto_accept_files\": true,                               |
|                                                            |
| \"downloads_dir\": \"downloads\",                          |
|                                                            |
| \"file_transfer_workers\": 4,                              |
|                                                            |
| \"key_rotation_interval_seconds\": 3600,                   |
|                                                            |
| \"reconnect_max_attempts\": 10,                            |
|                                                            |
| \"blockchain_json_path\": \"data/blockchain_client.json\", |
|                                                            |
| \"blockchain_db_path\": \"data/blockchain_client.db\",     |
|                                                            |
| \"messages_db_path\": \"data/messages.db\",                |
|                                                            |
| \"log_file\": \"logs/client.log\",                         |
|                                                            |
| \"log_level\": \"INFO\",                                   |
|                                                            |
| \"dashboard_port\": 8502                                   |
|                                                            |
| }                                                          |
+------------------------------------------------------------+

**12. Project Directory Structure**

+-----------------------------------------------------------------+
| **Complete Project Directory Layout**                           |
+-----------------------------------------------------------------+
| aegiscrypt/                                                     |
|                                                                 |
| ├── aegiscrypt_server.py \# Server entry point                  |
|                                                                 |
| ├── aegiscrypt_client.py \# Client entry point                  |
|                                                                 |
| ├── requirements.txt \# All Python dependencies                 |
|                                                                 |
| ├── start_server.bat / .sh \# Platform startup scripts          |
|                                                                 |
| ├── start_client.bat / .sh                                      |
|                                                                 |
| ├── config/                                                     |
|                                                                 |
| │ ├── server.json                                               |
|                                                                 |
| │ └── client.json                                               |
|                                                                 |
| ├── crypto/                                                     |
|                                                                 |
| │ ├── \_\_init\_\_.py                                           |
|                                                                 |
| │ ├── kem.py \# ML-KEM-768 key operations                       |
|                                                                 |
| │ └── symmetric.py \# AES-256-GCM + HKDF                        |
|                                                                 |
| ├── blockchain/                                                 |
|                                                                 |
| │ ├── \_\_init\_\_.py                                           |
|                                                                 |
| │ ├── ledger.py \# Blockchain data model and operations         |
|                                                                 |
| │ └── sync.py \# Ledger synchronization protocol                |
|                                                                 |
| ├── network/                                                    |
|                                                                 |
| │ ├── \_\_init\_\_.py                                           |
|                                                                 |
| │ ├── tunnel.py \# VPN tunnel manager                           |
|                                                                 |
| │ ├── file_transfer.py \# Chunked encrypted file transfer       |
|                                                                 |
| │ ├── messaging.py \# Encrypted messaging                       |
|                                                                 |
| │ └── protocol.py \# Packet type constants and structures       |
|                                                                 |
| ├── monitor/                                                    |
|                                                                 |
| │ ├── \_\_init\_\_.py                                           |
|                                                                 |
| │ └── stats.py \# Network statistics collector                  |
|                                                                 |
| ├── gui/                                                        |
|                                                                 |
| │ ├── \_\_init\_\_.py                                           |
|                                                                 |
| │ ├── server_dashboard.py \# Streamlit server app               |
|                                                                 |
| │ ├── client_dashboard.py \# Streamlit client app               |
|                                                                 |
| │ └── components.py \# Shared CSS, animated components          |
|                                                                 |
| ├── data/ \# Runtime data (blockchain, messages) --- gitignored |
|                                                                 |
| │ ├── blockchain.json                                           |
|                                                                 |
| │ ├── blockchain.db                                             |
|                                                                 |
| │ └── messages.db                                               |
|                                                                 |
| ├── logs/ \# Rotating log files --- gitignored                  |
|                                                                 |
| └── downloads/ \# Received files directory                      |
+-----------------------------------------------------------------+

**13. Inter-Process Communication --- Server Backend and Streamlit GUI**

Because Streamlit runs its GUI in a separate process (or thread), the
backend network engine and the GUI must share state. The following
architecture must be used:

**13.1 Shared State via Python multiprocessing.Manager or
threading.shared_state**

A SharedState singleton object is created in the main process. It
contains thread-safe data structures (Queue, deque, dict with Lock) that
both the backend network threads and the Streamlit GUI process can
access. Streamlit reads from SharedState on each refresh cycle. The
network backend writes to SharedState on every event (new connection,
received bytes, new message, new block).

**13.2 Communication Queues**

-   **stats_queue:** Queue of (timestamp, upload_bytes, download_bytes)
    tuples. Stats collector pushes entries every second. GUI reads to
    populate charts.

-   **message_queue:** Queue of message dicts. Network layer pushes on
    message receipt. GUI reads and displays.

-   **transfer_queue:** Queue of transfer status updates. File transfer
    engine pushes progress updates. GUI reads to update progress bars.

-   **event_log:** deque(maxlen=50) of security event strings. Appended
    by network events. GUI displays all entries.

-   **client_registry_snapshot:** A dict copy (taken with Lock) of the
    current client registry, updated every 2 seconds. GUI reads this
    dict for client list display.

-   **blockchain_snapshot:** A list copy of current blockchain blocks,
    updated on every block append. GUI reads for blockchain table
    display.

**13.3 GUI Launch Method**

The Streamlit GUI is launched from the main entry point using
subprocess.Popen(\[\'streamlit\', \'run\', \'gui/server_dashboard.py\',
\'\--server.port\', str(dashboard_port)\]). The SharedState object is
passed via a global module-level variable in a shared_state.py singleton
module that both the main process and the Streamlit process import. On
macOS and Windows, this works via in-process threading when Streamlit is
launched in the same Python process using streamlit.web.bootstrap.run()
directly.

**14. Error Codes and Protocol Status Codes**

  ---------- ------------------------- ---------------------------------------------------------------------
  **Code**   **Name**                  **Description / Action**
  0x00       SUCCESS                   Operation completed successfully
  0x01       HANDSHAKE_FAILED          ML-KEM handshake rejected --- invalid ciphertext or public key
  0x02       CHAIN_INVALID             Blockchain integrity verification failed --- connection rejected
  0x03       AUTH_TAG_INVALID          GCM authentication tag mismatch --- packet dropped, sender flagged
  0x04       NODE_NOT_FOUND            Destination Node ID not in client registry
  0x05       TRANSFER_INTEGRITY_FAIL   File SHA3-256 hash mismatch after reassembly --- file deleted
  0x06       MAX_CLIENTS_REACHED       Server has reached maximum client limit --- connection refused
  0x07       DUPLICATE_NODE            Node ID already registered and connection is active
  0x08       SYNC_DIVERGE              Blockchain sync detected a diverged chain --- full re-sync required
  0x09       KEY_VERSION_MISMATCH      Public key lookup found multiple versions --- latest version used
  0x0A       PACKET_MALFORMED          Received packet does not conform to expected format --- dropped
  0x0B       TIMEOUT                   Operation timed out (heartbeat, file transfer, handshake)
  0x0C       KICKED                    Client was forcibly disconnected by server operator
  ---------- ------------------------- ---------------------------------------------------------------------

**15. Implementation Notes and Critical Constraints**

**15.1 liboqs Installation**

The oqs Python package is available on PyPI as \'oqs\'. It bundles
precompiled liboqs binaries for Windows (x64), macOS (x86_64 and arm64).
Installation is: pip install oqs. The algorithm identifier to use in
oqs.KeyEncapsulation() is \'Kyber768\'. Verify installation with: python
-c \"import oqs; print(oqs.get_enabled_kem_mechanisms())\" and confirm
\'Kyber768\' appears in the output.

**15.2 Streamlit State Management**

Streamlit reruns the entire script on every user interaction or
auto-refresh. Therefore, all network state must be stored outside the
Streamlit script (in the SharedState singleton). Use st.session_state
only for UI-specific ephemeral state (current page, selected peer, draft
message text). Never store socket objects, thread handles, or encryption
keys in st.session_state.

**15.3 Thread Safety**

The blockchain ledger, client registry, and all shared queues must be
protected by threading.Lock or use thread-safe data structures
(queue.Queue). Any operation that reads-then-writes the client registry
or blockchain must hold the lock for the entire operation to prevent
race conditions.

**15.4 Windows Socket Behavior**

On Windows, socket.SO_REUSEADDR behavior differs from Unix. Use
socket.SO_EXCLUSIVEADDRUSE on Windows (detected via sys.platform ==
\'win32\') instead of SO_REUSEADDR to prevent port hijacking. On
macOS/Linux, use SO_REUSEADDR as normal.

**15.5 Large File Handling**

Files of arbitrary size are supported by the chunked transfer design.
There is no maximum file size. Files are read in 1 MB chunks using
file.read(CHUNK_SIZE) to avoid loading the entire file into memory. For
very large files (\>1 GB), the file transfer engine must report accurate
progress to the dashboard by tracking bytes_sent / total_bytes.

**15.6 Streamlit and Plotly Chart Updates**

For smooth real-time chart updates, use st.empty() containers and
replace the chart in-place on each refresh cycle rather than appending
new chart elements. Use plotly.graph_objects.Figure with
fig.update_traces() for data updates to enable client-side animation.
Set the chart\'s uirevision parameter to a constant value to prevent the
chart from resetting zoom on data updates.

**15.7 Custom CSS Injection**

Inject the full custom CSS at the top of each Streamlit dashboard script
using: st.markdown(\'\<style\>\[CSS here\]\</style\>\',
unsafe_allow_html=True). Load Google Fonts (Inter and JetBrains Mono)
via a \@import url() in the CSS. Apply dark theme globally using CSS
variable overrides on the :root and .stApp selectors. Override
Streamlit\'s default component styles using specific CSS selectors
(e.g., .stButton \> button, .stDataFrame, .stMetric).

**15.8 Simultaneous Multi-Client File Transfer**

When a user sends a file to N clients simultaneously, N independent
FileTransferTask objects are created and submitted to the thread pool.
Each task has its own transfer_id, progress tracker, and socket write
channel. They operate completely independently. The sending side shows N
separate progress bars. Each receiving client handles its transfer
independently. If one destination fails, others continue unaffected.

**16. Testing Requirements**

**16.1 Functional Test Scenarios**

  -------- ---------------------------------------------------------------- ------------------------------------------------------------------------------------------
  **ID**   **Test Case**                                                    **Expected Outcome**
  T-01     Single client connects to server                                 ML-KEM handshake completes, blockchain sync succeeds, client appears on server dashboard
  T-02     10 clients connect simultaneously                                All 10 connect within 5 seconds, server dashboard shows all 10 active
  T-03     Client-to-client text message                                    Message delivered within 100ms, appears in recipient\'s chat panel
  T-04     Transfer 1KB file to 1 client                                    Transfer completes, SHA3-256 verified, file on receiver matches original
  T-05     Transfer 1GB file to 1 client                                    Transfer completes with correct integrity, no memory errors, progress shown
  T-06     Transfer same file to 5 clients simultaneously                   All 5 receive correct file, all 5 progress bars active, all complete
  T-07     Transfer 3 different files simultaneously to different clients   All 3 transfers run in parallel, all complete with integrity verified
  T-08     Tamper a blockchain block on client                              Integrity check detects tampering, connection rejected, event logged
  T-09     Client disconnects ungracefully (kill process)                   Server detects via heartbeat timeout, removes from registry within 40s
  T-10     Server operator kicks a client                                   Client receives KICK packet, disconnects, server shows client removed
  T-11     Client auto-reconnects after disconnect                          Reconnects with exponential backoff, full new handshake on reconnect
  T-12     Broadcast message to all clients                                 All connected clients receive the message simultaneously
  T-13     Key rotation event                                               New ML-KEM handshake triggered, new block added to blockchain, traffic uninterrupted
  T-14     Run on Windows 11 and macOS 14                                   Application starts, connects, transfers files identically on both platforms
  -------- ---------------------------------------------------------------- ------------------------------------------------------------------------------------------

**16.2 Cryptographic Verification Tests**

-   Verify that ML-KEM encapsulation output (ciphertext) is 1088 bytes
    and shared secret is 32 bytes.

-   Verify that decapsulation with the correct private key produces the
    identical shared secret.

-   Verify that decapsulation with an incorrect private key produces a
    different shared secret (KEM security).

-   Verify that AES-256-GCM with a tampered auth tag raises an exception
    (not silently succeeds).

-   Verify that blockchain verify_chain() returns False when any
    block\'s content is modified.

-   Verify that HKDF with the same inputs always produces the same
    output (deterministic).

**17. Appendix --- Quick Reference Specification Table**

  --------------------------------- ---------------------------------------------------
  ML-KEM Public Key Size            1184 bytes
  ML-KEM Private Key Size           2400 bytes
  ML-KEM Ciphertext Size            1088 bytes
  ML-KEM Shared Secret Size         32 bytes
  Quantum Security Level (ML-KEM)   128-bit
  AES Key Size                      256 bits (32 bytes)
  GCM Nonce Size                    96 bits (12 bytes)
  GCM Auth Tag Size                 128 bits (16 bytes)
  HMAC Key Size (HKDF-derived)      32 bytes
  Hash Algorithm (Blockchain)       SHA3-256
  Hash Output Size                  256 bits (32 bytes) = 64 hex chars
  Node ID Format                    SHA3-256(public_key).hexdigest() --- 64 hex chars
  Genesis Block previous_hash       \'0\' × 64
  File Transfer Chunk Size          1,048,576 bytes (1 MB)
  Default Server Port               5555 (TCP)
  Default Dashboard Port (Server)   8501
  Default Dashboard Port (Client)   8502
  Heartbeat Interval                30 seconds
  Heartbeat Timeout                 10 seconds
  Default Key Rotation Interval     3600 seconds (1 hour)
  Default File Transfer Workers     4 threads
  Max Log File Size                 10 MB (rotate, keep 5 files)
  Blockchain Stats Refresh Rate     30 seconds (GUI)
  Traffic Graph Refresh Rate        1 second (GUI)
  Client List Refresh Rate          5 seconds (GUI)
  Message Panel Refresh Rate        1 second (GUI)
  Reconnect Strategy                Exponential backoff: 1s, 2s, 4s, 8s, \... max 60s
  Primary GUI Framework             Streamlit 1.35+
  Charting Library                  Plotly 5.20+
  Primary Font                      Inter (via Google Fonts)
  Monospace Font                    JetBrains Mono (via Google Fonts)
  Background Color (Dark Theme)     \#0A0F1E
  Accent Color                      \#00A8CC
  Success Color                     \#00E676
  Error Color                       \#FF5252
  Target Platforms                  Windows 10/11, macOS 12/13/14 (x86_64 and arm64)
  Python Version Support            3.10, 3.11, 3.12
  Min Concurrent Clients            50
  --------------------------------- ---------------------------------------------------

*End of AegisCrypt SRS + NFS Document --- Version 1.0.0*
