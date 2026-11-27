#!/usr/bin/env python3
"""
NFA Simulator Command-Line Interface
===================================
Course: CSET302 - Automata Theory and Computability
Project: NFA Simulator (Milestone-II)
Institution: Bennett University

Usage:
    python SourceCode/main.py <json_path> [input_word] [options]
    python SourceCode/main.py --interactive

Examples:
    python SourceCode/main.py TestCases/ends_in_01.json 101
    python SourceCode/main.py TestCases/ends_in_01.json 010
    python SourceCode/main.py TestCases/ends_in_01.json ""
    python SourceCode/main.py TestCases/ends_in_01.json --table
    python SourceCode/main.py TestCases/ends_in_01.json --html visualizer.html
"""

import argparse
import os
import sys

# Ensure local package import works regardless of invocation directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from SourceCode.nfa import (
    NFA,
    load_nfa_from_file,
    validate_nfa_data,
)
from SourceCode.visualizer import (
    format_transition_table,
    generate_graphviz_dot,
    generate_svg,
    generate_interactive_html,
)


def interactive_mode(machine: NFA) -> None:
    """Runs a friendly, interactive CLI session for exploring the automaton."""
    print("=" * 60)
    print(f" NFA Simulator Interactive Mode: {machine.name}")
    print("=" * 60)
    print(f"States Q        : {{{', '.join(sorted(machine.states))}}}")
    print(f"Alphabet Σ      : {{{', '.join(sorted(machine.alphabet))}}}")
    print(f"Start State q0  : {machine.start_state}")
    print(f"Final States F  : {{{', '.join(sorted(machine.final_states))}}}")
    print(f"Supports ε      : {'Yes' if machine.has_epsilon else 'No'}")
    print("\nTransition Table:")
    print(format_transition_table(machine))
    print("=" * 60)
    print("Commands:")
    print("  <word>      : Simulate word (type empty string or 'eps' for ε)")
    print("  table       : Print transition table")
    print("  dot         : Print Graphviz DOT script")
    print("  html <file> : Export interactive HTML visualizer")
    print("  quit / exit : Exit interactive mode")
    print("=" * 60)

    while True:
        try:
            cmd = input("\nNFA> ").strip()
            if not cmd:
                continue
            if cmd.lower() in ("exit", "quit", "q"):
                print("Exiting interactive mode.")
                break
            elif cmd.lower() == "table":
                print(format_transition_table(machine))
            elif cmd.lower() == "dot":
                print(generate_graphviz_dot(machine))
            elif cmd.lower().startswith("html"):
                parts = cmd.split(maxsplit=1)
                filename = parts[1] if len(parts) > 1 else "nfa_visualizer.html"
                html_out = generate_interactive_html(machine)
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html_out)
                print(f"Exported interactive visualizer to: {filename}")
            else:
                # Treat as input word
                word = "" if cmd.lower() in ("eps", "epsilon", '""', "''") else cmd
                try:
                    result = machine.simulate(word)
                    print(result.format_trace())
                    if result.accepted and result.path is not None:
                        path_str = " -> ".join(
                            f"({src} -{sym}-> {dst})" for src, sym, dst in result.path
                        )
                        print(f"Accepting Path : {path_str}")
                except ValueError as err:
                    print(f"Validation Error: {err}", file=sys.stderr)
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break


def main() -> int:
    parser = argparse.ArgumentParser(
        description="NFA Simulator - Automata Theory & Computability (Bennett University CSET302)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "json_path",
        nargs="?",
        default=None,
        help="Path to JSON file containing NFA formal definition",
    )
    parser.add_argument(
        "input_word",
        nargs="?",
        default=None,
        help="Input string to simulate (empty or omitted for ε)",
    )
    parser.add_argument(
        "-t", "--table",
        action="store_true",
        help="Display formatted transition table and machine details",
    )
    parser.add_argument(
        "-d", "--dot",
        action="store_true",
        help="Print Graphviz DOT format representation to stdout",
    )
    parser.add_argument(
        "--svg",
        metavar="OUT_SVG",
        help="Export automaton diagram to SVG file",
    )
    parser.add_argument(
        "--html",
        metavar="OUT_HTML",
        help="Export full interactive HTML visualizer to file",
    )
    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="Run interactive exploration console",
    )
    parser.add_argument(
        "--web",
        nargs="?",
        const=8000,
        type=int,
        metavar="PORT",
        help="Launch the interactive web UI frontend server (default: 8000)",
    )
    parser.add_argument(
        "-p", "--path",
        action="store_true",
        help="Show concrete accepting computation path if string is accepted",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Print machine metadata and detailed diagnostic output",
    )

    args = parser.parse_args()

    # Launch web UI server if requested
    if args.web is not None:
        from server import run_server
        port = args.web if isinstance(args.web, int) else 8000
        run_server(port=port)
        return 0

    # Check if no file was given
    if not args.json_path:
        parser.print_help(sys.stderr)
        return 2

    # Load and validate NFA definition
    if not os.path.exists(args.json_path):
        print(f"Error: Machine definition file '{args.json_path}' not found.", file=sys.stderr)
        return 1

    try:
        machine = load_nfa_from_file(args.json_path)
    except Exception as err:
        print(f"Validation Error: {err}", file=sys.stderr)
        return 1

    # Verbose header
    if args.verbose:
        print(f"Machine: {machine.name}")
        print(f"States Q: {{{', '.join(sorted(machine.states))}}}")
        print(f"Alphabet Σ: {{{', '.join(sorted(machine.alphabet))}}}")
        print(f"Start State q0: {machine.start_state}")
        print(f"Final States F: {{{', '.join(sorted(machine.final_states))}}}")
        print()

    # Transition table display
    if args.table:
        print(format_transition_table(machine))
        if args.input_word is None and not args.interactive:
            return 0

    # Graphviz DOT display
    if args.dot:
        print(generate_graphviz_dot(machine))
        if args.input_word is None and not args.interactive:
            return 0

    # SVG export
    if args.svg:
        svg_content = generate_svg(machine)
        with open(args.svg, "w", encoding="utf-8") as f:
            f.write(svg_content)
        print(f"Exported SVG diagram to: {args.svg}")
        if args.input_word is None and not args.interactive:
            return 0

    # HTML export
    if args.html:
        word = args.input_word if args.input_word is not None else ""
        try:
            res = machine.simulate(word)
        except Exception:
            res = None
        html_content = generate_interactive_html(machine, initial_word=word, simulation_result=res)
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Exported interactive HTML visualizer to: {args.html}")
        if args.input_word is None and not args.interactive:
            return 0

    # Interactive mode
    if args.interactive:
        interactive_mode(machine)
        return 0

    # Simulation mode (default behavior)
    input_word = args.input_word if args.input_word is not None else ""
    try:
        result = machine.simulate(input_word)
        print(result.format_trace())
        if args.path and result.accepted and result.path is not None:
            path_str = " -> ".join(f"({src} -{sym}-> {dst})" for src, sym, dst in result.path)
            print(f"Accepting Path: {path_str}")
        return 0
    except ValueError as err:
        print(f"Validation Error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
