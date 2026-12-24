"""Run Qiskit outside Streamlit's script threads."""
import io
import json
import sys

if __name__ == "__main__":
    from superdense_coding import circuit, transmit

    if sys.argv[1] == "simulate":
        json.dump(transmit(sys.stdin.read()), sys.stdout)
    else:
        image = io.BytesIO()
        circuit(sys.stdin.read()).draw("mpl").savefig(image, format="png", bbox_inches="tight")
        sys.stdout.buffer.write(image.getvalue())
