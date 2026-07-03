"""
test_system.py — Automated Multi-Client Test Script
Spawns a server and two clients, then verifies P2P messaging.
"""
import subprocess
import time
import json
import os
import signal
from pathlib import Path

def run_test():
    print("🚀 Starting Automated AegisCrypt System Test...")
    
    # Clean old data
    os.system("rm data/*.json data/*.db logs/*.log 2>/dev/null")
    os.system("rm downloads/*.bin downloads_client2/*.bin 2>/dev/null")
    Path("data/tmp_uploads").mkdir(parents=True, exist_ok=True)

    # 1. Start Server
    print("--- Starting Server ---")
    server_proc = subprocess.Popen([
        "python3", "aegiscrypt_server.py"
    ], stdout=subprocess.DEVNULL)
    time.sleep(5)

    # 2. Start Client 1
    print("--- Starting Client 1 ---")
    client1_proc = subprocess.Popen([
        "python3", "aegiscrypt_client.py", "--config", "config/client.json"
    ], stdout=subprocess.DEVNULL)
    time.sleep(5)

    # 3. Start Client 2
    print("--- Starting Client 2 ---")
    client2_proc = subprocess.Popen([
        "python3", "aegiscrypt_client.py", "--config", "config/client2.json"
    ], stdout=subprocess.DEVNULL)
    time.sleep(5)

    try:
        # 4. Verify Connection (Wait for Handshake)
        print("--- Verifying Connections ---")
        time.sleep(8) # More time for handshake
        
        # Check server state
        with open("data/server_state.json", "r") as f:
            srv_state = json.load(f)
            clients = srv_state.get("clients", {})
            print(f"Server sees {len(clients)} clients.")
            print(f"Client List: {list(clients.keys())}")
            for nid, info in clients.items():
                print(f"  - Node {nid[:8]}: {info.get('username')}")
            
            if len(clients) < 2:
                print("❌ FAIL: Server did not see both clients.")
                return

        for nid, info in clients.items():
            if info.get('username') == "AegisCrypt User":
                client1_id = nid
            elif info.get('username') == "AegisClient_2":
                client2_id = nid
        
        print(f"Detected C1: {client1_id}, C2: {client2_id}")

        # 5. Test P2P Messaging (C1 -> C2)
        print(f"--- Testing Messaging: Client 1 -> Client 2 ---")
        test_msg = "Automated test message! " + str(time.time())
        msg_cmd = {
            "type": "SEND_MSG",
            "data": {
                "content": test_msg,
                "destination_node_id": client2_id
            }
        }
        
        with open("data/client_commands.json", "w") as f:
            json.dump([msg_cmd], f)
        
        time.sleep(5)
        
        # Check Client 2 log
        print("--- Verifying Message Reception ---")
        with open("logs/client2.log", "r") as f:
            if "Message RECEIVED" in f.read():
                print("✅ PASS: Client 2 log shows message RECEIVED.")
            else:
                print("❌ FAIL: Message delivery verification failed.")

        # 6. Test File Transfer (C1 -> C2)
        print("--- Testing File Transfer: Client 1 -> Client 2 ---")
        src_file = Path("data/test_file.bin")
        # Get source hash
        os.system(f"openssl dgst -sha3-256 {src_file} > data/source_hash.txt")
        with open("data/source_hash.txt", "r") as f:
            source_hash = f.read().split('= ')[1].strip()
            
        file_cmd = {
            "type": "SEND_FILE",
            "data": {
                "filepath": str(src_file.absolute()),
                "destination_node_id": client2_id
            }
        }
        with open("data/client_commands.json", "w") as f:
            json.dump([file_cmd], f)
        
        print("Waiting for file transfer (25s)...")
        time.sleep(25)
        
        # Check if file exists in client 2 downloads
        downloaded_file = Path("downloads_client2/test_file.bin")
        if downloaded_file.exists():
            print(f"✅ PASS: File downloaded to {downloaded_file}")
            # Verify integrity
            os.system(f"openssl dgst -sha3-256 {downloaded_file} > data/result_hash.txt")
            with open("data/result_hash.txt", "r") as f:
                res = f.read()
                if source_hash in res:
                    print(f"✅ PASS: File integrity verified (Hash matched: {source_hash[:16]}...)")
                else:
                    print(f"❌ FAIL: Hash mismatch. Expected: {source_hash}, Got: {res}")
            
            # 6.5 Check Client 2 state for metadata
            print("--- Verifying Metadata Persistence ---")
            try:
                with open("data/client2_state.json", "r") as f:
                    c2_state = json.load(f)
                    transfers = c2_state.get('transfers', {})
                    found_meta = False
                    for tid, t in transfers.items():
                        if t.get('status') == 'COMPLETE':
                            if 'actual_hash' in t and 'filepath' in t:
                                print(f"✅ PASS: Metadata found (Path: {t['filepath']})")
                                found_meta = True
                                break
                    if not found_meta:
                        print("❌ FAIL: Metadata not found or incomplete in client state.")
            except Exception as e:
                print(f"❌ FAIL: Error reading client state: {e}")
        else:
            print("❌ FAIL: File not found in downloads_client2.")

        # 7. Test Admin Kick (Server -> C1)
        print("--- Testing Admin Control: Kicking Client 1 ---")
        if client1_id:
            kick_cmd = {
                "type": "KICK_CLIENT",
                "data": {"node_id": client1_id, "reason": "Automated Kick Test"}
            }
            with open("data/server_commands.json", "w") as f:
                json.dump([kick_cmd], f)
            
            time.sleep(5)
            
            # Check if C1 is gone from server state
            with open("data/server_state.json", "r") as f:
                srv_state = json.load(f)
                if client1_id not in srv_state.get("clients", {}):
                    print("✅ PASS: Client 1 successfully kicked and removed from server state.")
                else:
                    print("❌ FAIL: Client 1 still present in server state.")
        else:
            print("❌ FAIL: No Client 1 ID to kick.")

    finally:
        print("--- Cleaning Up Processes ---")
        for proc in [server_proc, client1_proc, client2_proc]:
            os.kill(proc.pid, signal.SIGTERM)
        
        # Final kill to be safe
        os.system("ps aux | grep aegiscrypt | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null")

if __name__ == "__main__":
    run_test()
