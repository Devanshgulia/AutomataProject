"""
NFA Simulator Core Engine
=========================
Course: CSET302 - Automata Theory and Computability
Project: NFA Simulator (Milestone-II)
Institution: Bennett University

This module implements the mathematical model of a Nondeterministic Finite
Automaton (NFA), supporting both ordinary NFAs and epsilon-NFAs.
It includes rigorous definition validation, active-state set simulation,
epsilon-closure computation, trace generation, and path extraction.
"""

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, List, Optional, Set, Tuple, Union
import json


EPSILON_SYMBOLS = {"", "ε", "epsilon", "EPSILON", "e", "λ"}
CANONICAL_EPSILON = "ε"


@dataclass(frozen=True)
class SimulationStep:
    """Represents a single step in the simulation trace."""
    step_number: int
    symbol: str  # Consumed symbol or 'start'
    active_states: FrozenSet[str]

    @property
    def formatted_states(self) -> str:
        """Returns the sorted active states formatted as a set string."""
        if not self.active_states:
            return "∅"
        sorted_states = sorted(self.active_states)
        return "{" + ", ".join(sorted_states) + "}"


@dataclass
class SimulationResult:
    """Result of an NFA simulation run."""
    accepted: bool
    input_string: str
    trace: List[SimulationStep]
    final_active_states: FrozenSet[str]
    accepting_states_reached: FrozenSet[str]
    path: Optional[List[Tuple[str, str, str]]] = None  # (source, symbol, dest) if accepted

    def format_trace(self) -> str:
        """Formats the step-by-step trace in the standard milestone specification."""
        lines = []
        for step in self.trace:
            if step.step_number == 0:
                sym_str = "start"
            else:
                sym_str = f"'{step.symbol}'"
            lines.append(f"{step.step_number:>2}  {sym_str:<8} {step.formatted_states}")
        lines.append("ACCEPT" if self.accepted else "REJECT")
        return "\n".join(lines)


