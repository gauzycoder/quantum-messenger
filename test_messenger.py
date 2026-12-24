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
        """Compare both gate orders up to global phase."""
        from qiskit import QuantumCircuit
        from qiskit.quantum_info import Statevector
        reversed_order = QuantumCircuit(2)
        reversed_order.h(1)
        reversed_order.cx(1, 0)
        reversed_order.z(1)
        reversed_order.x(1)
        reversed_order.cx(1, 0)
        reversed_order.h(1)
        actual = circuit("11").remove_final_measurements(inplace=False)
        self.assertTrue(Statevector(actual).equiv(Statevector(reversed_order)))

    def test_app(self):
        """Exercise consecutive messages and all four gate choices."""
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

    def test_learning_tabs(self):
        from pathlib import Path
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=120).run()
        self.assertEqual([t.label for t in app.tabs], ["Quantum Messenger", "How It Works", "Learn Quantum Computing"])
        self.assertIn("01000001", app.code[0].value)
        app.text_input[0].set_value("A🌍")
        app.button[0].click().run()
        app.selectbox[1].set_value(1).run()
        app.radio[0].set_value(3).run()
        self.assertIn("10001101", app.code[0].value)
        for gate, label in zip("HZH", "+-1"):
            app.button(key="gate_"+gate).click().run()
            self.assertTrue(any(f"|{label}⟩" in m.value for m in app.markdown))
        app.button(key="sample").click().run()
        self.assertEqual(sum(app.session_state["samples"]), 100)
        app.button(key="reset_gate").click().run()
        self.assertEqual(app.session_state["history"], [])
        for middle, expected in [("X", "0"), ("Y", "1")]:
            app.button(key="reset_gate").click().run()
            for gate in ("H", middle, "H"):
                app.button(key="gate_"+gate).click().run()
            self.assertTrue(any(f"|{expected}⟩" in m.value for m in app.markdown))
        app.radio[-1].set_value("11").run()
        app.button(key="decode_demo").click().run()
        self.assertIn("Received 11 in 256", app.success[0].value)
        app.text_input[0].set_value("A")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.text[0].value,"A")
