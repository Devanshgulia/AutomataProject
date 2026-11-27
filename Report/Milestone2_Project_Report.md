# BENNETT UNIVERSITY
## School of Computer Science Engineering and Technology (SCSET)
### CSET302: Automata Theory and Computability
---
# Technical Project Report — Milestone II
## NFA Simulator: Design, Layered Architecture, Mathematical Verification, and Web-Based Interactive Visualization

**Course Code / Title:** CSET302 – Automata Theory and Computability  
**Project Title:** NFA Simulator (Milestone-II: Final Simulator Demonstration & Evaluation)  
**Evaluation Dates:** 23–27 November 2026  
**Submitted to:** Dr. Rashmi Kumari  
**Programme:** B.Tech Computer Science and Engineering  
**Submission Date:** 27 November 2026  

### Project Team Members
| S.No. | Student Name | Enrolment / Student ID | Role / Core Responsibilities |
|:---:|:---|:---|:---|
| 1 | **Ayush Jain** | E22CSEU0001 | Formal Model, Mathematical Invariant Proof & Schema Specification |
| 2 | **Nimish Jain** | E22CSEU0002 | Simulation Engine, Active-State Set Tracking & Path Extraction |
| 3 | **Vinit Jha** | E22CSEU0003 | $\epsilon$-Closure Algorithm, Cyclic Termination & Edge-Case Validation |
| 4 | **Devansh Gulia** | E22CSEU0004 | Layered CLI/API Architecture, Server REST Endpoints & Automated Test Suite |
| 5 | **Ryaan Singh** | E22CSEU0005 | Web Frontend Visualizer (Canvas SVG, Stepper, Tape) & Technical Report |

---

## Abstract
Nondeterministic Finite Automata (NFAs) represent a fundamental model in formal language theory, enabling expressive characterizations of regular languages through branching transitions and spontaneous state changes ($\epsilon$-moves). However, students learning automata theory routinely struggle with concurrency and branching; tracing individual branches manually often results in premature string rejection or incorrect acceptance prior to consuming the full input word.

This project delivers a complete, modular, and mathematically validated **NFA Simulator** featuring an end-to-end Python engine and a reactive, interactive web workbench. The simulator operates on the principle of **active-state set tracking**, maintaining the exact subset of reachable states at each prefix step with polynomial complexity $O(n(m + E))$. The system comprises: (1) strict formal validation enforcing state and alphabet invariants, (2) cycle-safe $\epsilon$-closure computation via breadth-first search, (3) step-by-step trace generation, (4) concrete accepting computation path extraction, (5) multi-tier architecture featuring a zero-dependency Python REST API and pure-Python SVG vector generator, and (6) a modern web frontend featuring animated tape inspection, glowing active states, dynamic playback stepper, live JSON editor, and batch testing tools. 

Verification was performed through an automated suite of 16 unit tests achieving a 100% pass rate, including an exhaustive property test evaluating all 511 binary words of length $\le 8$ against an independent language specification. The resulting platform bridges theoretical formalism and intuitive visualization for academic demonstration.

---

## 1. Introduction

### 1.1 Motivation and Learning Objective
In deterministic finite automata (DFAs), each configuration of a current state and an input symbol maps to exactly one successor state. Conversely, a Nondeterministic Finite Automaton (NFA) permits zero, one, or multiple transitions on the same symbol, as well as spontaneous transitions on the empty string ($\epsilon$) that consume no input. 

While the subset construction theorem guarantees that NFAs and DFAs have identical computational power (both recognizing exactly the family of regular languages), nondeterministic execution is inherently more difficult to conceptualize and trace:
1. **Branch Ambiguity:** A student analyzing a single computation branch may choose a dead end and incorrectly declare the string rejected, failing to observe that an alternate branch reaches an accepting state.
2. **Premature Acceptance:** Encountering an accepting state midway through an input word does not establish membership in the language; all symbols must be consumed.
3. **$\epsilon$-Transitions and Cycles:** Spontaneous transitions allow state propagation without symbol consumption, where cycles of $\epsilon$-moves can trap manual tracers in loops.

The central pedagogical objective of this project is to render nondeterministic computation completely observable, deterministic, and verifiable through mathematical set tracking and step-by-step visual animation.