class NFA:
    """
    Formal Nondeterministic Finite Automaton M = (Q, Σ, δ, q0, F).
    
    Attributes:
        states: Q, finite nonempty set of state identifiers.
        alphabet: Σ, finite set of single-character input symbols.
        start_state: q0, member of Q.
        final_states: F, subset of Q.
        transitions: δ, mapping (state, symbol) -> set of destination states.
        name: Optional descriptive machine label.
        has_epsilon: True if epsilon transitions are present.
    """

    def __init__(
        self,
        states: Set[str],
        alphabet: Set[str],
        start_state: str,
        final_states: Set[str],
        transitions: Dict[Tuple[str, str], Set[str]],
        name: str = "NFA",
    ):
        self.states: FrozenSet[str] = frozenset(states)
        self.alphabet: FrozenSet[str] = frozenset(alphabet)
        self.start_state: str = start_state
        self.final_states: FrozenSet[str] = frozenset(final_states)
        self.name: str = name

        # Normalise transitions: map (state, symbol) -> frozenset of destinations
        norm_transitions: Dict[Tuple[str, str], FrozenSet[str]] = {}
        has_eps = False

        for (state, sym), dests in transitions.items():
            sym_key = CANONICAL_EPSILON if sym in EPSILON_SYMBOLS else sym
            if sym_key == CANONICAL_EPSILON:
                has_eps = True
            key = (state, sym_key)
            existing = norm_transitions.get(key, frozenset())
            norm_transitions[key] = frozenset(existing | set(dests))

        self.transitions = norm_transitions
        self.has_epsilon = has_eps

    def epsilon_closure(self, states: Set[str]) -> FrozenSet[str]:
        """
        Computes the epsilon-closure of a given set of states.
        
        Uses a breadth-first search with a visited set to terminate cleanly
        even in the presence of epsilon cycles.
        """
        if not self.has_epsilon:
            return frozenset(states)

        closure: Set[str] = set(states)
        queue: List[str] = list(states)

        while queue:
            current = queue.pop(0)
            destinations = self.transitions.get((current, CANONICAL_EPSILON), frozenset())
            for dest in destinations:
                if dest not in closure:
                    closure.add(dest)
                    queue.append(dest)

        return frozenset(closure)

    def step(self, active_states: Set[str], symbol: str) -> FrozenSet[str]:
        """
        Computes the set of active states reached after consuming one symbol.
        Takes the union of all destinations δ(q, symbol) for q in active_states,
        followed by epsilon-closure of the resulting set.
        """
        next_states: Set[str] = set()
        for state in active_states:
            dests = self.transitions.get((state, symbol), frozenset())
            next_states.update(dests)

        return self.epsilon_closure(next_states)

    def validate_input_string(self, input_string: str) -> None:
        """
        Validates that every symbol in the input string belongs to the alphabet Σ.
        Raises ValueError with index and offending symbol if invalid.
        """
        for idx, char in enumerate(input_string):
            if char not in self.alphabet:
                raise ValueError(
                    f"Unknown symbol '{char}' at position {idx + 1}. "
                    f"Valid alphabet Σ = {{{', '.join(sorted(self.alphabet))}}}"
                )

    def simulate(self, input_string: str) -> SimulationResult:
        """
        Simulates the NFA on an input word string.
        
        Args:
            input_string: The sequence of symbols to simulate. Empty string implies ε.
            
        Returns:
            SimulationResult containing acceptance decision and full trace.
            
        Raises:
            ValueError: If input_string contains symbols outside Σ.
        """
        # Validate alphabet
        self.validate_input_string(input_string)

        # Initial active states: ε-closure({q0})
        active = self.epsilon_closure({self.start_state})
        trace = [SimulationStep(step_number=0, symbol="start", active_states=active)]

        # Process each symbol in the input string
        for idx, symbol in enumerate(input_string, start=1):
            active = self.step(active, symbol)
            trace.append(SimulationStep(step_number=idx, symbol=symbol, active_states=active))

        # Check acceptance: does the final active set contain any accepting state?
        accepting_reached = active & self.final_states
        accepted = len(accepting_reached) > 0

        # Attempt to reconstruct an accepting path if accepted
        path = self._find_accepting_path(input_string) if accepted else None

        return SimulationResult(
            accepted=accepted,
            input_string=input_string,
            trace=trace,
            final_active_states=active,
            accepting_states_reached=frozenset(accepting_reached),
            path=path,
        )

    def _find_accepting_path(self, input_string: str) -> Optional[List[Tuple[str, str, str]]]:
        """
        Backtracks or searches forward to find a concrete accepting path of transitions.
        Returns a list of (from_state, symbol, to_state) triples.
        """
        # (current_state, symbol_idx, path_so_far, visited_in_current_eps_chain)
        # Using BFS to find shortest accepting computation branch
        queue: List[Tuple[str, int, List[Tuple[str, str, str]], Set[str]]] = [
            (self.start_state, 0, [], {self.start_state})
        ]

        # First expand initial epsilon transitions
        while queue:
            curr_state, idx, path, eps_visited = queue.pop(0)

            # If all symbols consumed and current state is accepting
            if idx == len(input_string) and curr_state in self.final_states:
                return path

            # 1. Try epsilon transitions (does not advance idx)
            eps_dests = self.transitions.get((curr_state, CANONICAL_EPSILON), frozenset())
            for dest in eps_dests:
                if dest not in eps_visited:
                    queue.append((
                        dest,
                        idx,
                        path + [(curr_state, CANONICAL_EPSILON, dest)],
                        eps_visited | {dest}
                    ))

            # 2. Try consuming next symbol
            if idx < len(input_string):
                sym = input_string[idx]
                dests = self.transitions.get((curr_state, sym), frozenset())
                for dest in dests:
                    queue.append((
                        dest,
                        idx + 1,
                        path + [(curr_state, sym, dest)],
                        {dest}  # Reset epsilon visited set for new symbol position
                    ))

        return None

    def get_transition_table(self) -> Dict[str, Dict[str, List[str]]]:
        """Returns the full transition table as a nested dictionary."""
        symbols = sorted(self.alphabet)
        if self.has_epsilon:
            symbols.append(CANONICAL_EPSILON)

        table: Dict[str, Dict[str, List[str]]] = {}
        for state in sorted(self.states):
            table[state] = {}
            for sym in symbols:
                dests = self.transitions.get((state, sym), frozenset())
                table[state][sym] = sorted(dests)
        return table


