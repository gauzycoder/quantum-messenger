# How to test Quantum Messenger

The entire simulation runs locally. No IBM account, API key or quantum hardware is required. Internet access is needed for the initial package installation.

## 1. Prepare the environment

The commands assume a local clone or extracted GitHub download, a terminal in the repository root and 64-bit Python 3.12.

**macOS or Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

In the commands below, Windows users can replace `python` with `.\.venv\Scripts\python.exe`.

## 2. Run the six automated checks

```sh
python -m unittest -v test_messenger
```

A successful run ends with `Ran 6 tests` and `OK`. Streamlit may log a missing ScriptRunContext warning when the test harness starts. The final test status determines whether the checks passed.

| Test | Pass condition |
| --- | --- |
| test_four_pairs | Each of 00, 01, 10 and 11 returns its own value in 256 of 256 shots. |
| test_gate_order | X then Z and Z then X give equivalent states up to global phase for 11. |
| test_text | ASCII, Unicode and a zero byte survive the round trip. |
| test_invalid | The protocol rejects invalid bits and empty text. |
| test_app | Consecutive messages, pair selection and the empty-input prompt work in Streamlit. |
| test_learning_tabs | The byte selector handles Unicode, the gate explorer distinguishes X and Y, and the decoder recovers 11. |

## 3. Inspect the running application

```sh
python -m streamlit run app.py
```

Open the local URL printed in the terminal. Enter each message exactly as shown, then select **Simulate transmission**. Check that the received message preserves case and spacing. Submit the next message without refreshing the page.

| Message | UTF-8 bits | Qubits sent per run | Ideal accuracy |
| --- | ---: | ---: | ---: |
| `HELLO` | 40 | 20 | 100.0% |
| `skydive` | 56 | 28 | 100.0% |
| `ravi kiran` | 80 | 40 | 100.0% |

In **How It Works**, select the first letter of `ravi kiran`. Its byte should read `01110010`. In **Learn Quantum Computing**, reset to 0 and press H. Both probabilities should be 50%. Press Z and then H. The probability of 1 should now be 100%.

Back in **Quantum Messenger**, use **Position in the message** to inspect the first four pairs. The first letter, `r`, has the byte value `01110010`. Each histogram should have one bar of 256 shots at the matching outcome.

| Pair | Input and measured output | Encoding on q1 |
| --- | --- | --- |
| 1 | 01 | X |
| 2 | 11 | X then Z |
| 3 | 00 | Identity, with no gate between the encoding barriers |
| 4 | 10 | Z |

Clear the input and submit. The app should display “A message is required for simulation.” Press Ctrl+C in the terminal to stop the server.

Reference images show [the first pair](screenshots/pair-01.jpg), [skydive](screenshots/test1.jpg) and [ravi kiran](screenshots/test.jpg).

## 4. Optional notebook verification

Open `quantum_messenger.ipynb` in a Jupyter-compatible editor, select the Python kernel from the environment above and run all cells in order. The notebook regenerates two PNG files in `screenshots/`. The [counts matrix](screenshots/counts.png) should have 256 on each diagonal entry and zeros elsewhere. The final example should return `HELLO` with 20 transmitted qubits and 100% correct shots.

The 1,024 shots in the matrix come from four separate inputs. Each app message uses four shared Bell pairs per UTF-8 byte per run. The displayed qubit count excludes the distribution of those pairs and repeated trials.

## Troubleshooting

- If an import fails, check `python --version` and rerun the install command with the same interpreter used to launch Streamlit.
- If port 8501 is occupied, use `python -m streamlit run app.py --server.port 8502`.
- If the simulation worker is missing, extract the entire archive again. The files `simulation_worker.py` and `superdense_coding.py` belong alongside `app.py`.
