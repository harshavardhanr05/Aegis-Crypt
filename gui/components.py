"""
gui/components.py — Shared GUI Styles and Components for AegisCrypt
"""

GLOBAL_THEME_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono&display=swap');

/* Dynamic Theme Integration */
/* Instead of forcing colors, we use Streamlit's native CSS variables */

.stApp {
    font-family: 'Inter', sans-serif;
}

/* Custom Card Style (Adaptive) */
.stMetric {
    background: var(--secondary-background-color) !important;
    border-radius: 12px !important;
    padding: 20px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05) !important;
    border: 1px solid var(--border-color) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.stMetric:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1) !important;
}

/* Ensure metric labels and values are readable in both modes */
[data-testid="stMetricLabel"] {
    color: var(--text-color) !important;
    opacity: 0.7;
    font-weight: 500 !important;
}

[data-testid="stMetricValue"] {
    color: var(--text-color) !important;
    font-weight: 700 !important;
}

/* Pulsing Badge for Status */
@keyframes pulse-green {
    0% { box-shadow: 0 0 0 0 rgba(0, 230, 118, 0.4); }
    70% { box-shadow: 0 0 0 6px rgba(0, 230, 118, 0); }
    100% { box-shadow: 0 0 0 0 rgba(0, 230, 118, 0); }
}

@keyframes pulse-red {
    0% { box-shadow: 0 0 0 0 rgba(255, 82, 82, 0.4); }
    70% { box-shadow: 0 0 0 6px rgba(255, 82, 82, 0); }
    100% { box-shadow: 0 0 0 0 rgba(255, 82, 82, 0); }
}

.status-badge-connected {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    background-color: #00E676;
    color: #0A0F1E; /* High contrast on green */
    font-weight: 700;
    font-size: 0.8em;
    animation: pulse-green 2s infinite;
}

.status-badge-disconnected {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    background-color: #FF5252;
    color: #FFFFFF;
    font-weight: 700;
    font-size: 0.8em;
    animation: pulse-red 2s infinite;
}

/* Monospace text */
.mono {
    font-family: 'JetBrains Mono', monospace;
    color: var(--primary-color);
}

/* Chat bubble styling (Universal Adaptive) */
.chat-container {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 15px;
}

.chat-bubble {
    padding: 12px 18px;
    border-radius: 20px;
    max-width: 80%;
    position: relative;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    font-size: 0.95em;
    line-height: 1.5;
    color: var(--text-color);
}

.chat-bubble .sender {
    font-size: 0.75em;
    font-weight: 700;
    margin-bottom: 4px;
    color: var(--primary-color);
}

.chat-bubble .msg-time {
    font-size: 0.65em;
    opacity: 0.6;
    text-align: right;
    margin-top: 6px;
}

.sent {
    background-color: var(--secondary-background-color);
    align-self: flex-end;
    border-bottom-right-radius: 4px;
    border: 1px solid var(--primary-color);
}

.received {
    background-color: var(--secondary-background-color);
    align-self: flex-start;
    border-bottom-left-radius: 4px;
    border: 1px solid var(--border-color);
}
"""

# Alias for backward compatibility
DARK_THEME_CSS = GLOBAL_THEME_CSS
