"""
gui/server_dashboard.py — AegisCrypt Server Dashboard
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import time
import sys
import os

# Import shared state
sys.path.append(os.getcwd())
try:
    from shared.state import shared_state
    from gui.components import DARK_THEME_CSS
except ImportError:
    pass

st.set_page_config(page_title="AegisCrypt Server", layout="wide", page_icon="🔐")
st.markdown(f"<style>{DARK_THEME_CSS}</style>", unsafe_allow_html=True)

# Sync from backend process
shared_state.set_sync_file("data/server_state.json")
shared_state.load_sync()

# Sidebar
st.sidebar.title("🔐 AegisCrypt")
st.sidebar.markdown(f"**Server Node ID:**  \n<span class='mono'>{str(shared_state.own_node_id)[:16]}...</span>", unsafe_allow_html=True)
st.sidebar.divider()

page = st.sidebar.radio("Navigation", ["Dashboard", "Clients", "Exchanges", "Blockchain", "Analytics", "Security"])

# --- Fragment Definitions ---

@st.fragment(run_every=2)
def render_main_dashboard():
    shared_state.load_sync()
    col1, col2, col3, col4 = st.columns(4)
    
    with shared_state.clients_lock:
        n_clients = len(shared_state.clients)
    
    with shared_state.stats_lock:
        tb_sent = shared_state.total_bytes_sent
        tb_recv = shared_state.total_bytes_received
    
    col1.metric("Connected Clients", n_clients)
    col2.metric("Total Sent", f"{tb_sent/1e6:.2f} MB")
    col3.metric("Total Received", f"{tb_recv/1e6:.2f} MB")
    
    with shared_state.blockchain_lock:
        n_blocks = len(shared_state.blockchain_blocks)
        valid = shared_state.blockchain_valid
    
    status_text = "✅ VALID" if valid else "❌ TAMPERED"
    col4.metric("Chain Integrity", status_text)
    
    st.divider()
    
    # Bandwidth chart
    bw = shared_state.get_bandwidth_series()
    if bw['timestamps']:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
            y=[b/1024 for b in bw['upload_bps']],
            name='Upload (KB/s)',
            line=dict(color='#00A8CC', width=2),
            fill='tozeroy'
        ))
        fig.add_trace(go.Scatter(
            x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
            y=[b/1024 for b in bw['download_bps']],
            name='Download (KB/s)',
            line=dict(color='#00E676', width=2),
            fill='tozeroy'
        ))
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            title='Real-time Network Traffic',
            height=400,
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig, use_container_width=True, theme="streamlit")

@st.fragment(run_every=2)
def render_exchanges():
    shared_state.load_sync()
    with shared_state.exchanges_lock:
        exchanges = list(shared_state.exchanges)
    
    if exchanges:
        df_ex = pd.DataFrame(exchanges)
        df_ex['time'] = df_ex['timestamp'].apply(lambda x: time.strftime('%H:%M:%S', time.localtime(x)))
        df_ex = df_ex[['time', 'sender_id', 'dest_id', 'type', 'size', 'details']]
        df_ex['sender_id'] = df_ex['sender_id'].apply(lambda x: x[:12] + "...")
        df_ex['dest_id'] = df_ex['dest_id'].apply(lambda x: x[:12] + "..." if isinstance(x, str) else x)
        
        def color_type(val):
            if val == 'TEXT': return 'color: #00A8CC'
            if 'FILE' in val: return 'color: #FFD700'
            return ''
        
        st.dataframe(df_ex.style.applymap(color_type, subset=['type']), use_container_width=True)
        
        st.divider()
        col1, col2 = st.columns(2)
        text_count = len([e for e in exchanges if e['type'] == 'TEXT'])
        file_count = len([e for e in exchanges if 'FILE' in e['type']])
        col1.metric("Total Messages", text_count)
        col2.metric("Total Files Routed", file_count)
    else:
        st.info("No exchange activity observed yet.")

@st.fragment(run_every=2)
def render_analytics():
    shared_state.load_sync()
    clients = shared_state.get_clients_snapshot()
    if clients:
        labels = [info.get('username', 'Unknown') for info in clients.values()]
        values = [info.get('bytes_sent', 0) + info.get('bytes_received', 0) for info in clients.values()]
        
        if sum(values) > 0:
            fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.3)])
            fig.update_layout(
                title_text="Data Distribution by Client",
                paper_bgcolor='rgba(0,0,0,0)',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True, theme="streamlit")
        else:
            st.info("No traffic data available yet to display distribution.")
        
        st.subheader("Bandwidth Consumers")
        top_data = []
        for nid, info in clients.items():
            top_data.append({
                "Client": info.get('username'),
                "Total Traffic": f"{(info.get('bytes_sent', 0) + info.get('bytes_received', 0))/1e3:.1f} KB",
                "Last Active": time.strftime('%H:%M:%S', time.localtime(info.get('last_seen', time.time())))
            })
        st.table(pd.DataFrame(top_data))

        st.subheader("Aggregate Throughput")
        bw = shared_state.get_bandwidth_series()
        if bw['timestamps']:
            fig_bw = go.Figure()
            fig_bw.add_trace(go.Scatter(
                x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
                y=[b/1024 for b in bw['upload_bps']],
                name='Tx (KB/s)',
                line=dict(color='#00A8CC', shape='spline'),
                fill='tozeroy'
            ))
            fig_bw.add_trace(go.Scatter(
                x=[time.strftime('%H:%M:%S', time.localtime(t)) for t in bw['timestamps']],
                y=[b/1024 for b in bw['download_bps']],
                name='Rx (KB/s)',
                line=dict(color='#00E676', shape='spline'),
                fill='tozeroy'
            ))
            fig_bw.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                height=300,
                margin=dict(l=0,r=0,t=20,b=0)
            )
            st.plotly_chart(fig_bw, use_container_width=True, theme="streamlit")
    else:
        st.info("Additional network performance metrics will appear here during active sessions.")

# --- Main Page Routing ---

if page == "Dashboard":
    st.title("AegisCrypt — Server Dashboard")
    render_main_dashboard()

elif page == "Clients":
    st.title("Connected Clients")
    clients = shared_state.get_clients_snapshot()
    if clients:
        for nid, info in clients.items():
            with st.container():
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                col1.markdown(f"**User:** {info.get('username')}")
                col1.caption(f"ID: {nid[:16]}...")
                col2.markdown(f"**IP:** {info.get('ip')}")
                col2.caption(f"Connected: {time.strftime('%H:%M:%S', time.localtime(info.get('connection_time', 0)))}")
                col3.markdown(f"**Traffic:** {info.get('bytes_sent', 0)/1e3:.1f}K ↑ / {info.get('bytes_received', 0)/1e3:.1f}K ↓")
                
                if col4.button("Kick", key=f"kick_{nid}", type="secondary"):
                    shared_state.server_command_bridge.add_command('KICK_CLIENT', {'node_id': nid})
                    st.toast(f"Kicking {info.get('username')}...")
                    time.sleep(0.5)
                    st.rerun()
                st.divider()
    else:
        st.info("No clients currently connected.")

elif page == "Exchanges":
    st.title("Client Exchange Monitor")
    st.markdown("Real-time log of all routed text messages and file transfers between clients.")
    render_exchanges()

elif page == "Blockchain":
    st.title("Blockchain Key Directory")
    with shared_state.blockchain_lock:
        blocks = list(shared_state.blockchain_blocks)
        valid = shared_state.blockchain_valid
        last_v = shared_state.blockchain_last_verified
    
    if valid:
        st.success(f"✅ Blockchain Integrity: VALID (Last verified: {time.strftime('%H:%M:%S', time.localtime(last_v))})")
    else:
        st.error("❌ Blockchain Integrity: TAMPERED! Unauthorized modifications detected.")
    
    if blocks:
        data = []
        for b in blocks:
            if hasattr(b, 'block_index'):
                data.append({
                    "Index": b.block_index,
                    "Timestamp": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(b.timestamp)),
                    "Node ID": b.node_id[:16] + "...",
                    "Type": b.node_type,
                    "Key Version": b.key_version,
                    "Hash": b.block_hash[:16] + "..."
                })
            else:
                data.append({
                    "Index": b['block_index'],
                    "Timestamp": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(b['timestamp'])),
                    "Node ID": b['node_id'][:16] + "...",
                    "Type": b['node_type'],
                    "Key Version": b['key_version'],
                    "Hash": b['block_hash'][:16] + "..."
                })
        st.dataframe(pd.DataFrame(data), use_container_width=True)
    else:
        st.warning("Blockchain is empty.")

elif page == "Analytics":
    st.title("Traffic Analytics")
    render_analytics()

elif page == "Security":
    st.title("Security Event Log")
    with shared_state.event_lock:
        events = list(shared_state.event_log)
    if events:
        data = []
        for e in reversed(events):
            data.append({
                "Time": time.strftime('%H:%M:%S', time.localtime(e['timestamp'])),
                "Level": e['level'],
                "Event": e['message']
            })
        st.table(data)
    else:
        st.info("No security events recorded.")
