# Quantum Messenger

Quantum Messenger demonstrates **superdense coding** with a Streamlit app and a [Jupyter notebook](quantum_messenger.ipynb). Each transmitted qubit communicates two classical bits when the sender and receiver already share an entangled pair.

The app converts text to UTF-8, simulates the transmission in Qiskit Aer and reconstructs the message from measurement results. Each two-bit pair has its own circuit diagram and measurement histogram.

## Explore the three tabs

| Tab | What to try |
| --- | --- |
| [Quantum Messenger](screenshots/test.jpg) | Send a message and inspect the circuit for any pair of bits. |
| [How It Works](screenshots/how-it-works.jpg) | Select a character to trace its UTF-8 bytes, encoding gates and measured output. |
| [Learn Quantum Computing](screenshots/learn-quantum.jpg) | Apply H twice, then compare with H, Z, H. The gate explorer shows how phase affects the result. |

The gate explorer samples single-qubit probabilities. The message simulator and two-bit decoder run Qiskit Aer circuits.

## Run locally

The app runs on Python 3.12 without an IBM account or quantum hardware. The commands below use macOS or Linux.

```sh
git clone https://github.com/gauzycoder/quantum-messenger.git
cd quantum-messenger
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The [testing guide](TESTING.md) includes Windows setup, expected outputs and notebook instructions. The automated checks run with `python -m unittest -v test_messenger`.

## How the protocol works

A Hadamard gate and a controlled-NOT gate prepare a Bell pair. The sender holds q1 and the receiver holds q0. The sender applies the following operations to q1 before transmitting it.

| Input | Operation on q1 |
| --- | --- |
| `00` | Identity (no change) |
| `01` | X (bit flip) |
| `10` | Z (phase flip) |
| `11` | X followed by Z |

![Qiskit circuit for 11 showing Bell pair preparation, encoding and decoding](screenshots/circuit.png)

The receiver applies controlled-NOT followed by Hadamard, then measures both qubits. Qiskit reports q1 before q0. The app selects the most frequent outcome for each pair and reassembles the UTF-8 bytes.

## Simulation results

The [four-input test](screenshots/counts.png) returned the expected pair in all 1,024 shots, with 256 shots per input. The [first-pair histogram](screenshots/pair-01.jpg) shows the result for `01`.

| Example | UTF-8 bits | Transmitted qubits per run | Shared Bell pairs per run |
| --- | ---: | ---: | ---: |
| [skydive](screenshots/test1.jpg) | 56 | 28 | 28 |
| [ravi kiran](screenshots/test.jpg) | 80 | 40 | 40 |

These figures describe an ideal simulation. The transmission count excludes entanglement distribution and repeated trials. Physical hardware may introduce gate and measurement errors.

## Implementation notes

The [protocol module](superdense_coding.py) implements the circuit and text conversion. The [Streamlit app](app.py) runs Qiskit in a [separate process](simulation_worker.py) to prevent crashes during repeated messages.

The [tests](test_messenger.py) check bit ordering, Unicode text and consecutive messages. They also verify that reversing X and Z for `11` changes only the global phase, leaving measurement probabilities unchanged.