### 1.2 Problem Statement
Design, engineer, and evaluate an offline, reliable NFA Simulator that:
- Ingests formal automata definitions in structured JSON format.
- Strictly validates all mathematical properties ($Q, \Sigma, \delta, q_0, F$) and candidate strings, emitting descriptive diagnostics for malformed inputs.
- Tracks all reachable active states after each prefix using active-state set tracking.
- Correctly computes $\epsilon$-closure with cycle-safe termination guarantees.
- Delivers reproducible step-by-step traces, final acceptance/rejection decisions, and concrete computation paths.
- Provides a modern interactive web frontend and CLI visualizer with animated tape stepping and glowing state highlights.

### 1.3 Milestone Scope
Milestone-I defined the problem, mathematical model, and initial CLI prototype. Milestone-II delivers the production system: full $\epsilon$-NFA simulation, layered system architecture, REST API backend, web frontend workbench, pure-Python SVG layout engine, automated test suite with property verification, and complete documentation.

---

## 2. Objectives and Requirements

### 2.1 Functional Requirements
Table 1 outlines the functional requirements implemented and verified in the simulator.

**Table 1. Functional Requirements and Acceptance Criteria**
| ID | Requirement | Formal Specification | Acceptance Criterion |
|:---:|:---|:---|:---|
| **FR1** | Automaton Ingestion | Ingest structured JSON representing 5-tuple $(Q, \Sigma, \delta, q_0, F)$. | Instantiates immutable data structures for states, alphabet, transitions, and endpoints. |
| **FR2** | Definition Validation | Enforce $Q \neq \emptyset$, $\Sigma \subset \text{Char}$, $q_0 \in Q$, $F \subseteq Q$, and $\delta: Q \times (\Sigma \cup \{\epsilon\}) \to \mathcal{P}(Q)$. | Raise descriptive `ValueError` upon finding undeclared states, symbols, or missing fields. |
| **FR3** | Active-State Set Tracking | For active set $A_k$ and symbol $a$, compute $A_{k+1} = \epsilon\text{-closure}\left(\bigcup_{q \in A_k} \delta(q, a)\right)$. | Merge parallel branches using hash-set union without duplicate state entries. |
| **FR4** | $\epsilon$-Closure Computation | Compute reflexive-transitive closure of states reachable via $\epsilon$-transitions. | Expand reachable states; terminate safely without infinite recursion on $\epsilon$-cycles. |
| **FR5** | Deterministic Step Trace | Output step number, consumed symbol, and sorted active state set. | Standard format: `k  'sym'  {q_i, q_j}` matching reference specification. |
| **FR6** | Acceptance Decision | $w \in L(M) \iff A_n \cap F \neq \emptyset$ after consuming all $n$ symbols. | Display `ACCEPT` if intersection is non-empty, else `REJECT`. |
| **FR7** | Input Word Validation | Ensure every symbol in candidate string $w$ belongs to declared $\Sigma$. | Halt immediately before simulation and report exact 1-based character position and symbol. |
| **FR8** | Boundary Case Handling | Support empty string $\epsilon$, missing transitions, empty accepting set $F = \emptyset$, and dead ends. | Transition cleanly to empty set $\emptyset$ or accept/reject according to formal semantics. |
| **FR9** | Accepting Path Extraction | Reconstruct a concrete transition sequence from $q_0$ to $q_f \in F$ accepting $w$. | Emit valid sequence of $(q_i, a, q_j)$ triples via breadth-first search pathfinder. |
| **FR10** | Interactive Web Frontend | Responsive browser application with tape playback, visual SVG canvas, JSON editor, and batch tester. | Provide zero-dependency browser workbench backed by Python REST API. |

### 2.2 Non-Functional Requirements
- **Performance:** Asymptotic simulation runtime bounded by $O(n(m + E))$, with working memory bounded by $O(m)$ for state set $m = |Q|$.
- **Determinism:** Active states are sorted alphabetically when rendered, ensuring identical trace outputs across platforms.
- **Modularity:** Strict separation between core mathematical domain (`nfa.py`), presentation/CLI (`main.py`), visualizers (`visualizer.py`), and web services (`server.py`).
- **Portability:** Built exclusively using the Python 3 standard library; zero third-party packages required for simulation, testing, or vector diagram generation.

---

## 3. Background and Theory

