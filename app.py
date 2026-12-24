# I used OpenAI Codex for assistance with coding, testing and documentation.

import streamlit as st
import json
import os
from pathlib import Path
import subprocess
import sys
from superdense_coding import GATES

st.set_page_config(page_title="Quantum Messenger", page_icon="⚛")
st.caption("SUPERDENSE CODING   •   IDEAL SIMULATION")
st.title("Quantum Messenger")
st.write("Each transmitted qubit carries two classical bits using a shared Bell pair.")

with st.form("send"):
    message = st.text_input("Message to send", "HELLO", max_chars=64)
    send = st.form_submit_button("Simulate transmission →", type="primary")

if send or "sent" not in st.session_state:
    st.session_state.sent = message
text = st.session_state.sent
if not text:
    st.info("A message is required for simulation.")
    st.stop()


@st.cache_data(max_entries=8, ttl=300, scope="session")
def run(action, value):
    # A separate process keeps Qiskit independent of Streamlit reruns.
    worker = Path(__file__).with_name("simulation_worker.py")
    return subprocess.run(
        [sys.executable, str(worker), action], input=value.encode("utf-8"),
        stdout=subprocess.PIPE, check=True, timeout=90,
        env={**os.environ, "MPLBACKEND": "Agg"},
    ).stdout


decoded, pairs, counts, accuracy = json.loads(run("simulate", text))
with st.container(border=True):
    st.caption("RECEIVED MESSAGE")
    st.text(decoded)
    a, b, c = st.columns(3)
    a.metric("UTF-8 bits", len(pairs)*2)
    b.metric("Qubits sent per run", len(pairs))
    c.metric("Decoding accuracy", f"{accuracy:.1%}")
st.subheader("Circuit and measurement results")
i = st.selectbox("Position in the message", range(len(pairs)),
                 format_func=lambda n: f"Pair {n+1}   ·   {pairs[n]}   ·   {GATES[pairs[n]]}")
p = pairs[i]
st.write(f"The sender applies **{GATES[p]}** on q1. The receiver reads **{max(counts[i], key=counts[i].get)}**.")
st.image(run("diagram", p), width="stretch")
st.caption("The circuit prepares a Bell pair. The sender encodes the message on q1, then the receiver decodes and measures both qubits.")
st.bar_chart({"Outcome": list(GATES), "Shots": [counts[i].get(k, 0) for k in GATES]},
             x="Outcome", y="Shots", color="#116B63", height=210)
st.caption("Accuracy is the percentage of correct measurements across all pairs, with 256 shots per pair. The qubit count excludes repetitions and Bell pair distribution.")
