"""Interactive superdense coding demonstration."""
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import streamlit as st
from superdense_coding import GATES

st.set_page_config(page_title="Quantum Messenger", page_icon="⚛")
st.title("Quantum Messenger")
st.caption("Explore how two bits travel together in an ideal Qiskit Aer simulation.")


@st.cache_data(max_entries=12, ttl=300, scope="session", show_spinner=False)
def run(action, value):
    # Isolate Qiskit from Streamlit's script threads on repeated submissions.
    worker = Path(__file__).with_name("simulation_worker.py")
    return subprocess.run(
        [sys.executable, str(worker), action], input=value.encode("utf-8"),
        stdout=subprocess.PIPE, check=True, timeout=90,
        env={**os.environ, "MPLBACKEND": "Agg"},
    ).stdout


def explain(pair):
    return {
        "00": "The decoder reads the original Bell pair as 00. Neither bit needs to change, so I (identity) means doing nothing.",
        "01": "Only the right bit needs to become 1. X flips the sender’s qubit, changing matching outcomes to opposite ones. The decoder reads that change as 01.",
        "10": "Z changes the relative sign of the two possibilities. Decoding turns that sign into the first bit.",
        "11": "X flips the sender’s qubit, then Z changes the relative sign. Both bits are 1.",
    }[pair]


def messenger(data):
    decoded, pairs, counts, accuracy = data
    with st.container(border=True):
        st.caption("RECEIVED MESSAGE")
        st.text(decoded)
        a, b, c = st.columns(3)
        a.metric("Message bits", len(pairs)*2, help="A bit is a single 0 or 1.")
        b.metric("Qubits sent", len(pairs), help="One quantum bit travels for every two message bits.")
        c.metric("Accuracy", f"{accuracy:.1%}", help="Fraction of all measured pairs that matched the input.")
    st.write(f"One run uses **{len(pairs)} shared pairs** of linked qubits. Each pair lets the sender communicate two bits by sending one qubit.")
    st.caption("Open How It Works to trace this message, or Learn Quantum Computing to try the gates.")
    st.subheader("Inside one pair")
    i = st.selectbox("Position in the message", range(len(pairs)),
                     format_func=lambda n: f"Pair {n+1}   ·   {pairs[n]}   ·   {GATES[pairs[n]]}")
    p = pairs[i]
    st.write(f"The sender applies **{GATES[p]}** on q1. The receiver reads **{max(counts[i], key=counts[i].get)}**.")
    st.write(explain(p))
    st.image(run("diagram", p), width="stretch")
    st.caption("Read from left to right. The grey lines separate preparation, encoding, decoding and measurement. The lower wire (q1) belongs to the sender.")
    st.bar_chart({"Outcome": list(GATES), "Shots": [counts[i].get(k, 0) for k in GATES]},
                 x="Outcome", y="Shots", color="#116B63", height=200)
    st.caption(f"A shot is one repetition of the circuit. {counts[i].get(p,0)} of 256 shots returned {p}. This ideal simulator excludes hardware noise.")


