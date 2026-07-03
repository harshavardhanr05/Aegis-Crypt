"""
gui/client_dashboard.py — AegisCrypt Client Dashboard
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import time
from pathlib import Path
import subprocess
import platform
import os
import sys
from streamlit_autorefresh import st_autorefresh

# Import shared state
sys.path.append(os.getcwd())
try:
    from shared.state import shared_state
    from gui.components import DARK_THEME_CSS
except ImportError:
    # Handle development paths
    pass

st.set_page_config(page_title="AegisCrypt Client", layout="wide", page_icon="🛡️")
st.markdown(f"<style>{DARK_THEME_CSS}</style>", unsafe_allow_html=True)

# Sync from backend process
config_path_env = os.environ.get('AEGIS_CONFIG')
sync_file = "data/client_state.json"
command_file = "data/client_commands.json"

if config_path_env:
    try:
        import json
        with open(config_path_env) as f:
            cfg = json.load(f)
            sync_file = cfg.get('state_sync_file', sync_file)
            command_file = cfg.get('command_bridge_file', command_file)
    except:
        pass

shared_state.set_sync_file(sync_file)
shared_state.set_command_bridge_file(command_file)
shared_state.load_sync()

st.sidebar.title("🛡️ AegisCrypt")

status_class = "status-badge-connected" if shared_state.is_connected else "status-badge-disconnected"
status_text = "CONNECTED" if shared_state.is_connected else "DISCONNECTED"
st.sidebar.markdown(f"<div class='{status_class}'>{status_text}</div>", unsafe_allow_html=True)

st.sidebar.divider()
st.sidebar.markdown(f"**Username:** {shared_state.own_username}")
st.sidebar.markdown(f"**My Node ID:**  \n<span class='mono'>{str(shared_state.own_node_id)[:16]}...</span>", unsafe_allow_html=True)
st.sidebar.divider()

page = st.sidebar.radio("Navigation", ["Home", "Peers", "Messages", "Files", "Blockchain", "Security", "Monitor"])

@st.fragment(run_every=2)
def render_home():
    shared_state.load_sync()
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Session Info")
        status_text_local = "CONNECTED" if shared_state.is_connected else "DISCONNECTED"
        st.markdown(f"**Status:** {status_text_local}")
        if shared_state.is_connected:
            duration = int(time.time() - shared_state.session_start)
            st.markdown(f"**Up Time:** {duration // 60}m {duration % 60}s")
        st.markdown("**Encryption:** ML-KEM-768 + AES-256-GCM")
        st.markdown("**Infrastructure:** Decentralized Blockchain Ledger")
        
    with col2:
        st.subheader("System Health")
        with shared_state.blockchain_lock:
            v = shared_state.blockchain_valid
        st.markdown(f"**Blockchain Integrity:** {'✅ SECURE' if v else '❌ TAMPERED'}")
        st.markdown(f"**Key Rotation:** Active (Every 60m)")

if page == "Home":
    st.title("AegisCrypt Secure Terminal")
    render_home()

elif page == "Peers":
    st.title("Network Peers")
    clients = shared_state.get_clients_snapshot()
    
    if clients:
        st.write("Clients currently online in the AegisCrypt network:")
        for nid, info in clients.items():
            if nid == shared_state.own_node_id:
                continue
            
            with st.container():
                st.markdown(f"""
                <div class='stMetric' style='margin-bottom:10px;'>
                    <span style='color:var(--accent-color); font-weight:bold;'>{info.get('username', 'Unknown')}</span> | 
                    <span class='mono'>{nid[:16]}...</span> | 
                    <span style='color:var(--accent-green);'>ONLINE</span>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No other peers currently online.")