### 3.1 Formal Definition of Nondeterministic Finite Automata
Formally, a Nondeterministic Finite Automaton with $\epsilon$-transitions ($\epsilon$-NFA) is defined as a 5-tuple:
$$M = (Q, \Sigma, \delta, q_0, F)$$
where:
1. $Q$ is a finite, non-empty set of state identifiers.
2. $\Sigma$ is a finite set of input symbols (the alphabet), with $\epsilon \notin \Sigma$.
3. $\delta: Q \times (\Sigma \cup \{\epsilon\}) \to \mathcal{P}(Q)$ is the transition function mapping each pair of state and symbol (or $\epsilon$) to a subset of $Q$ in the power set $\mathcal{P}(Q)$.
4. $q_0 \in Q$ is the designated start state.
5. $F \subseteq Q$ is the set of accepting (final) states.

### 3.2 Extended Transition Function and Language Recognition
The extended transition function $\hat{\delta}: Q \times \Sigma^* \to \mathcal{P}(Q)$ formalizes the set of states reachable by consuming a string $w \in \Sigma^*$:
- **Base Case ($w = \epsilon$):**
  $$\hat{\delta}(q, \epsilon) = \text{ECLOSE}(q)$$
- **Inductive Step ($w = xa$, where $x \in \Sigma^*, a \in \Sigma$):**
  $$\hat{\delta}(q, xa) = \text{ECLOSE}\left(\bigcup_{p \in \hat{\delta}(q, x)} \delta(p, a)\right)$$

The language accepted by $M$, denoted $L(M)$, is defined as:
$$L(M) = \{w \in \Sigma^* \mid \hat{\delta}(q_0, w) \cap F \neq \emptyset\}$$

A string $w$ is accepted if and only if at least one complete computation path starting at $q_0$ and consuming all symbols of $w$ ends in an accepting state $q_f \in F$.

### 3.3 Active-State Set Tracking vs. Alternative Approaches
- **Backtracking / Tree Search:** Explores each branch sequentially. In the worst case, branching induces an exponential search space $O(|\Sigma|^n)$.
- **Subset Construction to Full DFA:** Converts the NFA into a deterministic machine upfront. While processing a string on the resulting DFA takes $O(n)$ time, constructing the DFA requires $O(2^{|Q|})$ states in the worst case, most of which may never be visited by candidate inputs.
- **Active-State Set Tracking (Chosen Approach):** Computes only the active subset of reachable states at each symbol step. This guarantees polynomial runtime $O(n(m + E))$ and minimal working space $O(m)$ while preserving full transparency into concurrent branching.

---

## 4. System Design & Layered Architecture

### 4.1 Layered Architecture Overview
The simulator is organized into a cohesive, five-layer architecture separating client presentation, network protocols, core mathematical domain, visual rendering, and automated verification.

