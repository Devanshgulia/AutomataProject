"""
Automated Test Suite for NFA Simulator
======================================
Course: CSET302 - Automata Theory and Computability
Project: NFA Simulator (Milestone-II)
Institution: Bennett University

Covers all Milestone-1 and Milestone-2 test matrix cases (T01 - T16),
edge cases, epsilon-closure, and an exhaustive property-based test
of all 511 binary words of length 0 to 8 against the reference specification.
"""

import itertools
import os
import subprocess
import sys
import unittest

# Ensure imports work from project root
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT_DIR)

from SourceCode.nfa import (
    NFA,
    load_nfa_from_file,
    load_nfa_from_dict,
    validate_nfa_data,
    CANONICAL_EPSILON,
)
from SourceCode.visualizer import (
    format_transition_table,
    generate_graphviz_dot,
    generate_svg,
    generate_interactive_html,
)


class TestNFASimulator(unittest.TestCase):
    """Full test suite for NFA simulator verification."""

    def setUp(self):
        self.ref_file = os.path.join(ROOT_DIR, "TestCases", "ends_in_01.json")
        self.dead_end_file = os.path.join(ROOT_DIR, "TestCases", "dead_end_nfa.json")
        self.start_final_file = os.path.join(ROOT_DIR, "TestCases", "start_is_final.json")
        self.contains_00_file = os.path.join(ROOT_DIR, "TestCases", "contains_00.json")
        self.epsilon_file = os.path.join(ROOT_DIR, "TestCases", "epsilon_nfa.json")
        self.invalid_state_file = os.path.join(ROOT_DIR, "TestCases", "invalid_undeclared_state.json")
        self.invalid_sym_file = os.path.join(ROOT_DIR, "TestCases", "invalid_unknown_symbol.json")

        self.ref_nfa = load_nfa_from_file(self.ref_file)

    def test_T01_reference_accepted_101(self):
        """T01: Reference NFA on 101 must ACCEPT with trace ending in {q0, q2}."""
        res = self.ref_nfa.simulate("101")
        self.assertTrue(res.accepted, "101 should be accepted by Reference NFA (ends with 01)")
        self.assertEqual(len(res.trace), 4)

        # Step 0: start {q0}
        self.assertEqual(res.trace[0].active_states, frozenset(["q0"]))
        # Step 1: '1' -> {q0}
        self.assertEqual(res.trace[1].active_states, frozenset(["q0"]))
        # Step 2: '0' -> {q0, q1}
        self.assertEqual(res.trace[2].active_states, frozenset(["q0", "q1"]))
        # Step 3: '1' -> {q0, q2}
        self.assertEqual(res.trace[3].active_states, frozenset(["q0", "q2"]))

        # Formatted trace test
        trace_str = res.format_trace()
        self.assertIn("ACCEPT", trace_str)
        self.assertIn("{q0, q2}", trace_str)

    def test_T02_reference_rejected_010(self):
        """T02: Reference NFA on 010 must REJECT with trace ending in {q0, q1}."""
        res = self.ref_nfa.simulate("010")
        self.assertFalse(res.accepted, "010 should be rejected by Reference NFA")
        self.assertEqual(len(res.trace), 4)

        # Step 0: {q0}
        self.assertEqual(res.trace[0].active_states, frozenset(["q0"]))
        # Step 1: '0' -> {q0, q1}
        self.assertEqual(res.trace[1].active_states, frozenset(["q0", "q1"]))
        # Step 2: '1' -> {q0, q2} (Note: q2 is final, but word is not finished!)
        self.assertEqual(res.trace[2].active_states, frozenset(["q0", "q2"]))
        # Step 3: '0' -> {q0, q1} (q2 has no transitions on 0, q0 goes to {q0, q1})
        self.assertEqual(res.trace[3].active_states, frozenset(["q0", "q1"]))

        trace_str = res.format_trace()
        self.assertIn("REJECT", trace_str)

    def test_T03_reference_empty_word(self):
        """T03: Reference NFA on empty word ε must REJECT with trace containing only {q0}."""
        res = self.ref_nfa.simulate("")
        self.assertFalse(res.accepted, "Empty word ε should be rejected as q0 is not in F")
        self.assertEqual(len(res.trace), 1)
        self.assertEqual(res.trace[0].active_states, frozenset(["q0"]))
        self.assertIn("REJECT", res.format_trace())

    def test_T04_start_state_is_final_empty_word(self):
        """T04: Machine C has start state s in F, empty word ε must ACCEPT."""
        nfa_c = load_nfa_from_file(self.start_final_file)
        res = nfa_c.simulate("")
        self.assertTrue(res.accepted, "Machine C should accept empty word ε because start state is final")
        self.assertEqual(len(res.trace), 1)
        self.assertEqual(res.trace[0].active_states, frozenset(["s"]))
        self.assertIn("ACCEPT", res.format_trace())

    def test_T05_dead_end_empty_set(self):
        """T05: Machine B on input '00' transitions to empty set ∅ at step 2 and REJECTS."""
        nfa_b = load_nfa_from_file(self.dead_end_file)
        res = nfa_b.simulate("00")
        self.assertFalse(res.accepted)
        self.assertEqual(len(res.trace), 3)
        self.assertEqual(res.trace[0].active_states, frozenset(["s"]))
        self.assertEqual(res.trace[1].active_states, frozenset(["f"]))
        self.assertEqual(res.trace[2].active_states, frozenset())  # ∅
        self.assertEqual(res.trace[2].formatted_states, "∅")
        self.assertIn("REJECT", res.format_trace())

    def test_T06_unknown_symbol_validation_error(self):
        """T06: Unknown symbol outside alphabet must raise ValueError with symbol and position."""
        # Symbol '2' at position 3
        with self.assertRaises(ValueError) as ctx:
            self.ref_nfa.simulate("012")
        self.assertIn("Unknown symbol '2'", str(ctx.exception))
        self.assertIn("position 3", str(ctx.exception))

        # Symbol 'x' at position 1
        with self.assertRaises(ValueError) as ctx:
            self.ref_nfa.simulate("x")
        self.assertIn("Unknown symbol 'x'", str(ctx.exception))
        self.assertIn("position 1", str(ctx.exception))

    def test_T07_undeclared_destination_validation_error(self):
        """T07: Machine definition with undeclared destination state must fail validation."""
        with self.assertRaises(ValueError) as ctx:
            load_nfa_from_file(self.invalid_state_file)
        self.assertIn("q9", str(ctx.exception))
        self.assertIn("not in states set", str(ctx.exception))

    def test_T08_no_final_states(self):
        """T08: Machine with no final states (F = ∅) must reject all strings."""
        data = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "final_states": [],
            "transitions": [
                {"from": "q0", "symbol": "0", "to": "q1"},
                {"from": "q1", "symbol": "1", "to": "q0"},
            ]
        }
        nfa_no_f = load_nfa_from_dict(data)
        res = nfa_no_f.simulate("01")
        self.assertFalse(res.accepted)
        self.assertIn("REJECT", res.format_trace())

    def test_T09_multi_branch_convergence_deduplication(self):
        """T09: When multiple paths converge to the same state, state appears exactly once in active set."""
        data = {
            "states": ["q0", "q1", "q2"],
            "alphabet": ["0", "1"],
            "start_state": "q0",
            "final_states": ["q2"],
            "transitions": [
                {"from": "q0", "symbol": "0", "to": "q0"},
                {"from": "q0", "symbol": "0", "to": "q1"},
                {"from": "q0", "symbol": "1", "to": "q0"},
                {"from": "q1", "symbol": "1", "to": "q0"},  # Converges back to q0
                {"from": "q1", "symbol": "1", "to": "q2"}
            ]
        }
        nfa_conv = load_nfa_from_dict(data)
        res = nfa_conv.simulate("01")
        self.assertTrue(res.accepted)
        # Step 2 active states should be exactly {q0, q2}, q0 is deduplicated
        self.assertEqual(res.trace[2].active_states, frozenset(["q0", "q2"]))
        self.assertEqual(res.trace[2].formatted_states, "{q0, q2}")

    def test_T10_exhaustive_binary_words_0_to_8(self):
        """T10: Property test - simulate all 511 binary words of length 0 to 8 against reference spec."""
        total_tested = 0
        for length in range(9):  # Lengths 0 through 8
            for bits in itertools.product("01", repeat=length):
                word = "".join(bits)
                res = self.ref_nfa.simulate(word)
                expected = word.endswith("01")
                self.assertEqual(
                    res.accepted,
                    expected,
                    f"Mismatch on binary word '{word}': expected {expected}, got {res.accepted}"
                )
                total_tested += 1

        self.assertEqual(total_tested, 511, "Must test exactly 511 binary words (2^0 + ... + 2^8)")

    def test_T11_epsilon_nfa_simulation(self):
        """T11: Epsilon-NFA correctly computes epsilon-closure at start and after each symbol."""
        eps_nfa = load_nfa_from_file(self.epsilon_file)
        self.assertTrue(eps_nfa.has_epsilon)

        # Initial active set should include q_start and its epsilon-reachable states
        initial_closure = eps_nfa.epsilon_closure({"q_start"})
        self.assertIn("q_start", initial_closure)
        self.assertIn("q_a1", initial_closure)
        self.assertIn("q_b1", initial_closure)
        self.assertIn("q_cycle", initial_closure)

        # Test accepted words for language (a*b | b*a)
        accepted_words = ["b", "a", "ab", "ba", "aab", "aaab", "bba", "bbba"]
        for w in accepted_words:
            res = eps_nfa.simulate(w)
            self.assertTrue(res.accepted, f"Epsilon-NFA should accept '{w}'")

        # Test rejected words
        rejected_words = ["", "aa", "bb", "aba", "bab", "aaa", "bbb"]
        for w in rejected_words:
            res = eps_nfa.simulate(w)
            self.assertFalse(res.accepted, f"Epsilon-NFA should reject '{w}'")

    def test_T12_epsilon_cycle_termination(self):
        """T12: Epsilon cycles do not cause infinite loops or recursion limits."""
        eps_nfa = load_nfa_from_file(self.epsilon_file)
        # q_a1 <-> q_cycle is an epsilon cycle
        closure = eps_nfa.epsilon_closure({"q_cycle"})
        self.assertEqual(closure, frozenset(["q_cycle", "q_a1"]))

    def test_T13_contains_00(self):
        """T13: NFA recognizing substring '00'."""
        nfa_00 = load_nfa_from_file(self.contains_00_file)
        self.assertTrue(nfa_00.simulate("00").accepted)
        self.assertTrue(nfa_00.simulate("1001").accepted)
        self.assertTrue(nfa_00.simulate("0000").accepted)
        self.assertFalse(nfa_00.simulate("0101").accepted)
        self.assertFalse(nfa_00.simulate("1010").accepted)
        self.assertFalse(nfa_00.simulate("").accepted)

    def test_T14_definition_validation_errors(self):
        """T14: Strict validator catches malformed fields, types, and undeclared components."""
        # Missing field
        with self.assertRaises(ValueError) as ctx:
            validate_nfa_data({"states": ["q0"]})
        self.assertIn("Missing required field", str(ctx.exception))

        # Start state not in states
        with self.assertRaises(ValueError) as ctx:
            validate_nfa_data({
                "states": ["q0"],
                "alphabet": ["0"],
                "start_state": "q1",
                "final_states": [],
                "transitions": []
            })
        self.assertIn("Start state 'q1' is not declared", str(ctx.exception))

        # Final state not in states
        with self.assertRaises(ValueError) as ctx:
            validate_nfa_data({
                "states": ["q0"],
                "alphabet": ["0"],
                "start_state": "q0",
                "final_states": ["q_bad"],
                "transitions": []
            })
        self.assertIn("Final state 'q_bad' is not declared", str(ctx.exception))

        # Transition symbol not in alphabet
        with self.assertRaises(ValueError) as ctx:
            load_nfa_from_file(self.invalid_sym_file)
        self.assertIn("symbol '2' is not in declared alphabet", str(ctx.exception))

    def test_T15_visualizers(self):
        """T15: Visualizer functions generate valid non-empty ASCII tables, DOT, SVG, and HTML."""
        # Transition table
        table = format_transition_table(self.ref_nfa)
        self.assertIn("State", table)
        self.assertIn("Input 0", table)
        self.assertIn("Input 1", table)
        self.assertIn("-> q0", table)
        self.assertIn("* q2", table)

        # Graphviz DOT
        dot = generate_graphviz_dot(self.ref_nfa)
        self.assertIn("digraph NFA", dot)
        self.assertIn("q2", dot)
        self.assertIn("doublecircle", dot)

        # SVG
        svg = generate_svg(self.ref_nfa)
        self.assertIn("<svg", svg)
        self.assertIn("</svg>", svg)
        self.assertIn("q0", svg)

        # Interactive HTML
        html_doc = generate_interactive_html(self.ref_nfa, "101")
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("Ends in 01", html_doc)
        self.assertIn("trace-table", html_doc)

    def test_T16_cli_execution(self):
        """T16: Verify CLI invocation with subprocess for both acceptance and rejection."""
        main_script = os.path.join(ROOT_DIR, "SourceCode", "main.py")

        # Test accepted run
        proc = subprocess.run(
            [sys.executable, main_script, self.ref_file, "101"],
            capture_output=True,
            text=True
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("ACCEPT", proc.stdout)
        self.assertIn("{q0, q2}", proc.stdout)

        # Test rejected run
        proc = subprocess.run(
            [sys.executable, main_script, self.ref_file, "010"],
            capture_output=True,
            text=True
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("REJECT", proc.stdout)
        self.assertIn("{q0, q1}", proc.stdout)

        # Test invalid symbol CLI exit code and error message
        proc = subprocess.run(
            [sys.executable, main_script, self.ref_file, "012"],
            capture_output=True,
            text=True
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Validation Error", proc.stderr)
        self.assertIn("Unknown symbol '2'", proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