def walkthrough(text, data):
    decoded, pairs, counts, _ = data
    measured = [max(c, key=c.get) for c in counts]
    st.subheader("1. Turn text into bits")
    st.text(text)
    st.write("Computers store text as numbers. UTF-8 assigns each character one or more bytes. Each byte contains eight bits, and every bit is either 0 or 1.")
    idx = st.selectbox("Choose a character", range(len(text)),
                       format_func=lambda n: f"{n+1}  ·  {text[n] if text[n] != ' ' else '(space)'}")
    group = text[idx].encode("utf-8")
    offset = len(text[:idx].encode("utf-8"))
    byte = st.radio("Byte within this character", range(len(group)), horizontal=True,
                    format_func=lambda n: f"{n+1} of {len(group)}") if len(group)>1 else 0
    start = 4*(offset+byte)
    st.code(f"Byte {offset+byte+1}     {group[byte]} in decimal     {group[byte]:08b} in binary", language=None)
    st.subheader("2. Encode four pairs")
    st.write("Split the eight digits into groups of two. Each row uses a fresh entangled pair. The sender changes one qubit with a gate, then sends it to the receiver.")
    rows = range(start, start+4)
    st.table([{"Pair": i+1, "Input": pairs[i], "Gate": GATES[pairs[i]], "Received": measured[i]} for i in rows])
    st.caption("I leaves the qubit alone. X sets the right decoded bit to 1, Z sets the left decoded bit to 1, and X then Z encodes both.")
    st.subheader("3. Recover the text")
    st.write("The receiver now has both qubits. A controlled flip (CX) and a Hadamard gate (H) turn their shared state into two readable bits. The app takes the most frequent result for each pair.")
    st.code("  ".join(measured[start:start+4])+"    →    "+"".join(measured[start:start+4]), language=None)
    with st.expander("Compare all sent and received bytes"):
        for label, values in [("Sent", pairs), ("Received", measured)]:
            st.caption(label)
            st.code(" ".join("".join(values[n:n+4]) for n in range(0,len(values),4)), language=None, wrap_lines=True)
    st.write("The app joins the bytes in order and converts them back to text using UTF-8.")
    st.text(decoded)
    st.subheader("4. Compare the resources")
    st.table([{"Method":"Direct binary transmission","Sent per run":f"{len(pairs)*2} bits","Shared Bell pairs":0},
              {"Method":"Superdense coding","Sent per run":f"{len(pairs)} qubits","Shared Bell pairs":len(pairs)}])
    st.caption("The comparison counts only the message stage. Sharing entangled pairs also costs resources. The 256 test repetitions are separate from a single run.")


