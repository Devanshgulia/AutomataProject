# NFA Simulator — Automata Theory and Computability (CSET302)

**Course:** CSET302 – Automata Theory and Computability  
**Institution:** Bennett University, School of Computer Science Engineering and Technology (SCSET)  
**Milestone:** Milestone-II — Final Simulator Demonstration & Evaluation (23–27 November 2026)  
**Faculty Evaluator:** Dr. Rashmi Kumari  
**Team Members:**
- Ayush Jain
- Nimish Jain
- Vinit Jha
- Devansh Gulia
- Ryaan Singh

---

## Overview: What does the simulator do?

The **NFA Simulator** is a formal, highly extensible computation engine and interactive educational workbench for simulating **Nondeterministic Finite Automata (NFAs)** and **$\epsilon$-NFAs**. 

In automata theory, a nondeterministic finite automaton can branch across multiple possible states upon reading an input symbol, or even transition spontaneously via $\epsilon$-moves without reading any symbol. Learners tracking a single branch manually often reject a valid string or prematurely accept before consuming the entire word.

This simulator solves that fundamental pedagogical problem by maintaining the exact mathematical set of all reachable **active states** after each prefix of the input string. At each step, it records a deterministic snapshot of active states, prints a clean step-by-step transition trace, and issues a rigorous `ACCEPT` or `REJECT` decision. In addition to the CLI trace, the project includes:
- An ASCII/Unicode transition table generator
- A Graphviz DOT exporter
- Pure-Python SVG diagram generation (zero external binaries required)
- A self-contained, interactive browser-based visualizer with tape animation and step controls.

---

## Supported features: list implemented operations

1. **Formal NFA Simulation ($M = (Q, \Sigma, \delta, q_0, F)$):**
   - Full support for finite non-empty state sets $Q$ and single-character input alphabets $\Sigma$.
   - Union of transitions across active states $\delta(q, a)$ using hash-set deduplication.
2. **$\epsilon$-Transition & $\epsilon$-Closure Support ($\epsilon$-NFAs):**
   - Automatic $\epsilon$-closure computation on the start state and after every symbol.
   - Cycle-safe BFS closure traversal preventing infinite loops or recursion depth errors.
3. **Strict Formal Validation:**
   - Detects missing required fields, non-string states, multi-character alphabet symbols, undeclared start/final states, and undeclared transition sources/targets.
   - Comprehensive input validation: flags characters outside $\Sigma$ with exact 1-based index and symbol.
4. **Step-by-Step Trace & Acceptance Verification:**
   - Prints table of step number, consumed symbol, and active state set in sorted format.
   - Rigorous acceptance: $w \in L(M) \iff \text{Active}_n \cap F \neq \emptyset$.
5. **Concrete Computation Path Extraction (`-p` / `--path`):**
   - Breadth-first search pathfinder that yields a concrete accepting transition sequence.
6. **Multiple Visualizers:**
   - Formatted ASCII/Unicode transition table with initial (`->`) and final (`*`) state indicators.
   - Graphviz DOT representation.
   - Native SVG diagram export.
   - Standalone interactive HTML visualizer with input tape animation.
7. **Interactive CLI Shell (`-i` / `--interactive`):**
   - Interactive REPL for testing multiple strings, viewing tables, and exporting assets dynamically.

---

## Technology stack and dependencies: versions

- **Language:** Python 3 (Tested on Python 3.12+ and Python 3.13.5)
- **Standard Library Modules:** `argparse`, `json`, `math`, `html`, `os`, `sys`, `unittest`, `itertools`, `subprocess`, `dataclasses`, `typing`
- **External Runtime Dependencies:** None (Zero third-party package dependencies required for simulation, testing, or SVG rendering).
- **Optional Tools for Documentation/Export:**
  - `pandoc` (for converting Markdown report to DOCX)
  - `Google Chrome` (headless mode for capturing screenshots and printing report to A4 PDF).

---

## Installation: numbered setup commands

1. **Clone or extract the repository:**
   ```bash
   git clone <repo-url> AutomataProject
   cd AutomataProject
   ```

2. **Verify Python 3 is installed:**
   ```bash
   python3 --version
   ```
   *(Ensure Python version is 3.10 or higher. No `pip install` required!)*

---

## How to run: exact command and entry point

The primary CLI entry point is `SourceCode/main.py`.

### 1. Launch the Web Frontend Application
You can run the web frontend in two ways:

#### Option A: With the Python Web Server & REST API Backend
```bash
python3 server.py
# or
python3 SourceCode/main.py --web
```
Then open [http://localhost:8000](http://localhost:8000) in your web browser.

#### Option B: Standalone / Offline Static Web App (Zero Server Required!)
Simply open `web/index.html` in any web browser:
```bash
open web/index.html
```

---

### 2. Basic Command-Line Simulation on an Input String
```bash
python3 SourceCode/main.py TestCases/ends_in_01.json 101
```

### 3. Simulating the Empty String ($\epsilon$)
Pass empty quotes `""` or omit the string argument:
```bash
python3 SourceCode/main.py TestCases/ends_in_01.json ""
```

### 4. Displaying Transition Table
```bash
python3 SourceCode/main.py TestCases/ends_in_01.json -t
```

### 5. Displaying Concrete Accepting Computation Path
```bash
python3 SourceCode/main.py TestCases/ends_in_01.json 101 -p
```

### 6. Interactive CLI Shell Mode
```bash
python3 SourceCode/main.py TestCases/ends_in_01.json -i
```

---

## Example: sample automaton definition, input and output

### Sample Definition (`TestCases/ends_in_01.json`)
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

### Sample Run 1: Accepted String (`101`)
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 101
 0  start    {q0}
 1  '1'      {q0}
 2  '0'      {q0, q1}
 3  '1'      {q0, q2}
ACCEPT
```

### Sample Run 2: Rejected String (`010`)
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 010
 0  start    {q0}
 1  '0'      {q0, q1}
 2  '1'      {q0, q2}
 3  '0'      {q0, q1}
REJECT
```

### Sample Run 3: Alphabet Validation Error (`012`)
```bash
$ python3 SourceCode/main.py TestCases/ends_in_01.json 012
Validation Error: Unknown symbol '2' at position 3. Valid alphabet Σ = {0, 1}
```

---

## Project structure: modules and responsibilities

```
AutomataProject/
├── README.md                          # Mandatory documentation and quick-start guide
├── Report/                            # Formal Milestone-II project reports
│   ├── Milestone2_Project_Report.md   # Complete technical report source in GitHub Markdown
│   ├── Milestone2_Project_Report.docx # Formatted DOCX report (converted via pandoc)
│   ├── Milestone2_Project_Report.html # Styled HTML report with print-to-PDF layout
│   └── Milestone2_Project_Report.pdf  # Final evaluated PDF report
├── Screenshots/                       # Visual evidence of features and execution
│   ├── 01_interactive_simulator.png   # Full interactive web visualizer screenshot
│   ├── 02_reference_nfa_diagram.png   # Rendered state diagram for Reference NFA A
│   ├── 03_terminal_accepted_101.png   # Terminal capture of accepted simulation
│   ├── 04_terminal_rejected_010.png   # Terminal capture of rejected simulation
│   ├── 05_terminal_validation_error.png # Terminal capture of validation error
│   ├── 06_terminal_test_suite.png     # Terminal capture of 16 passing unit tests
│   ├── 07_epsilon_nfa_diagram.png     # Rendered diagram for ε-NFA with ε-cycles
│   ├── contains_00.svg                # Standalone SVG diagram for Contains 00
│   ├── ends_in_01.svg                 # Standalone SVG diagram for Ends in 01
│   ├── epsilon_nfa.svg                # Standalone SVG diagram for Epsilon-NFA
│   └── interactive_visualizer.html    # Interactive browser simulator app
├── SourceCode/                        # Source implementation
│   ├── __init__.py                    # Package export interface
│   ├── nfa.py                         # Formal mathematical model, ε-closure & engine
│   ├── visualizer.py                  # Tables, DOT, SVG, and HTML generators
│   └── main.py                        # Command-line entry point & REPL
└── TestCases/                         # Test suite, JSON machines & execution logs
    ├── __init__.py                    # Test package marker
    ├── contains_00.json               # NFA recognizing binary words containing "00"
    ├── dead_end_nfa.json              # Machine B (transitions into empty set ∅)
    ├── ends_in_01.json                # Reference Machine A (binary words ending in 01)
    ├── epsilon_nfa.json               # ε-NFA with branching and ε-cycles
    ├── examples.json                  # Multi-machine catalog
    ├── invalid_undeclared_state.json  # Negative test: undeclared transition target
    ├── invalid_unknown_symbol.json    # Negative test: undeclared transition symbol
    ├── run_log.txt                    # Reproducible test and CLI run log
    ├── start_is_final.json            # Machine C (start state is final, accepts ε)
    └── test_nfa.py                    # Comprehensive unittest suite (16 test cases)
```

---

## Testing: command, test data and expected behavior

### Running the Full Automated Test Suite
Execute the standard Python `unittest` runner:
```bash
python3 -m unittest discover -s TestCases -v
```

### Test Suite Summary (16 Tests, 100% Pass Rate)
| Test ID | Method / Condition | Tested Feature / Input | Expected Behavior | Status |
|:---:|:---|:---|:---|:---:|
| **T01** | `test_T01_reference_accepted_101` | Reference NFA, word `101` | `ACCEPT`, final set $\{q0, q2\}$ | **PASS** |
| **T02** | `test_T02_reference_rejected_010` | Reference NFA, word `010` | `REJECT`, final set $\{q0, q1\}$ | **PASS** |
| **T03** | `test_T03_reference_empty_word` | Reference NFA, word `""` ($\epsilon$) | `REJECT`, initial set $\{q0\} \notin F$ | **PASS** |
| **T04** | `test_T04_start_state_is_final_empty_word` | Machine C, word `""` ($\epsilon$) | `ACCEPT`, start state $s \in F$ | **PASS** |
| **T05** | `test_T05_dead_end_empty_set` | Machine B, word `00` | Reaches $\emptyset$ at step 2, `REJECT` | **PASS** |
| **T06** | `test_T06_unknown_symbol_validation_error` | Reference NFA, word `012` | `ValueError` stating `'2'` at index 3 | **PASS** |
| **T07** | `test_T07_undeclared_destination_validation_error`| Undeclared destination `q9` | `ValueError` rejecting JSON load | **PASS** |
| **T08** | `test_T08_no_final_states` | Machine with $F = \emptyset$, word `01` | `REJECT` (no accepting state) | **PASS** |
| **T09** | `test_T09_multi_branch_convergence_deduplication`| Multi-path convergence | Converges to $\{q0, q2\}$, deduplicated | **PASS** |
| **T10** | `test_T10_exhaustive_binary_words_0_to_8`| All 511 binary words $\{0,1\}^{\le 8}$ | Exact agreement with `w.endswith("01")` | **PASS** |
| **T11** | `test_T11_epsilon_nfa_simulation` | $\epsilon$-NFA on `aab`, `bba`, `aaa` | Computes $\epsilon$-closure, accepts/rejects | **PASS** |
| **T12** | `test_T12_epsilon_cycle_termination` | $\epsilon$-cycle $q_{a1} \leftrightarrow q_{cycle}$ | Terminates safely without recursion error | **PASS** |
| **T13** | `test_T13_contains_00` | Substring `00` recognizer | Matches correct regular language | **PASS** |
| **T14** | `test_T14_definition_validation_errors` | Malformed schemas/missing fields | `ValueError` with clear error message | **PASS** |
| **T15** | `test_T15_visualizers` | Table, DOT, SVG, and HTML generators| Generates non-empty valid visualizations| **PASS** |
| **T16** | `test_T16_cli_execution` | Subprocess CLI invocation | Return code 0 for runs, 1 for error | **PASS** |

---

## Known limitations and troubleshooting

1. **Alphabet Format:** Input symbols are restricted to single-character strings (e.g. `'0'`, `'1'`, `'a'`). Multi-character tokens such as `"id"` or `"num"` are not supported in the alphabet $\Sigma$.
2. **Missing Transitions:** In accordance with standard formal automata semantics, an absent transition $(q, a)$ is treated as $\delta(q, a) = \emptyset$. It is not an error in the machine specification; branches that encounter missing transitions terminate in the empty set.
3. **Large Words:** Simulating extremely long strings ($n > 10^5$) generates large in-memory trace logs. For production batch classification of massive strings, a streaming mode or DFA conversion can be employed.
4. **Encoding:** All JSON input files must be saved with UTF-8 encoding.

---

## Team contributions and acknowledgements

### Member Contributions
| Member Name | Specific Subsystem & Responsibilities |
|:---|:---|
| **Ayush Jain** | Formal NFA mathematical formulation, input JSON schema design, and invariant inductive correctness proof. |
| **Nimish Jain** | Core active-state simulation engine, set union logic, and breadth-first accepting path extraction. |
| **Vinit Jha** | $\epsilon$-closure algorithm implementation, $\epsilon$-cycle termination handling, and edge-case validation. |
| **Devansh Gulia** | CLI interface design, argument parser, test runner integration, and interactive terminal REPL. |
| **Ryaan Singh** | Visualizer module (SVG, DOT, ASCII table, HTML visualizer) and formal technical report documentation. |

### Acknowledgements
We express our sincere gratitude to **Dr. Rashmi Kumari**, our faculty instructor for **CSET302: Automata Theory and Computability** at Bennett University, for her continuous guidance and thorough evaluation criteria.