def validate_nfa_data(data: dict) -> Tuple[Set[str], Set[str], str, Set[str], Dict[Tuple[str, str], Set[str]], str]:
    """
    Validates raw dictionary data defining an NFA according to strict formal rules.
    
    Raises:
        ValueError: If any mathematical or structural constraint is violated.
    """
    if not isinstance(data, dict):
        raise ValueError("NFA definition must be a JSON object (dictionary).")

    # 1. Check required fields
    required_fields = ["states", "alphabet", "start_state", "final_states", "transitions"]
    for f in required_fields:
        if f not in data:
            raise ValueError(f"Missing required field in NFA definition: '{f}'.")

    # 2. Validate states
    raw_states = data["states"]
    if not isinstance(raw_states, list) or len(raw_states) == 0:
        raise ValueError("Field 'states' must be a non-empty list of state strings.")
    states = set()
    for s in raw_states:
        if not isinstance(s, str) or not s.strip():
            raise ValueError(f"Invalid state name: '{s}'. States must be non-empty strings.")
        states.add(s.strip())

    # 3. Validate alphabet
    raw_alphabet = data["alphabet"]
    if not isinstance(raw_alphabet, list):
        raise ValueError("Field 'alphabet' must be a list of single-character symbols.")
    alphabet = set()
    for sym in raw_alphabet:
        if not isinstance(sym, str) or len(sym) != 1:
            raise ValueError(
                f"Invalid alphabet symbol: '{sym}'. Each symbol must be a single character."
            )
        if sym in EPSILON_SYMBOLS:
            raise ValueError(f"Alphabet cannot contain epsilon '{sym}' as a regular symbol.")
        alphabet.add(sym)

    # 4. Validate start_state
    start_state = data["start_state"]
    if not isinstance(start_state, str) or start_state not in states:
        raise ValueError(
            f"Start state '{start_state}' is not declared in the state set Q = {{{', '.join(sorted(states))}}}."
        )

    # 5. Validate final_states
    raw_final = data["final_states"]
    if not isinstance(raw_final, list):
        raise ValueError("Field 'final_states' must be a list of state strings.")
    final_states = set()
    for s in raw_final:
        if s not in states:
            raise ValueError(
                f"Final state '{s}' is not declared in the state set Q = {{{', '.join(sorted(states))}}}."
            )
        final_states.add(s)

    # 6. Validate transitions
    raw_transitions = data["transitions"]
    transitions: Dict[Tuple[str, str], Set[str]] = {}

    if isinstance(raw_transitions, list):
        for idx, t in enumerate(raw_transitions):
            if isinstance(t, dict):
                src = t.get("from")
                sym = t.get("symbol")
                dest = t.get("to")
            elif isinstance(t, (list, tuple)) and len(t) == 3:
                src, sym, dest = t
            else:
                raise ValueError(
                    f"Transition #{idx + 1} must be an object with 'from', 'symbol', 'to' or a 3-element list."
                )

            # Validate source state
            if src not in states:
                raise ValueError(
                    f"Transition #{idx + 1}: source state '{src}' is not in states set Q."
                )

            # Validate symbol
            is_eps = sym in EPSILON_SYMBOLS
            if not is_eps and sym not in alphabet:
                raise ValueError(
                    f"Transition #{idx + 1}: symbol '{sym}' is not in declared alphabet Σ."
                )

            # Validate destination(s)
            dest_list = [dest] if isinstance(dest, str) else dest
            if not isinstance(dest_list, (list, set, tuple)):
                raise ValueError(
                    f"Transition #{idx + 1}: destination '{dest}' must be a state string or list of strings."
                )

            for d in dest_list:
                if d not in states:
                    raise ValueError(
                        f"Transition #{idx + 1}: destination state '{d}' is not in states set Q."
                    )
                key = (src, CANONICAL_EPSILON if is_eps else sym)
                if key not in transitions:
                    transitions[key] = set()
                transitions[key].add(d)

    elif isinstance(raw_transitions, dict):
        for src, symbol_map in raw_transitions.items():
            if src not in states:
                raise ValueError(f"Transitions source state '{src}' is not in states set Q.")
            if not isinstance(symbol_map, dict):
                raise ValueError(f"Transitions mapping for state '{src}' must be an object.")
            for sym, dests in symbol_map.items():
                is_eps = sym in EPSILON_SYMBOLS
                if not is_eps and sym not in alphabet:
                    raise ValueError(
                        f"Transition from '{src}': symbol '{sym}' is not in declared alphabet Σ."
                    )
                dest_list = [dests] if isinstance(dests, str) else dests
                for d in dest_list:
                    if d not in states:
                        raise ValueError(
                            f"Transition from '{src}' on '{sym}': destination '{d}' is not in states set Q."
                        )
                    key = (src, CANONICAL_EPSILON if is_eps else sym)
                    if key not in transitions:
                        transitions[key] = set()
                    transitions[key].add(d)
    else:
        raise ValueError("Field 'transitions' must be a list of triples or a nested object.")

    name = data.get("name", "NFA")
    return states, alphabet, start_state, final_states, transitions, name


def load_nfa_from_file(filepath: str) -> NFA:
    """Loads and validates an NFA from a JSON file path."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    states, alphabet, start_state, final_states, transitions, name = validate_nfa_data(data)
    return NFA(states, alphabet, start_state, final_states, transitions, name=name)


def load_nfa_from_dict(data: dict) -> NFA:
    """Loads and validates an NFA from a Python dictionary."""
    states, alphabet, start_state, final_states, transitions, name = validate_nfa_data(data)
    return NFA(states, alphabet, start_state, final_states, transitions, name=name)
