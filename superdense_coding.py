# I used OpenAI Codex for assistance with coding, testing and documentation.

"""Superdense coding adapted from the Qiskit Textbook."""
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

GATES = {"00": "I", "01": "X", "10": "Z", "11": "X then Z"}


def circuit(pair):
    """Build a two-qubit circuit for one two-bit message."""
    if pair not in GATES:
        raise ValueError("Expected two binary digits")
    qc = QuantumCircuit(2, name=pair)
    # The sender holds q1 and the receiver holds q0. Qiskit displays results as q1 q0.
    qc.h(1)
    qc.cx(1, 0)
    qc.barrier()
    # The sender acts only on one half of the Bell pair.
    if pair[1] == "1":
        qc.x(1)
    if pair[0] == "1":
        qc.z(1)
    qc.barrier()
    # After transmission the receiver has both qubits and reverses Bell preparation.
    qc.cx(1, 0)
    qc.h(1)
    qc.measure_all()
    return qc


def transmit(text, shots=256):
    """Return decoded text, input pairs, measurement counts and shot accuracy."""
    data = text.encode("utf-8")
    if not data or shots < 1:
        raise ValueError("Transmission requires nonempty text and at least one shot")
    bits = "".join(f"{byte:08b}" for byte in data)
    pairs = [bits[i:i+2] for i in range(0, len(bits), 2)]
    backend = AerSimulator(max_parallel_threads=2)
    result = backend.run([circuit(p) for p in pairs], shots=shots).result()
    counts = [result.get_counts(i) for i in range(len(pairs))]
    received = "".join(max(c, key=c.get) for c in counts)
    raw = bytes(int(received[i:i+8], 2) for i in range(0, len(bits), 8))
    accuracy = sum(c.get(p, 0) for p, c in zip(pairs, counts)) / (shots * len(pairs))
    return raw.decode("utf-8", errors="replace"), pairs, counts, accuracy
