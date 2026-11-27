"""
NFA Simulator Package
=====================
Course: CSET302 - Automata Theory and Computability
Bennett University
"""

from .nfa import (
    NFA,
    SimulationResult,
    SimulationStep,
    load_nfa_from_file,
    load_nfa_from_dict,
    validate_nfa_data,
    CANONICAL_EPSILON,
)
from .visualizer import (
    format_transition_table,
    generate_graphviz_dot,
    generate_svg,
    generate_interactive_html,
)

__all__ = [
    "NFA",
    "SimulationResult",
    "SimulationStep",
    "load_nfa_from_file",
    "load_nfa_from_dict",
    "validate_nfa_data",
    "CANONICAL_EPSILON",
    "format_transition_table",
    "generate_graphviz_dot",
    "generate_svg",
    "generate_interactive_html",
]
