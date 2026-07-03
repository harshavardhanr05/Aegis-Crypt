"""
monitor/stats.py — Real-time network statistics collection.
Uses a 60-second rolling window of per-second samples.
"""
import time
import threading
from collections import deque
import logging

logger = logging.getLogger(__name__)


class NetworkStatsCollector:
    def __init__(self, callback=None):
        self._tick_sent    = 0
        self._tick_recv    = 0
        self._total_sent   = 0
        self._total_recv   = 0
        self._total_packets = 0
        self._counter_lock = threading.Lock()
        self._history = deque(maxlen=60)
        self._session_start = time.time()
        self._callback = callback

        t = threading.Thread(target=self._run_ticks, daemon=True)
        t.start()

    def record_bytes(self, direction: str, count: int):
        """Called by TunnelManager on every send/receive. Thread-safe."""
        with self._counter_lock:
            if direction == 'send':
                self._tick_sent  += count
                self._total_sent += count
            else:
                self._tick_recv  += count
                self._total_recv += count
            self._total_packets += 1

    def _run_ticks(self):
        while True:
            time.sleep(1.0)
            ts = time.time()
            with self._counter_lock:
                sent = self._tick_sent
                recv = self._tick_recv
                self._tick_sent = 0
                self._tick_recv = 0
            self._history.append({
                'timestamp':    ts,
                'upload_bps':   sent,
                'download_bps': recv,
            })
            if self._callback:
                self._callback(sent, recv)

    def get_bandwidth_series(self) -> dict:
        history = list(self._history)
        return {
            'timestamps':   [h['timestamp']    for h in history],
            'upload_bps':   [h['upload_bps']   for h in history],
            'download_bps': [h['download_bps'] for h in history],
        }

    def get_totals(self) -> dict:
        with self._counter_lock:
            return {
                'total_sent':     self._total_sent,
                'total_received': self._total_recv,
                'total_packets':  self._total_packets,
                'session_duration': time.time() - self._session_start,
            }

    def measure_latency(self, node_id: str, tunnel_manager) -> float:
        """Send PING, block until PONG, return RTT in milliseconds."""
        from network.protocol import PacketType
        import time
        event = threading.Event()
        start = [0.0]

        def on_pong(nid, _payload):
            if nid == node_id:
                event.set()

        tunnel_manager.on_pong = on_pong
        start[0] = time.time()
        tunnel_manager.send(node_id, PacketType.PING, b'')
        if event.wait(timeout=5.0):
            return (time.time() - start[0]) * 1000.0
        return -1.0  # Timeout
