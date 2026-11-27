#!/usr/bin/env python3
"""
NFA Simulator Web Server & REST API
==================================
Course: CSET302 - Automata Theory and Computability
Institution: Bennett University

Serves the interactive web frontend and provides a REST API backed by
the formal Python NFA simulation engine (SourceCode/nfa.py).
Zero external dependencies required (uses built-in http.server).
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
import sys
import urllib.parse

# Ensure local package import works
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, BASE_DIR)

from SourceCode.nfa import (
    NFA,
    load_nfa_from_dict,
    validate_nfa_data,
    CANONICAL_EPSILON,
)
from SourceCode.visualizer import (
    format_transition_table,
    generate_graphviz_dot,
    generate_svg,
)


class NFAServerHandler(SimpleHTTPRequestHandler):
    """Handles static web requests and REST API calls for NFA simulation."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(BASE_DIR, "web"), **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/presets":
            self.handle_get_presets()
        elif parsed.path == "/api/run-tests":
            self.handle_run_tests()
        elif parsed.path == "/api/health":
            self.send_json({"status": "ok", "engine": "Python 3 NFA Core"})
        else:
            # Fallback to serving static files from web/
            super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"

        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            self.send_error_json("Invalid JSON payload in request body", 400)
            return

        if parsed.path == "/api/simulate":
            self.handle_simulate(payload)
        elif parsed.path == "/api/validate":
            self.handle_validate(payload)
        elif parsed.path == "/api/visualize":
            self.handle_visualize(payload)
        else:
            self.send_error_json("API endpoint not found", 404)

    def handle_get_presets(self):
        """Returns the list of pre-configured test machines."""
        presets = []
        test_dir = os.path.join(BASE_DIR, "TestCases")
        preset_files = [
            ("ends_in_01.json", "Reference NFA (Ends in 01)", "Recognizes binary words ending in 01"),
            ("contains_00.json", "Contains '00'", "Recognizes binary words containing the substring '00'"),
            ("epsilon_nfa.json", "Epsilon-NFA (a*b | b*a)", "Demonstrates ε-transitions and ε-cycles"),
            ("dead_end_nfa.json", "Dead End NFA (Machine B)", "Transitions to empty active set ∅"),
            ("start_is_final.json", "Start is Final (Machine C)", "Accepts the empty word ε immediately"),
        ]

        for filename, title, desc in preset_files:
            filepath = os.path.join(test_dir, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    presets.append({
                        "id": filename.replace(".json", ""),
                        "filename": filename,
                        "title": title,
                        "description": desc,
                        "definition": data
                    })
                except Exception as e:
                    pass

        self.send_json({"presets": presets})

    def handle_simulate(self, payload: dict):
        """Executes simulation on the provided NFA and input string."""
        raw_nfa = payload.get("machine")
        input_string = payload.get("input_word", "")

        if not raw_nfa:
            self.send_error_json("Missing 'machine' object in request body", 400)
            return

        try:
            machine = load_nfa_from_dict(raw_nfa)
        except ValueError as err:
            self.send_error_json(f"Machine Validation Error: {str(err)}", 422)
            return

        try:
            result = machine.simulate(input_string)
            trace_data = []
            for step in result.trace:
                trace_data.append({
                    "step": step.step_number,
                    "symbol": step.symbol,
                    "active_states": sorted(list(step.active_states)),
                    "display": step.formatted_states
                })

            path_data = []
            if result.path:
                for src, sym, dst in result.path:
                    path_data.append({"from": src, "symbol": sym, "to": dst})

            response = {
                "accepted": result.accepted,
                "input_string": input_string,
                "trace": trace_data,
                "final_active_states": sorted(list(result.final_active_states)),
                "accepting_states_reached": sorted(list(result.accepting_states_reached)),
                "path": path_data,
                "has_epsilon": machine.has_epsilon,
                "transition_table": machine.get_transition_table(),
                "formatted_table": format_transition_table(machine),
                "dot": generate_graphviz_dot(machine),
            }
            self.send_json(response)
        except ValueError as err:
            self.send_error_json(f"Simulation Error: {str(err)}", 400)
        except Exception as err:
            self.send_error_json(f"Internal Engine Error: {str(err)}", 500)

    def handle_validate(self, payload: dict):
        """Validates machine schema and returns normalized metadata."""
        raw_nfa = payload.get("machine")
        if not raw_nfa:
            self.send_error_json("Missing 'machine' definition", 400)
            return
        try:
            states, alphabet, start, final, transitions, name = validate_nfa_data(raw_nfa)
            self.send_json({
                "valid": True,
                "name": name,
                "states": sorted(list(states)),
                "alphabet": sorted(list(alphabet)),
                "start_state": start,
                "final_states": sorted(list(final)),
                "transitions_count": sum(len(d) for d in transitions.values()),
            })
        except ValueError as err:
            self.send_json({
                "valid": False,
                "error": str(err)
            })

    def handle_visualize(self, payload: dict):
        """Generates SVG and DOT representations."""
        raw_nfa = payload.get("machine")
        if not raw_nfa:
            self.send_error_json("Missing 'machine' definition", 400)
            return
        try:
            machine = load_nfa_from_dict(raw_nfa)
            svg = generate_svg(machine)
            dot = generate_graphviz_dot(machine)
            table = format_transition_table(machine)
            self.send_json({
                "svg": svg,
                "dot": dot,
                "table": table
            })
        except Exception as err:
            self.send_error_json(f"Visualization Error: {str(err)}", 400)

    def handle_run_tests(self):
        """Runs the test suite and returns result statistics."""
        import unittest
        import io

        suite = unittest.defaultTestLoader.discover(
            start_dir=os.path.join(BASE_DIR, "TestCases"),
            pattern="test_*.py"
        )
        stream = io.StringIO()
        runner = unittest.TextTestRunner(stream=stream, verbosity=2)
        result = runner.run(suite)

        self.send_json({
            "total_tests": result.testsRun,
            "passed": result.wasSuccessful(),
            "failures": len(result.failures),
            "errors": len(result.errors),
            "output": stream.getvalue()
        })

    def send_json(self, data: dict, status: int = 200):
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, message: str, status: int = 400):
        self.send_json({"error": message}, status=status)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def run_server(port: int = 8000, host: str = "127.0.0.1"):
    server_address = (host, port)
    httpd = HTTPServer(server_address, NFAServerHandler)
    url = f"http://{host}:{port}/"
    print("=" * 65)
    print(" NFA Simulator Web Server Started Successfully!")
    print(f" URL: {url}")
    print(" Serving interactive web interface with Python REST API backend.")
    print(" Press Ctrl+C to terminate.")
    print("=" * 65)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run_server(port=port)