def learn():
    st.subheader("What is a qubit?")
    st.write("A classical bit holds 0 or 1. A quantum bit, or **qubit**, can also be in a **superposition**, a combination of the two possibilities. Measuring it gives one result, either 0 or 1.")
    st.write("A **gate** changes a quantum state. Try H on a qubit starting at 0. Measure a few fresh copies, then apply H a second time.")
    with st.container(border=True):
        st.subheader("Gate explorer")
        state = st.session_state
        if "history" not in state:
            state.history = []
            state.samples = []
        with st.container(horizontal=True):
            for gate in ("I", "X", "Y", "Z", "H"):
                if st.button(gate, width=62, key="gate_"+gate):
                    state.history.append(gate)
                    state.samples = []
            if st.button("Reset to 0", key="reset_gate"):
                state.history = []
                state.samples = []
        # These real-valued gates preserve the four states 0, 1, + and −
        # up to a physically irrelevant global phase.
        transitions = {"I":"01+-", "X":"10+-", "Y":"10-+", "H":"+-01", "Z":"01-+"}
        label = "0"
        for gate in state.history:
            label = transitions[gate]["01+-".index(label)]
        prob = {"0":0, "1":1, "+":0.5, "-":0.5}[label]
        st.caption("Gate sequence · The symbols |0⟩ and |1⟩ mean the states zero and one.")
        st.code(" → ".join(["Start at 0"] + state.history), language=None, wrap_lines=True)
        st.write(f"Current state **|{label}⟩**")
        st.progress(1-prob, text=f"Chance of 0     {1-prob:.0%}")
        st.progress(prob, text=f"Chance of 1     {prob:.0%}")
        if label in "+-":
            st.write(f"The {label} sign describes the relative phase. Both signs give equal odds here. Apply H to turn this sign into a definite **{'0' if label=='+' else '1'}**.")
        if st.button("Measure 100 fresh copies", type="primary", key="sample"):
            state.samples = [int(random.random()<prob) for _ in range(100)]
        if state.samples:
            ones=sum(state.samples)
            st.write(f"Measured **{100-ones} zeros** and **{ones} ones**.")
        st.caption("This explorer samples the exact probabilities for these gates. Each copy starts in the same prepared state, so measuring leaves the example available to explore.")
    with st.expander("What do the gate letters mean?", expanded=True):
        st.markdown("""
- **I (identity)** keeps the state unchanged.
- **X (bit flip)** swaps 0 and 1.
- **Y** combines a bit flip with a phase flip. From 0, both X and Y give 1. To see the difference, start with H first.
- **H (Hadamard)** turns 0 into an equal superposition. Applying H twice restores the starting state.
- **Z (phase flip)** changes the relative sign. Try H, Z, H from 0. The last H makes the change visible as 1.
""")
    with st.expander("Why X, Y and Z instead of A, B and C?", expanded=True):
        st.write("Imagine a globe with three axes through its centre. Physicists use a similar picture for a qubit, called the Bloch sphere. X, Y and Z are the standard names for half-turns around those three axes.")
        st.write("We could call a gate A or B if we defined it first. The standard names tell other people which operation we mean. I stands for identity and H stands for Hadamard.")
        st.write("**Try it:** Reset to 0 and press H, X, H. The result is 0. Reset and press H, Y, H. The result is 1. The last H makes the phase difference visible.")
    st.subheader("How can one qubit carry two bits?")
    st.write("The sender and receiver first share two entangled qubits called a **Bell pair**. To make one, start with two zeros, apply H to the first qubit, then use **CX** (controlled-NOT). CX flips the second qubit only when the first is 1.")
    st.write("If measured immediately, this pair gives 00 or 11 with equal probability. Each result alone looks random. The relationship between them lets the receiver distinguish four messages after decoding.")
    st.subheader("Why does 00 use I and 01 use X?")
    st.write("The original Bell pair decodes to **00**. With this decoder, the left bit records a phase change and the right bit records a bit flip. Each 1 tells the sender which change to make.")
    st.table([{"Bits": bits, "Phase flip": "Yes" if bits[0]=="1" else "No",
               "Bit flip": "Yes" if bits[1]=="1" else "No", "Gate": gate}
              for bits, gate in GATES.items()])
    st.write("**Why not Y for 01?** Y makes both changes, so this decoder would read **11**. Y gives the same decoded result as X followed by Z. The two operations differ only by an overall phase that does not affect measurement probabilities.")
    st.caption("The sender and receiver could agree on another mapping, but they would need to interpret the decoded bits accordingly.")
    choice=st.radio("Choose two bits to send",list(GATES), horizontal=True)
    st.write(f"**Encoding gate: {GATES[choice]}**")
    st.write(explain(choice))
    st.write("The sender passes one qubit to the receiver. The receiver applies CX and H to decode the pair. This method is called **superdense coding**.")
    if st.button("Decode this pair", key="decode_demo"):
        # The byte 00 00 00 xx places the selected input in its last pair.
        _, _, results, _ = json.loads(run("simulate", chr(int(choice, 2))))
        last = results[-1]
        outcome = max(last, key=last.get)
        st.success(f"Received {outcome} in {last[outcome]} of 256 shots. The receiver needs both qubits.")


send_tab, steps_tab, learn_tab = st.tabs(["Quantum Messenger", "How It Works", "Learn Quantum Computing"])
with send_tab:
    st.write("Send a short message and see how a quantum circuit can recover it. Start with **A** for a one-letter example.")
    with st.form("send"):
        message = st.text_input("Message to send", "A", max_chars=64)
        send = st.form_submit_button("Simulate transmission →", type="primary")
    if send or "sent" not in st.session_state:
        st.session_state.sent = message
        st.session_state.pop("result",None)
    text = st.session_state.sent
    if not text:
        st.info("A message is required for simulation.")
    else:
        if "result" not in st.session_state:
            with st.spinner("Simulating the message…"):
                st.session_state.result = json.loads(run("simulate",text))
        messenger(st.session_state.result)
with steps_tab:
    if text:
        walkthrough(text,st.session_state.result)
    else:
        st.info("Send a message in Quantum Messenger to see its steps here.")
with learn_tab:
    learn()