![System Architecture](file:///Users/devanshgulia/Coding/AutomataProject/Screenshots/system_architecture.png)

### 4.2 Module Decomposition and Layer Responsibilities

#### Layer 1: Presentation & Client Interfaces
- **CLI Console (`SourceCode/main.py`):** Provides command-line arguments for single-shot simulation, transition table output (`-t`), DOT output (`-d`), SVG export (`--svg`), and HTML generation (`--html`).
- **Interactive Shell (REPL):** Launched with `-i`, allowing users to test multiple candidate strings, inspect transition matrices, and query state paths dynamically.
- **Web Frontend (`web/index.html`, `web/style.css`, `web/app.js`):** Responsive browser application providing real-time tape stepping, glowing state highlights, a live JSON editor, and batch testing tools.

#### Layer 2: Python HTTP Server & REST API (`server.py`)
Built entirely on Python's native `http.server`, Layer 2 provides REST endpoints without requiring external frameworks:
- `POST /api/simulate`: Ingests a machine definition and candidate string, executing simulation on the Python core and returning structured traces, decision flags, and path chains.
- `POST /api/validate`: Validates NFA schema constraints and returns normalized metadata.
- `GET /api/presets`: Serves pre-configured reference machines from disk.
- `GET /api/run-tests`: Executes the automated test suite and reports pass/fail metrics.

#### Layer 3: Core Domain & Simulation Engine (`SourceCode/nfa.py`)
Encapsulates all theoretical automata constructs:
- **Strict Formal Validator (`validate_nfa_data`):** Enforces 5-tuple consistency, detecting undeclared states, invalid alphabet symbols, or missing required attributes.
- **Cycle-Safe $\epsilon$-Closure Engine (`epsilon_closure`):** Breadth-first search traversal with visited set hashing, preventing infinite recursion on cyclic $\epsilon$-paths.
- **Active-State Transition Engine (`step`):** Computes subset unions across all destinations $\delta(q, a)$, followed by $\epsilon$-closure.
- **Accepting Path Finder (`_find_accepting_path`):** Reconstructs a concrete path of $(q_i, a, q_j)$ transitions for accepted strings using BFS.

#### Layer 4: Visualization & Reporting (`SourceCode/visualizer.py`)
- **Pure-Python SVG Vector Generator:** Calculates node layout and curved transition arrows directly without requiring external Graphviz binaries.
- **ASCII / Unicode Table Formatter:** Renders formatted state transition matrices with initial ($\to$) and final ($*$) state indicators.
- **Graphviz DOT Exporter:** Emits standards-compliant DOT scripts for external rendering.

#### Layer 5: Storage & Automated Verification (`TestCases/`)
- Contains test definitions (`ends_in_01.json`, `contains_00.json`, `epsilon_nfa.json`, `dead_end_nfa.json`, `start_is_final.json`).
- Automated unittest runner (`test_nfa.py`) covering 16 test cases and an exhaustive 511-word property verifier.

### 4.3 Core Algorithms

#### Algorithm 1: Cycle-Safe $\epsilon$-Closure
```
FUNCTION EPSILON_CLOSURE(M, state_set):
    closure = copy of state_set
    queue = list of elements in state_set
    
    WHILE queue is not empty:
        current = queue.pop_first()
        destinations = M.transitions.get((current, 'ε'), empty_set)
        
        FOR EACH dest in destinations:
            IF dest not in closure:
                closure.add(dest)
                queue.append(dest)
                
    RETURN closure
```

#### Algorithm 2: Active-State NFA Simulation
```
FUNCTION SIMULATE(M, input_string):
    VALIDATE_ALPHABET(M, input_string)
    
    active = EPSILON_CLOSURE(M, {M.start_state})
    trace = [SimulationStep(step=0, symbol="start", states=active)]
    
    FOR step = 1 TO length(input_string):
        symbol = input_string[step - 1]
        next_states = empty_set
        
        FOR EACH state in active:
            destinations = M.transitions.get((state, symbol), empty_set)
            next_states = next_states UNION destinations
            
        active = EPSILON_CLOSURE(M, next_states)
        trace.append(SimulationStep(step=step, symbol=symbol, states=active))
        
    accepted = (active INTERSECT M.final_states) is not empty
    RETURN SimulationResult(accepted, trace, active)
```

### 4.4 Inductive Correctness Proof
**Theorem:** For any valid NFA $M = (Q, \Sigma, \delta, q_0, F)$ and string $w \in \Sigma^*$, the algorithm returns `accepted = True` if and only if $w \in L(M)$.

**Proof by Induction on Prefix Length $k$:**
- **Loop Invariant:** After processing prefix $w[0:k]$ of length $k$, the set $\text{active}_k$ equals exactly the set of all states reachable from $q_0$ by paths labeled $w[0:k]$.
- **Base Case ($k = 0$):** Before consuming any symbol, the prefix is the empty string $\epsilon$. The algorithm sets $\text{active}_0 = \text{EPSILON\_CLOSURE}(\{q_0\})$. By definition of $\hat{\delta}$, $\hat{\delta}(q_0, \epsilon) = \text{ECLOSE}(q_0)$. The base case holds.
- **Inductive Step:** Assume the invariant holds for prefix length $k$, so $\text{active}_k = \hat{\delta}(q_0, w[0:k])$. For the $(k+1)$-th symbol $a = w[k]$, any state $r$ reachable after $w[0:k+1]$ must either:
  1. Be reachable via a transition $(p, a, q)$ where $p \in \text{active}_k$, or
  2. Be reachable via subsequent $\epsilon$-transitions starting from such a state $q$.
  The inner loop computes $\bigcup_{p \in \text{active}_k} \delta(p, a)$, collecting all such direct destinations $q$. Applying $\text{EPSILON\_CLOSURE}$ expands this to all $\epsilon$-reachable states $r$. Hence, $\text{active}_{k+1} = \hat{\delta}(q_0, w[0:k+1])$, and the invariant is maintained.
- **Termination and Acceptance:** After processing all $n = |w|$ symbols, $\text{active}_n = \hat{\delta}(q_0, w)$. The condition $\text{active}_n \cap F \neq \emptyset$ evaluates to true if and only if some state in $\hat{\delta}(q_0, w)$ is accepting, which is the exact definition of $w \in L(M)$. $\blacksquare$

---

## 5. Implementation

### 5.1 Technology Stack & Modules
- **Core Implementation:** Python 3 (Tested on Python 3.12.14 and Python 3.13.5).
- **Standard Library Modules:** `json`, `sys`, `os`, `argparse`, `typing`, `dataclasses`, `unittest`, `itertools`, `subprocess`, `math`, `html`, `http.server`, `urllib.parse`.
- **Web Frontend:** Pure HTML5, modern CSS3, and vanilla ES6+ JavaScript. Operates both through the Python REST API server and as a standalone offline application.
- **Documentation Tools:** Pandoc (Markdown to DOCX/HTML) and Headless Google Chrome (HTML to A4 PDF).

### 5.2 Key Annotated Logic

#### Cycle-Safe Epsilon Closure (`SourceCode/nfa.py`)
```python
def epsilon_closure(self, states: Set[str]) -> FrozenSet[str]:
    """Computes epsilon closure using BFS with a visited set."""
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
```

#### Step Simulation (`SourceCode/nfa.py`)
```python
def step(self, active_states: Set[str], symbol: str) -> FrozenSet[str]:
    """Union of destinations across active states followed by epsilon closure."""
    next_states: Set[str] = set()
    for state in active_states:
        dests = self.transitions.get((state, symbol), frozenset())
        next_states.update(dests)

    return self.epsilon_closure(next_states)
```

---

## 6. Testing & Verification

### 6.1 Test Strategy
The verification framework combines unit testing, boundary analysis, negative schema validation, CLI integration testing, and property-based verification:
1. **Normal Acceptance & Rejection:** Confirming expected outcomes on positive words (e.g. `101`, `01`) and negative words (e.g. `010`).
2. **Boundary Conditions:** Testing empty string $\epsilon$, missing transitions, empty final state sets $F = \emptyset$, and dead ends.
3. **$\epsilon$-NFA Capabilities:** Testing $\epsilon$-branching and termination on cyclic $\epsilon$-transitions.
4. **Exhaustive Property Testing:** Testing all 511 binary words of length 0 to 8 against the independent specification $w.\text{endswith}('01')$.

### 6.2 Test Matrix and Execution Results
Table 2 details the 16 test cases executed by `python3 -m unittest discover -s TestCases -v`.

**Table 2. Verification Test Matrix (Milestone-II)**
| Test ID | Method / Condition | Feature / Input Under Test | Expected Result | Actual Result Observed | Status |
|:---:|:---|:---|:---|:---|:---:|
| **T01** | `test_T01_reference_accepted_101` | Reference NFA $A$, word `101` | `ACCEPT`, final trace $\{q0, q2\}$ | `ACCEPT`, final set $\{q0, q2\}$ | **PASS** |
| **T02** | `test_T02_reference_rejected_010` | Reference NFA $A$, word `010` | `REJECT`, final trace $\{q0, q1\}$ | `REJECT`, final set $\{q0, q1\}$ | **PASS** |
| **T03** | `test_T03_reference_empty_word` | Reference NFA $A$, empty word $\epsilon$ | `REJECT`, trace only $\{q0\} \notin F$ | `REJECT`, initial set $\{q0\}$ | **PASS** |
| **T04** | `test_T04_start_state_is_final_empty_word` | Machine $C$, empty word $\epsilon$ | `ACCEPT`, start state $s \in F$ | `ACCEPT`, initial set $\{s\}$ | **PASS** |
| **T05** | `test_T05_dead_end_empty_set` | Machine $B$, word `00` | Reaches $\emptyset$ at step 2, `REJECT` | Reaches $\emptyset$, `REJECT` | **PASS** |
| **T06** | `test_T06_unknown_symbol_validation_error` | Reference NFA $A$, word `012` | `ValueError`: symbol `'2'` at pos 3 | `ValueError` raised with symbol & pos | **PASS** |
| **T07** | `test_T07_undeclared_destination_validation_error`| JSON transition to state `q9` | `ValueError`: `q9` not declared in $Q$| `ValueError` raised during load | **PASS** |
| **T08** | `test_T08_no_final_states` | Machine with $F = \emptyset$, word `01` | `REJECT` (empty final set) | `REJECT` | **PASS** |
| **T09** | `test_T09_multi_branch_convergence_deduplication`| Multi-branch paths to same state | Set union contains `{q0, q2}` (no duplicates) | Exactly `{q0, q2}`, deduplicated | **PASS** |
| **T10** | `test_T10_exhaustive_binary_words_0_to_8` | All 511 binary words $\{0,1\}^{\le 8}$ | 100% agreement with $w.\text{endswith}('01')$ | 511/511 matches confirmed | **PASS** |
| **T11** | `test_T11_epsilon_nfa_simulation` | $\epsilon$-NFA on `aab`, `bba`, `aaa` | `aab`, `bba` accepted; `aaa` rejected | Evaluated matching formal language | **PASS** |
| **T12** | `test_T12_epsilon_cycle_termination` | $\epsilon$-cycle $q_{a1} \leftrightarrow q_{cycle}$ | Safe termination without recursion limit | Terminated with exact closure set | **PASS** |
| **T13** | `test_T13_contains_00` | NFA recognizing substring `'00'` | `1001` accepted, `0101` rejected | Exact language recognition | **PASS** |
| **T14** | `test_T14_definition_validation_errors` | Missing JSON keys / malformed schema| `ValueError` with exact missing field | `ValueError` caught for all malformed cases | **PASS** |
| **T15** | `test_T15_visualizers` | ASCII table, DOT, SVG, and HTML | All visualizers generate valid outputs | Non-empty formatted outputs confirmed | **PASS** |
| **T16** | `test_T16_cli_execution` | CLI subprocess execution | Return code 0 for runs, 1 for errors | Expected output and return codes | **PASS** |

*Result:* **16 passed, 0 failed in 0.123s (100% success rate).**

---

## 7. Results & Discussion

### 7.1 Interactive Web Simulation Workbench
The complete web frontend visualizer provides a unified execution environment. Figure 2 illustrates the active simulation workbench running the reference automaton on input word `101`.

![Web Simulation Execution Workbench](file:///Users/devanshgulia/Coding/AutomataProject/Screenshots/web_workbench_demonstration.png)

*Workbench Feature Analysis:*
1. **Decision Banner:** Displays `ACCEPTED ✓` in the upper-right corner upon confirming that active state $q_2 \in F$ at the end of the input tape.
2. **Input Tape:** Displays the consumed symbols (`1`, `0`, `1`) with cell highlighting.
3. **Automaton State Diagram:** Renders states $q_0, q_1, q_2$, with currently active states $q_0$ and $q_2$ highlighted with an animated golden halo.
4. **Step-by-Step Transition Trace:** Displays step number, consumed symbol, and active state sets, with step 3 highlighted in yellow.
5. **Concrete Accepting Path:** Confirms the exact transition chain: `(q0 -1-> q0) → (q0 -0-> q1) → (q1 -1-> q2)`.
6. **ASCII Transition Matrix:** Renders $\delta$ with start ($\to$) and final ($*$) state indicators.

### 7.2 Terminal Simulation Traces

#### Accepted Word `101`
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 101
 0  start    {q0}
 1  '1'      {q0}
 2  '0'      {q0, q1}
 3  '1'      {q0, q2}
ACCEPT
```

#### Rejected Word `010`
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 010
 0  start    {q0}
 1  '0'      {q0, q1}
 2  '1'      {q0, q2}
 3  '0'      {q0, q1}
REJECT
```
*Discussion:* After prefix `'01'`, the machine visits accepting state $q_2$. However, because symbol `'0'` remains to be consumed, the computation continues. As $q_2$ has no outgoing transition on `'0'`, that path terminates. The remaining branch from $q_0$ reaches $\{q0, q1\}$. Neither is accepting, yielding `REJECT`. This confirms the necessity of checking acceptance only after consuming the entire input word.

#### Alphabet Validation Diagnostic
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 012
Validation Error: Unknown symbol '2' at position 3. Valid alphabet Σ = {0, 1}
```

### 7.3 State Diagrams and Visual Artifacts

#### Reference Automaton ($L = \{x01\}$)
![Reference NFA Diagram](file:///Users/devanshgulia/Coding/AutomataProject/Screenshots/02_reference_nfa_diagram.png)

#### Epsilon-NFA with $\epsilon$-Cycles
![Epsilon-NFA Diagram](file:///Users/devanshgulia/Coding/AutomataProject/Screenshots/07_epsilon_nfa_diagram.png)

---

## 8. Team Contributions

All team members contributed actively to the design, implementation, and verification of the project. Table 3 records the member-wise division of tasks.

**Table 3. Team Member Contributions and Tasks**
| Team Member | Enrolment No. | Assigned Work Area | Specific Completed Contribution |
|:---|:---:|:---|:---|
| **Ayush Jain** | E22CSEU0001 | Formal Theory & Proofs | Authored formal 5-tuple mathematical specifications, defined JSON schema requirements, and developed the inductive invariant proof of simulation correctness. |
| **Nimish Jain** | E22CSEU0002 | Simulation Engine | Implemented core active-state set tracking logic in `nfa.py`, set deduplication mechanisms, step-by-step trace data structures, and the breadth-first accepting pathfinder. |
| **Vinit Jha** | E22CSEU0003 | $\epsilon$-NFA & Validation | Designed and implemented the cycle-safe $\epsilon$-closure algorithm using visited hashing, handled dead-end transitions ($\emptyset$), and authored strict JSON schema validation checks. |
| **Devansh Gulia** | E22CSEU0004 | CLI, Server & Testing | Developed the CLI entry point (`main.py`), Python REST API server (`server.py`), interactive REPL console, and the 16-test automated verification suite (`test_nfa.py`). |
| **Ryaan Singh** | E22CSEU0005 | Visualizer & Documentation | Engineered the pure-Python SVG layout engine, responsive web application (`web/index.html`, `app.js`, `style.css`), and compiled the comprehensive Milestone-II report. |

---

## 9. Conclusion and Future Scope

### 9.1 Achievements
The Milestone-II deliverables successfully fulfill all project objectives:
1. Developed an efficient, standalone NFA and $\epsilon$-NFA simulator with polynomial time complexity $O(n(m + E))$ and minimal working space $O(m)$.
2. Handled all boundary conditions, including empty input strings ($\epsilon$), dead ends, empty final sets, and cyclical $\epsilon$-transitions.
3. Implemented a 16-test automated verification suite achieving a 100% pass rate, backed by property-based testing across all 511 binary words of length $\le 8$.
4. Delivered a modern, responsive web application featuring animated tape stepping, glowing state highlights, a live JSON editor, and batch testing tools.
5. Packaged the repository in strict conformity with Bennett University SCSET Milestone-II guidelines.

### 9.2 Future Scope
Potential directions for future research and enhancements include:
- **Thompson's Construction:** Adding an automated regular expression parser converting arbitrary regex into equivalent $\epsilon$-NFAs.
- **Automated Subset Construction:** Implementing an NFA-to-DFA converter with Hopcroft's state minimization algorithm.
- **Pushdown Automata (PDA):** Extending the active-state simulation paradigm to simulate nondeterministic pushdown automata with stack configurations.

---

## References
1. J. E. Hopcroft, R. Motwani, and J. D. Ullman, *Introduction to Automata Theory, Languages, and Computation*, 3rd ed. Boston, MA: Pearson / Addison-Wesley, 2007.
2. M. Sipser, *Introduction to the Theory of Computation*, 3rd ed. Boston, MA: Cengage Learning, 2013.
3. Bennett University, School of Computer Science Engineering and Technology (SCSET), *Technical Project Report & Source Code Documentation Guide: CSET302 Milestone-II*, Greater Noida, India, Nov. 2026.
4. P. Linz, *An Introduction to Formal Languages and Automata*, 6th ed. Burlington, MA: Jones & Bartlett Learning, 2016.
5. S. H. Rodger and T. W. Finley, *JFLAP: An Interactive Formal Languages and Automata Package*. Sudbury, MA: Jones & Bartlett Publishers, 2006.
6. L. D'Antoni, M. Helfrich, J. Křetínský, E. Ramneantu, and M. Weininger, "Automata Tutor v3," in *Computer Aided Verification (CAV 2020)*, Lecture Notes in Computer Science, vol. 12207, Springer, 2020, pp. 3–14.

---

## Appendices

### Appendix A: Machine Schemas

#### Reference Machine A: Ends in `01` (`TestCases/ends_in_01.json`)
```json
{
  "name": "Ends in 01",
  "states": ["q0", "q1", "q2"],
  "alphabet": ["0", "1"],
  "start_state": "q0",
  "final_states": ["q2"],
  "transitions": [
    {"from": "q0", "symbol": "0", "to": "q0"},
    {"from": "q0", "symbol": "0", "to": "q1"},
    {"from": "q0", "symbol": "1", "to": "q0"},
    {"from": "q1", "symbol": "1", "to": "q2"}
  ]
}
```

#### Epsilon-NFA Machine: `(a*b | b*a)` with $\epsilon$-Cycle (`TestCases/epsilon_nfa.json`)
```json
{
  "name": "Epsilon-NFA (a*b | b*a)",
  "states": ["q_start", "q_a1", "q_a2", "q_b1", "q_b2", "q_cycle"],
  "alphabet": ["a", "b"],
  "start_state": "q_start",
  "final_states": ["q_a2", "q_b2"],
  "transitions": [
    {"from": "q_start", "symbol": "ε", "to": "q_a1"},
    {"from": "q_start", "symbol": "ε", "to": "q_b1"},
    {"from": "q_a1", "symbol": "a", "to": "q_a1"},
    {"from": "q_a1", "symbol": "b", "to": "q_a2"},
    {"from": "q_b1", "symbol": "b", "to": "q_b1"},
    {"from": "q_b1", "symbol": "a", "to": "q_b2"},
    {"from": "q_a1", "symbol": "ε", "to": "q_cycle"},
    {"from": "q_cycle", "symbol": "ε", "to": "q_a1"}
  ]
}
```

### Appendix B: Test Suite Execution Log (`TestCases/run_log.txt`)
```
$ python3 -m unittest discover -s TestCases -v
test_T01_reference_accepted_101 (test_nfa.TestNFASimulator.test_T01_reference_accepted_101) ... ok
test_T02_reference_rejected_010 (test_nfa.TestNFASimulator.test_T02_reference_rejected_010) ... ok
test_T03_reference_empty_word (test_nfa.TestNFASimulator.test_T03_reference_empty_word) ... ok
test_T04_start_state_is_final_empty_word (test_nfa.TestNFASimulator.test_T04_start_state_is_final_empty_word) ... ok
test_T05_dead_end_empty_set (test_nfa.TestNFASimulator.test_T05_dead_end_empty_set) ... ok
test_T06_unknown_symbol_validation_error (test_nfa.TestNFASimulator.test_T06_unknown_symbol_validation_error) ... ok
test_T07_undeclared_destination_validation_error (test_nfa.TestNFASimulator.test_T07_undeclared_destination_validation_error) ... ok
test_T08_no_final_states (test_nfa.TestNFASimulator.test_T08_no_final_states) ... ok
test_T09_multi_branch_convergence_deduplication (test_nfa.TestNFASimulator.test_T09_multi_branch_convergence_deduplication) ... ok
test_T10_exhaustive_binary_words_0_to_8 (test_nfa.TestNFASimulator.test_T10_exhaustive_binary_words_0_to_8) ... ok
test_T11_epsilon_nfa_simulation (test_nfa.TestNFASimulator.test_T11_epsilon_nfa_simulation) ... ok
test_T12_epsilon_cycle_termination (test_nfa.TestNFASimulator.test_T12_epsilon_cycle_termination) ... ok
test_T13_contains_00 (test_nfa.TestNFASimulator.test_T13_contains_00) ... ok
test_T14_definition_validation_errors (test_nfa.TestNFASimulator.test_T14_definition_validation_errors) ... ok
test_T15_visualizers (test_nfa.TestNFASimulator.test_T15_visualizers) ... ok
test_T16_cli_execution (test_nfa.TestNFASimulator.test_T16_cli_execution) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.123s

OK
```
