# I used OpenAI Codex for assistance with coding, testing and documentation.

import unittest
from superdense_coding import circuit, transmit


class Protocol(unittest.TestCase):
    def test_four_pairs(self):
        # The byte 0x1B encodes 00, 01, 10 and 11 in sequence.
        decoded, pairs, counts, rate = transmit("\x1b")
        self.assertEqual(pairs, ["00", "01", "10", "11"])
        self.assertEqual(counts, [{p: 256} for p in pairs])
        self.assertEqual(rate, 1)
        self.assertEqual(decoded, "\x1b")

    def test_text(self):
        for text in ["A", "HELLO", " π 🌍", "\x00"]:
            self.assertEqual(transmit(text)[0], text)

    def test_invalid(self):
        self.assertRaises(ValueError, circuit, "02")
        self.assertRaises(ValueError, transmit, "")

    def test_gate_order(self):
        """Compare the handbook and reference encoding orders up to global phase."""
        from qiskit import QuantumCircuit
        from qiskit.quantum_info import Statevector
        handbook = QuantumCircuit(2)
        handbook.h(1)
        handbook.cx(1, 0)
        handbook.z(1)
        handbook.x(1)
        handbook.cx(1, 0)
        handbook.h(1)
        actual = circuit("11").remove_final_measurements(inplace=False)
        self.assertTrue(Statevector(actual).equiv(Statevector(handbook)))

    def test_app(self):
        """Exercise consecutive submissions and all four gate choices."""
        from pathlib import Path
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=120)
        app.run()
        for message, bits in [("skydive", 56), ("ravi kiran", 80)]:
            app.text_input[0].set_value(message)
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.text[0].value, message)
            self.assertEqual([m.value for m in app.metric], [str(bits), str(bits//2), "100.0%"])
        for index, pair in enumerate(["01", "11", "00", "10"]):
            app.selectbox[0].set_value(index).run()
            self.assertFalse(app.exception)
            self.assertTrue(any(f"reads **{pair}**" in item.value for item in app.markdown))
        app.text_input[0].set_value("")
        app.button[0].click().run()
        self.assertTrue(app.info)
        self.assertFalse(app.metric)