@st.fragment(run_every=2)
def render_chat_history():
    shared_state.load_sync()
    with shared_state.messages_lock:
        msgs = list(shared_state.messages)
    
    if msgs:
        st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
        for m in msgs: # Show in order (not reversed for bubble flow)
            align = "sent" if m['sender_node_id'] == shared_state.own_node_id else "received"
            username = "Me" if align == "sent" else m['sender_username']
            
            st.markdown(f"""
            <div class='chat-bubble {align}'>
                <div class='sender'>{username}</div>
                <div>{m['content']}</div>
                <div class='msg-time'>{time.strftime('%H:%M:%S', time.localtime(m['timestamp']))}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No messages yet. Start a secure conversation!")

if page == "Messages":
    st.title("Encrypted Messaging")
    
    # Destination selector
    clients = shared_state.get_clients_snapshot()
    peer_options = {"Broadcast (All)": "BROADCAST" + "0"*55}
    for nid, info in clients.items():
        if nid != shared_state.own_node_id:
            peer_options[f"{info.get('username')} ({nid[:8]})"] = nid
            
    col1, col2 = st.columns([3, 1])
    with col1:
        dest_name = st.selectbox("Send to:", options=list(peer_options.keys()))
    with col2:
        st.write("") # Spacer
        st.write("") 
        if st.button("Clear Chat", use_container_width=True):
            with shared_state.messages_lock:
                shared_state.messages.clear()
            st.rerun()

    dest_id = peer_options[dest_name]
    
    with st.form("message_form", clear_on_submit=True):
        msg_input = st.text_input("Enter message...", key="msg_input_field")
        submitted = st.form_submit_button("Send Secure Message")
        if submitted and msg_input:
            shared_state.command_bridge.add_command('SEND_MSG', {
                'content': msg_input,
                'destination_node_id': dest_id
            })
            st.success("Message queued.")
            time.sleep(0.1)

    st.divider()
    render_chat_history()

elif page == "Files":
    st.title("Secure File Transfer")
    
    uploaded_files = st.file_uploader("Upload files to send (High-capacity support enabled)", accept_multiple_files=True)
    
    clients = shared_state.get_clients_snapshot()
    peer_options = {}
    for nid, info in clients.items():
        if nid != shared_state.own_node_id:
            peer_options[f"{info.get('username')} ({nid[:8]})"] = nid
            
    if peer_options:
        dest_ids = st.multiselect("Select recipients:", options=list(peer_options.keys()))
        if st.button("Start Transfer") and uploaded_files and dest_ids:
            # We need to save the uploaded file to a temp location so the backend can read it
            temp_dir = Path("data/tmp_uploads")
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            for uploaded_file in uploaded_files:
                temp_path = temp_dir / uploaded_file.name
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                for dname in dest_ids:
                    did = peer_options[dname]
                    shared_state.command_bridge.add_command('SEND_FILE', {
                        'filepath': str(temp_path.absolute()),
                        'destination_node_id': did
                    })
            
            st.success(f"Queued {len(uploaded_files)} files for transfer.")
            time.sleep(0.5)
            st.rerun()
    
    st.divider()
    
    st.subheader("Transfer Activity")
    with shared_state.transfers_lock:
        transfers = dict(shared_state.transfers)
        
    if transfers:
        for tid, t in reversed(list(transfers.items())):
            with st.expander(f"File: {t.get('filename', tid[:8])} - {t['status']}", expanded=True):
                if 'progress' in t:
                    st.progress(t['progress'] / 100.0)
                    col_a, col_b = st.columns(2)
                    col_a.write(f"**Progress:** {t['progress']:.1f}%")
                    if 'speed' in t:
                        col_b.write(f"**Speed:** {t['speed']/1024:.1f} KB/s")
                
                if 'bytes_sent' in t:
                    st.write(f"**Transferred:** {t['bytes_sent']/1024:.1f} / {t['total_size']/1024:.1f} KB")

                if 'actual_hash' in t:
                    is_match = t.get('actual_hash') == t.get('expected_hash')
                    color = "#00E676" if is_match else "#DD2C00"
                    icon = "✅" if is_match else "❌"
                    label = "Integrity Verified" if is_match else "Integrity Failure"
                    st.markdown(f"{icon} <span style='color:{color}; font-weight:bold;'>{label}</span>", unsafe_allow_html=True)
                    if not is_match:
                        st.caption(f"Expected: {t.get('expected_hash', '')[:16]}...")
                        st.caption(f"Actual:   {t.get('actual_hash', '')[:16]}...")

                if 'message' in t:
                    if t['status'] == 'FAILED':
                        st.error(f"Error: {t['message']}")
                    elif t['status'] == 'COMPLETE':
                        st.success("File transfer completed successfully.")
                
                if t['status'] == 'COMPLETE' and 'filepath' in t:
                    fpath = t['filepath']
                    if Path(fpath).exists():
                        if st.button("📂 Open File", key=f"open_{tid}"):
                            try:
                                if platform.system() == "Windows":
                                    os.startfile(fpath)
                                elif platform.system() == "Darwin":
                                    subprocess.run(["open", fpath])
                                else:
                                    subprocess.run(["xdg-open", fpath])
                            except Exception as e:
                                st.error(f"Could not open file: {e}")
                    else:
                        st.warning("File no longer exists at original location.")
    else:
        st.info("No active or recent transfers.")
        st.caption("Shared files will appear here with real-time progress indicators.")

elif page == "Blockchain":
    st.title("Immutable Ledger")
    st.markdown("Peer public keys and identity proofs are managed on this post-quantum blockchain.")
    
    with shared_state.blockchain_lock:
        blocks = list(shared_state.blockchain_blocks)
        is_valid = shared_state.blockchain_valid
    
    status_color = "#00E676" if is_valid else "#FF3D00"
    st.markdown(f"**Chain Status:** <span style='color:{status_color};'>{'INTEGRITY VERIFIED' if is_valid else 'TAMPERED'}</span>", unsafe_allow_html=True)
    
    if blocks:
        df = pd.DataFrame([
            {
                "Index": b["block_index"],
                "Node ID": f"{b['node_id'][:12]}...",
                "Type": b["node_type"],
                "Hash": f"{b['block_hash'][:16]}...",
                "Timestamp": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(b['timestamp']))
            } for b in reversed(blocks)
        ])
        st.table(df)
    else:
        st.info("No blocks synchronized yet.")

elif page == "Security":
    st.title("Quantum Security Protocols")
    
    st.subheader("Encryption Suite")
    st.info("Algorithm: ML-KEM-768 (Module-Lattice-Based Key-Encapsulation Mechanism)")
    st.warning("Cipher: AES-256-GCM (Authenticated Encryption)")
    
    st.subheader("Current Session")
    st.write(f"**Session Start:** {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(shared_state.session_start))}")
    st.write(f"**Server Node ID:** {shared_state.server_node_id}")
    
    if shared_state.is_connected:
        st.success("Secure Tunnel Established")
        st.markdown("**Key Exchange:** RECIPROCAL_ENHANCED (Handshake Verified)")
    else:
        st.error("Disconnected")

@st.fragment(run_every=2)
def render_monitor():
    shared_state.load_sync()
    bw = shared_state.get_bandwidth_series()
    if bw['timestamps']:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
            y=[b/1024 for b in bw['upload_bps']],
            name='UL (KB/s)',
            line=dict(color='#00A8CC')
        ))
        fig.add_trace(go.Scatter(
            x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
            y=[b/1024 for b in bw['download_bps']],
            name='DL (KB/s)',
            line=dict(color='#00E676')
        ))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#E0E6F0', height=300)
        st.plotly_chart(fig, use_container_width=True)
        
    col1, col2 = st.columns(2)
    with shared_state.stats_lock:
        col1.metric("Total Sent", f"{shared_state.total_bytes_sent/1e3:.1f} KB")
        col2.metric("Total Received", f"{shared_state.total_bytes_received/1e3:.1f} KB")

if page == "Monitor":
    st.title("Network Monitor")
    render_monitor()
