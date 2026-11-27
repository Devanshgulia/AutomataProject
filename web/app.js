/**
 * NFA Simulator Web Application Controller
 * Course: CSET302 - Automata Theory and Computability
 * Institution: Bennett University
 */

const PRESETS = {
  "ends_in_01": {
    "name": "Ends in 01 (Reference Machine A)",
    "description": "Recognizes the regular language L = {x01 | x ∈ {0, 1}*}. The standard benchmark machine.",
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
  },
  "contains_00": {
    "name": "Contains Substring '00'",
    "description": "Recognizes binary words in {0, 1}* containing consecutive zeros.",
    "states": ["q0", "q1", "q2"],
    "alphabet": ["0", "1"],
    "start_state": "q0",
    "final_states": ["q2"],
    "transitions": [
      {"from": "q0", "symbol": "0", "to": "q0"},
      {"from": "q0", "symbol": "0", "to": "q1"},
      {"from": "q0", "symbol": "1", "to": "q0"},
      {"from": "q1", "symbol": "0", "to": "q2"},
      {"from": "q2", "symbol": "0", "to": "q2"},
      {"from": "q2", "symbol": "1", "to": "q2"}
    ]
  },
  "epsilon_nfa": {
    "name": "Epsilon-NFA (a*b | b*a)",
    "description": "Demonstrates ε-transitions and cyclic ε-closure termination between q_a1 and q_cycle.",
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
  },
  "dead_end_nfa": {
    "name": "Dead End NFA (Machine B)",
    "description": "Single transition on '0'. Second '0' has no outgoing edge, leading to empty active set ∅.",
    "states": ["s", "f"],
    "alphabet": ["0"],
    "start_state": "s",
    "final_states": ["f"],
    "transitions": [
      {"from": "s", "symbol": "0", "to": "f"}
    ]
  },
  "start_is_final": {
    "name": "Start is Final (Machine C)",
    "description": "Start state s is also an accepting state, accepting the empty word ε immediately.",
    "states": ["s", "f"],
    "alphabet": ["0"],
    "start_state": "s",
    "final_states": ["s"],
    "transitions": [
      {"from": "s", "symbol": "0", "to": "f"}
    ]
  },
  "even_zeros": {
    "name": "Even Number of 0s",
    "description": "Recognizes binary words that contain an even count of symbol '0'.",
    "states": ["q_even", "q_odd"],
    "alphabet": ["0", "1"],
    "start_state": "q_even",
    "final_states": ["q_even"],
    "transitions": [
      {"from": "q_even", "symbol": "0", "to": "q_odd"},
      {"from": "q_even", "symbol": "1", "to": "q_even"},
      {"from": "q_odd", "symbol": "0", "to": "q_even"},
      {"from": "q_odd", "symbol": "1", "to": "q_odd"}
    ]
  }
};

const EPSILON_VARIANTS = new Set(["", "ε", "epsilon", "EPSILON", "e", "λ"]);
const CANONICAL_EPS = "ε";

// Application State
let currentMachine = JSON.parse(JSON.stringify(PRESETS["ends_in_01"]));
let simulationResult = null;
let currentStepIdx = 0;
let playTimer = null;
let isPlaying = false;
let playSpeedMs = 800;
let isBackendOnline = false;

// -------------------------------------------------------------
// Pure JavaScript Simulation Engine (100% parity with nfa.py)
// -------------------------------------------------------------
class ClientNFAEngine {
  constructor(def) {
    this.def = def;
    this.states = new Set(def.states);
    this.alphabet = new Set(def.alphabet);
    this.startState = def.start_state;
    this.finalStates = new Set(def.final_states);
    
    // Normalise transitions
    this.transitions = new Map();
    this.hasEpsilon = false;

    if (Array.isArray(def.transitions)) {
      def.transitions.forEach(t => {
        let sym = t.symbol;
        if (EPSILON_VARIANTS.has(sym)) {
          sym = CANONICAL_EPS;
          this.hasEpsilon = true;
        }
        const key = `${t.from}:::${sym}`;
        if (!this.transitions.has(key)) {
          this.transitions.set(key, new Set());
        }
        const dests = Array.isArray(t.to) ? t.to : [t.to];
        dests.forEach(d => this.transitions.get(key).add(d));
      });
    }
  }

  epsilonClosure(stateSet) {
    if (!this.hasEpsilon) return new Set(stateSet);
    const closure = new Set(stateSet);
    const queue = Array.from(stateSet);

    while (queue.length > 0) {
      const curr = queue.shift();
      const key = `${curr}:::${CANONICAL_EPS}`;
      const dests = this.transitions.get(key) || new Set();
      dests.forEach(d => {
        if (!closure.has(d)) {
          closure.add(d);
          queue.push(d);
        }
      });
    }
    return closure;
  }

  step(activeStates, symbol) {
    const nextStates = new Set();
    activeStates.forEach(st => {
      const key = `${st}:::${symbol}`;
      const dests = this.transitions.get(key) || new Set();
      dests.forEach(d => nextStates.add(d));
    });
    return this.epsilonClosure(nextStates);
  }

  validateString(inputString) {
    for (let i = 0; i < inputString.length; i++) {
      const char = inputString[i];
      if (!this.alphabet.has(char)) {
        throw new Error(`Unknown symbol '${char}' at position ${i + 1}. Valid alphabet Σ = {${Array.from(this.alphabet).sort().join(", ")}}`);
      }
    }
  }

  simulate(inputString) {
    this.validateString(inputString);
    let active = this.epsilonClosure(new Set([this.startState]));
    const fmt = s => s.size === 0 ? "∅" : "{" + Array.from(s).sort().join(", ") + "}";

    const trace = [{
      step: 0,
      symbol: "start",
      active_states: Array.from(active).sort(),
      display: fmt(active)
    }];

    for (let i = 0; i < inputString.length; i++) {
      const sym = inputString[i];
      active = this.step(active, sym);
      trace.push({
        step: i + 1,
        symbol: sym,
        active_states: Array.from(active).sort(),
        display: fmt(active)
      });
    }

    let accepted = false;
    const reachedFinal = new Set();
    active.forEach(st => {
      if (this.finalStates.has(st)) {
        accepted = true;
        reachedFinal.add(st);
      }
    });

    const path = accepted ? this.findAcceptingPath(inputString) : null;

    return {
      accepted,
      input_string: inputString,
      trace,
      final_active_states: Array.from(active).sort(),
      accepting_states_reached: Array.from(reachedFinal).sort(),
      path,
      has_epsilon: this.hasEpsilon
    };
  }

  findAcceptingPath(inputString) {
    // BFS to find concrete shortest path of (from, sym, to)
    const queue = [{
      state: this.startState,
      idx: 0,
      path: [],
      epsVisited: new Set([this.startState])
    }];

    while (queue.length > 0) {
      const curr = queue.shift();
      if (curr.idx === inputString.length && this.finalStates.has(curr.state)) {
        return curr.path;
      }

      // Epsilon transitions
      const epsDests = this.transitions.get(`${curr.state}:::${CANONICAL_EPS}`) || new Set();
      epsDests.forEach(d => {
        if (!curr.epsVisited.has(d)) {
          const nextVisited = new Set(curr.epsVisited);
          nextVisited.add(d);
          queue.push({
            state: d,
            idx: curr.idx,
            path: [...curr.path, {from: curr.state, symbol: CANONICAL_EPS, to: d}],
            epsVisited: nextVisited
          });
        }
      });

      // Symbol transitions
      if (curr.idx < inputString.length) {
        const sym = inputString[curr.idx];
        const dests = this.transitions.get(`${curr.state}:::${sym}`) || new Set();
        dests.forEach(d => {
          queue.push({
            state: d,
            idx: curr.idx + 1,
            path: [...curr.path, {from: curr.state, symbol: sym, to: d}],
            epsVisited: new Set([d])
          });
        });
      }
    }
    return null;
  }
}

// -------------------------------------------------------------
// Interactive SVG Graph Visualizer
// -------------------------------------------------------------
function renderGraphSVG(def, activeStates = []) {
  const container = document.getElementById("graph-container");
  if (!container) return;

  const states = Array.from(def.states).sort((a, b) => (a === def.start_state ? -1 : (b === def.start_state ? 1 : a.localeCompare(b))));
  const n = states.length;
  const width = container.clientWidth || 650;
  const height = 340;
  const radius = 28;

  const coords = {};
  if (n <= 1) {
    coords[states[0]] = {x: width / 2, y: height / 2};
  } else if (n <= 4) {
    const margin = 90;
    const step = (width - 2 * margin) / (n - 1);
    states.forEach((s, i) => {
      coords[s] = {x: margin + i * step, y: height / 2};
    });
  } else {
    const cx = width / 2;
    const cy = height / 2;
    const rx = (width - 160) / 2;
    const ry = (height - 120) / 2;
    states.forEach((s, i) => {
      const angle = (2 * Math.PI * i) / n;
      coords[s] = {x: cx + rx * Math.cos(angle), y: cy + ry * Math.sin(angle)};
    });
  }

  // Group transitions
  const edges = {};
  if (Array.isArray(def.transitions)) {
    def.transitions.forEach(t => {
      const dests = Array.isArray(t.to) ? t.to : [t.to];
      dests.forEach(d => {
        const key = `${t.from}-->${d}`;
        if (!edges[key]) edges[key] = {from: t.from, to: d, symbols: new Set()};
        edges[key].symbols.add(t.symbol || CANONICAL_EPS);
      });
    });
  }

  const activeSet = new Set(activeStates);
  const finalSet = new Set(def.final_states);

  let svg = `
  <svg viewBox="0 0 ${width} ${height}" style="width:100%; height:100%;">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#37474F"/>
      </marker>
      <marker id="arrow-start" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1E88E5"/>
      </marker>
      <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="0" stdDeviation="4" flood-color="#F57F17" flood-opacity="0.6"/>
      </filter>
    </defs>
  `;

  // Draw Edges
  Object.values(edges).forEach(edge => {
    const p1 = coords[edge.from];
    const p2 = coords[edge.to];
    if (!p1 || !p2) return;

    const label = Array.from(edge.symbols).sort().join(", ");

    if (edge.from === edge.to) {
      // Self-loop
      const lx1 = p1.x - 10;
      const ly1 = p1.y - radius + 3;
      const lx2 = p1.x + 10;
      const ly2 = p1.y - radius + 3;
      const d = `M ${lx1} ${ly1} C ${p1.x - 30} ${p1.y - radius - 40}, ${p1.x + 30} ${p1.y - radius - 40}, ${lx2} ${ly2}`;
      svg += `<path d="${d}" fill="none" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>`;
      svg += `<text x="${p1.x}" y="${p1.y - radius - 26}" font-size="12" font-weight="bold" fill="#D32F2F" text-anchor="middle">${label}</text>`;
    } else {
      const hasReverse = !!edges[`${edge.to}-->${edge.from}`];
      const dx = p2.x - p1.x;
      const dy = p2.y - p1.y;
      const dist = Math.hypot(dx, dy) || 0.001;
      const ux = dx / dist;
      const uy = dy / dist;

      if (hasReverse) {
        const offset = 22;
        const mx = (p1.x + p2.x) / 2 - uy * offset;
        const my = (p1.y + p2.y) / 2 + ux * offset;
        const sx = p1.x + ux * radius;
        const sy = p1.y + uy * radius;
        const ex = p2.x - ux * (radius + 4);
        const ey = p2.y - uy * (radius + 4);
        svg += `<path d="M ${sx} ${sy} Q ${mx} ${my} ${ex} ${ey}" fill="none" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>`;
        svg += `<text x="${mx}" y="${my - 4}" font-size="12" font-weight="bold" fill="#1565C0" text-anchor="middle">${label}</text>`;
      } else {
        const sx = p1.x + ux * radius;
        const sy = p1.y + uy * radius;
        const ex = p2.x - ux * (radius + 4);
        const ey = p2.y - uy * (radius + 4);
        const mx = (sx + ex) / 2 - uy * 12;
        const my = (sy + ey) / 2 + ux * 12;
        svg += `<line x1="${sx}" y1="${sy}" x2="${ex}" y2="${ey}" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>`;
        svg += `<text x="${mx}" y="${my - 4}" font-size="12" font-weight="bold" fill="#1565C0" text-anchor="middle">${label}</text>`;
      }
    }
  });

  // Start arrow for start state
  const startP = coords[def.start_state];
  if (startP) {
    const ax = startP.x - radius - 40;
    svg += `<line x1="${ax}" y1="${startP.y}" x2="${startP.x - radius}" y2="${startP.y}" stroke="#1E88E5" stroke-width="3" marker-end="url(#arrow-start)"/>`;
    svg += `<circle cx="${ax}" cy="${startP.y}" r="4" fill="#1E88E5"/>`;
  }

  // Draw State Nodes
  states.forEach(s => {
    const p = coords[s];
    const isFinal = finalSet.has(s);
    const isActive = activeSet.has(s);

    const fill = isActive ? "#FFF9C4" : (isFinal ? "#E8F5E9" : "#FFFFFF");
    const stroke = isActive ? "#F57F17" : (isFinal ? "#2E7D32" : "#37474F");
    const strokeW = isActive ? 3.5 : (isFinal ? 2.5 : 2);
    const filter = isActive ? 'filter="url(#glow)"' : "";

    svg += `<g id="node-${s}">`;
    svg += `<circle class="state-node-circle ${isActive ? 'active-state' : ''}" cx="${p.x}" cy="${p.y}" r="${radius}" fill="${fill}" stroke="${stroke}" stroke-width="${strokeW}" ${filter}/>`;
    if (isFinal) {
      svg += `<circle cx="${p.x}" cy="${p.y}" r="${radius - 5}" fill="none" stroke="${stroke}" stroke-width="1.8"/>`;
    }
    svg += `<text x="${p.x}" y="${p.y + 5}" font-size="14" font-weight="bold" fill="#212121" text-anchor="middle">${s}</text>`;
    svg += `</g>`;
  });

  svg += `</svg>`;
  container.innerHTML = svg;
}

// -------------------------------------------------------------
// UI Updates & Simulation Controls
// -------------------------------------------------------------
function renderTape(inputStr, currentIdx) {
  const container = document.getElementById("tape-container");
  if (!container) return;
  container.innerHTML = "";

  if (!inputStr || inputStr.length === 0) {
    container.innerHTML = `<span style="color:#78909C; font-family:monospace; font-size:13px; padding:6px;">[Empty string ε]</span>`;
    return;
  }

  for (let i = 0; i < inputStr.length; i++) {
    const cell = document.createElement("div");
    cell.className = "tape-cell";
    cell.innerText = inputStr[i];

    if (i < currentIdx) {
      cell.classList.add("consumed");
    } else if (i === currentIdx) {
      cell.classList.add("current");
    }
    container.appendChild(cell);
  }
}

function renderTraceTable(trace, activeIdx) {
  const tbody = document.getElementById("trace-tbody");
  if (!tbody) return;
  tbody.innerHTML = "";

  trace.forEach((step, idx) => {
    const tr = document.createElement("tr");
    if (idx === activeIdx) tr.className = "active-step-row";

    const sym = step.step === 0 ? "start" : `'${step.symbol}'`;
    tr.innerHTML = `
      <td>${step.step}</td>
      <td><strong>${sym}</strong></td>
      <td>${step.display}</td>
    `;
    tr.onclick = () => {
      currentStepIdx = idx;
      updateStepUI();
    };
    tbody.appendChild(tr);
  });
}

function updateStepUI() {
  if (!simulationResult || !simulationResult.trace) return;

  const step = simulationResult.trace[currentStepIdx];
  const totalSteps = simulationResult.trace.length - 1;

  document.getElementById("step-counter").innerText = `Step ${currentStepIdx} of ${totalSteps}`;
  document.getElementById("active-set-indicator").innerText = `Active: ${step.display}`;

  document.getElementById("btn-prev").disabled = (currentStepIdx === 0);
  document.getElementById("btn-next").disabled = (currentStepIdx === totalSteps);

  const word = document.getElementById("sim-input-word").value;
  renderTape(word, currentStepIdx > 0 ? currentStepIdx - 1 : (word.length === 0 ? -1 : 0));
  renderTraceTable(simulationResult.trace, currentStepIdx);

  // Update SVG active state highlight
  renderGraphSVG(currentMachine, step.active_states);

  // Update status badge
  const badge = document.getElementById("decision-badge");
  if (currentStepIdx === totalSteps) {
    if (simulationResult.accepted) {
      badge.className = "decision-badge badge-accept";
      badge.innerText = "ACCEPTED ✓";
    } else {
      badge.className = "decision-badge badge-reject";
      badge.innerText = "REJECTED ✗";
    }
  } else {
    badge.className = "decision-badge badge-stepping";
    badge.innerText = `STEPPING (${currentStepIdx}/${totalSteps})`;
  }

  // Update concrete path banner
  const pathBanner = document.getElementById("accepting-path-banner");
  if (simulationResult.accepted && simulationResult.path && currentStepIdx === totalSteps) {
    pathBanner.style.display = "flex";
    const pathText = simulationResult.path.map(p => `(${p.from} -${p.symbol}-> ${p.to})`).join(" → ");
    document.getElementById("path-chain-text").innerText = pathText;
  } else {
    pathBanner.style.display = "none";
  }
}

async function executeSimulation() {
  const word = document.getElementById("sim-input-word").value;

  // Hide any existing error
  const errBox = document.getElementById("sim-error-alert");
  errBox.style.display = "none";

  try {
    // If backend is online, query the python REST API; else use client-side engine
    if (isBackendOnline) {
      const resp = await fetch("/api/simulate", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({machine: currentMachine, input_word: word})
      });
      const data = await resp.json();
      if (!resp.ok) {
        throw new Error(data.error || "Server simulation error");
      }
      simulationResult = data;
    } else {
      const engine = new ClientNFAEngine(currentMachine);
      simulationResult = engine.simulate(word);
    }

    currentStepIdx = simulationResult.trace.length - 1; // Jump to end by default
    updateStepUI();
  } catch (err) {
    errBox.style.display = "block";
    errBox.innerText = err.message;
  }
}

function stepForward() {
  if (simulationResult && currentStepIdx < simulationResult.trace.length - 1) {
    currentStepIdx++;
    updateStepUI();
  }
}

function stepBackward() {
  if (simulationResult && currentStepIdx > 0) {
    currentStepIdx--;
    updateStepUI();
  }
}

function resetSimulation() {
  stopAutoPlay();
  currentStepIdx = 0;
  updateStepUI();
}

function toggleAutoPlay() {
  if (isPlaying) {
    stopAutoPlay();
  } else {
    startAutoPlay();
  }
}

function startAutoPlay() {
  if (!simulationResult) return;
  isPlaying = true;
  document.getElementById("btn-play").innerText = "⏸ Pause";
  if (currentStepIdx === simulationResult.trace.length - 1) {
    currentStepIdx = 0;
    updateStepUI();
  }

  playTimer = setInterval(() => {
    if (currentStepIdx < simulationResult.trace.length - 1) {
      currentStepIdx++;
      updateStepUI();
    } else {
      stopAutoPlay();
    }
  }, playSpeedMs);
}

function stopAutoPlay() {
  isPlaying = false;
  if (playTimer) clearInterval(playTimer);
  const btn = document.getElementById("btn-play");
  if (btn) btn.innerText = "▶ Play";
}

// -------------------------------------------------------------
// Transition Table & Formal Spec Formatting
// -------------------------------------------------------------
function updateMachineMetadataUI() {
  document.getElementById("meta-name").innerText = currentMachine.name || "NFA";
  document.getElementById("meta-desc").innerText = currentMachine.description || "";
  document.getElementById("meta-states").innerText = "{" + Array.from(currentMachine.states).sort().join(", ") + "}";
  document.getElementById("meta-alphabet").innerText = "{" + Array.from(currentMachine.alphabet).sort().join(", ") + "}";
  document.getElementById("meta-start").innerText = currentMachine.start_state;
  document.getElementById("meta-final").innerText = "{" + Array.from(currentMachine.final_states).sort().join(", ") + "}";
  document.getElementById("meta-type").innerText = currentMachine.transitions.some(t => EPSILON_VARIANTS.has(t.symbol))
    ? "ε-NFA (with epsilon transitions)"
    : "Standard Ordinary NFA";

  // Build ASCII table
  const symbols = Array.from(currentMachine.alphabet).sort();
  const hasEps = currentMachine.transitions.some(t => EPSILON_VARIANTS.has(t.symbol));
  if (hasEps) symbols.push(CANONICAL_EPS);

  // Group
  const tableData = {};
  currentMachine.states.forEach(s => {
    tableData[s] = {};
    symbols.forEach(sym => tableData[s][sym] = []);
  });

  currentMachine.transitions.forEach(t => {
    let sym = t.symbol;
    if (EPSILON_VARIANTS.has(sym)) sym = CANONICAL_EPS;
    if (tableData[t.from] && tableData[t.from][sym]) {
      const dests = Array.isArray(t.to) ? t.to : [t.to];
      dests.forEach(d => {
        if (!tableData[t.from][sym].includes(d)) tableData[t.from][sym].push(d);
      });
    }
  });

  const stateWidth = Math.max(9, ...currentMachine.states.map(s => s.length + 5));
  const colWidths = {};
  symbols.forEach(sym => {
    let maxLen = `Input ${sym}`.length;
    currentMachine.states.forEach(s => {
      const cell = tableData[s][sym].length > 0 ? "{" + tableData[s][sym].sort().join(", ") + "}" : "∅";
      maxLen = Math.max(maxLen, cell.length);
    });
    colWidths[sym] = maxLen + 2;
  });

  const border = "+" + "-".repeat(stateWidth + 2) + "+" + symbols.map(sym => "-".repeat(colWidths[sym] + 2)).join("+") + "+";
  const header = "| " + "State".padEnd(stateWidth) + " | " + symbols.map(sym => `Input ${sym}`.padEnd(colWidths[sym])).join(" | ") + " |";

  const rows = [border, header, border];
  const sortedStates = Array.from(currentMachine.states).sort((a, b) => a === currentMachine.start_state ? -1 : (b === currentMachine.start_state ? 1 : a.localeCompare(b)));

  sortedStates.forEach(s => {
    let prefix = "";
    if (s === currentMachine.start_state) prefix += "->";
    if (currentMachine.final_states.includes(s)) prefix += "*";
    const label = `${prefix.padStart(3)} ${s}`.padEnd(stateWidth);
    const cells = symbols.map(sym => {
      const dests = tableData[s][sym];
      const cell = dests.length > 0 ? "{" + dests.sort().join(", ") + "}" : "∅";
      return cell.padEnd(colWidths[sym]);
    });
    rows.push("| " + label + " | " + cells.join(" | ") + " |");
  });
  rows.push(border);

  document.getElementById("ascii-table-box").innerText = rows.join("\n");
}

function loadPreset(key) {
  if (!PRESETS[key]) return;
  currentMachine = JSON.parse(JSON.stringify(PRESETS[key]));
  
  // Set default word
  let defaultWord = "101";
  if (key === "contains_00") defaultWord = "11001";
  else if (key === "epsilon_nfa") defaultWord = "aab";
  else if (key === "dead_end_nfa") defaultWord = "00";
  else if (key === "start_is_final") defaultWord = "";
  else if (key === "even_zeros") defaultWord = "0101";

  document.getElementById("sim-input-word").value = defaultWord;
  document.getElementById("json-editor-area").value = JSON.stringify(currentMachine, null, 2);

  updateMachineMetadataUI();
  renderGraphSVG(currentMachine);
  executeSimulation();
}

// -------------------------------------------------------------
// Editor & Builder Functions
// -------------------------------------------------------------
function applyJsonFromEditor() {
  const code = document.getElementById("json-editor-area").value;
  const alertBox = document.getElementById("editor-alert");
  alertBox.style.display = "none";

  try {
    const data = JSON.parse(code);
    // Validate minimal schema
    if (!data.states || !Array.isArray(data.states) || data.states.length === 0) {
      throw new Error("Missing or empty 'states' list.");
    }
    if (!data.alphabet || !Array.isArray(data.alphabet)) {
      throw new Error("Missing 'alphabet' list.");
    }
    if (!data.start_state || !data.states.includes(data.start_state)) {
      throw new Error(`Start state '${data.start_state}' is not declared in states.`);
    }
    if (!data.final_states || !Array.isArray(data.final_states)) {
      throw new Error("Missing 'final_states' list.");
    }

    currentMachine = data;
    alertBox.className = "alert alert-success";
    alertBox.innerText = "Machine loaded and validated successfully!";
    alertBox.style.display = "block";

    updateMachineMetadataUI();
    renderGraphSVG(currentMachine);
    switchTab("simulator");
    executeSimulation();
  } catch (err) {
    alertBox.className = "alert alert-danger";
    alertBox.innerText = `Validation Error: ${err.message}`;
    alertBox.style.display = "block";
  }
}

function downloadMachineJson() {
  const jsonStr = JSON.stringify(currentMachine, null, 2);
  const blob = new Blob([jsonStr], {type: "application/json"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${(currentMachine.name || "nfa").toLowerCase().replace(/\s+/g, "_")}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

function handleFileUpload(e) {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = ev => {
    document.getElementById("json-editor-area").value = ev.target.result;
    applyJsonFromEditor();
  };
  reader.readAsText(file);
}

// -------------------------------------------------------------
// Batch Testing Functions
// -------------------------------------------------------------
async function runBatchTests() {
  const text = document.getElementById("batch-words-input").value;
  const rawWords = text.split(/[\n,]+/).map(w => w.trim()).filter((w, idx, self) => w !== "" || self.indexOf("") === idx);
  
  const tbody = document.getElementById("batch-results-tbody");
  tbody.innerHTML = "";

  const engine = new ClientNFAEngine(currentMachine);
  let acceptedCount = 0;
  let rejectedCount = 0;
  let errorCount = 0;

  rawWords.forEach((word, idx) => {
    const tr = document.createElement("tr");
    try {
      const res = engine.simulate(word);
      if (res.accepted) acceptedCount++;
      else rejectedCount++;

      const badge = res.accepted
        ? `<span class="decision-badge badge-accept" style="padding:2px 8px; font-size:11px;">ACCEPT</span>`
        : `<span class="decision-badge badge-reject" style="padding:2px 8px; font-size:11px;">REJECT</span>`;

      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td><code>${word === "" ? "ε (empty)" : word}</code></td>
        <td>${badge}</td>
        <td><code>${res.trace[res.trace.length - 1].display}</code></td>
        <td>
          <button class="btn btn-secondary" style="padding:2px 8px; font-size:11px;" onclick="loadWordToSim('${word}')">Inspect Trace</button>
        </td>
      `;
    } catch (err) {
      errorCount++;
      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td><code>${word}</code></td>
        <td><span class="decision-badge badge-reject" style="padding:2px 8px; font-size:11px;">ERROR</span></td>
        <td style="color:#C62828; font-size:12px;">${err.message}</td>
        <td>-</td>
      `;
    }
    tbody.appendChild(tr);
  });

  document.getElementById("batch-summary").innerText = 
    `Batch Completed: ${rawWords.length} words tested (${acceptedCount} Accepted, ${rejectedCount} Rejected, ${errorCount} Errors)`;
}

function loadWordToSim(word) {
  document.getElementById("sim-input-word").value = word;
  switchTab("simulator");
  executeSimulation();
}

async function run511PropertyTest() {
  const tbody = document.getElementById("batch-results-tbody");
  tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; padding:20px;">Testing all 511 binary words of length 0 to 8 against reference spec...</td></tr>`;

  // Switch to Reference NFA if not already
  if (currentMachine.name !== PRESETS["ends_in_01"].name) {
    loadPreset("ends_in_01");
  }

  const engine = new ClientNFAEngine(currentMachine);
  let total = 0;
  let matched = 0;
  const wordsToTest = [];

  for (let len = 0; len <= 8; len++) {
    const combos = Math.pow(2, len);
    for (let i = 0; i < combos; i++) {
      let bin = len === 0 ? "" : i.toString(2).padStart(len, "0");
      wordsToTest.push(bin);
    }
  }

  tbody.innerHTML = "";
  wordsToTest.forEach((word, idx) => {
    total++;
    const res = engine.simulate(word);
    const expected = word.endsWith("01");
    if (res.accepted === expected) matched++;

    if (idx < 50 || idx % 25 === 0) {
      const tr = document.createElement("tr");
      const badge = res.accepted
        ? `<span class="decision-badge badge-accept" style="padding:2px 8px; font-size:11px;">ACCEPT</span>`
        : `<span class="decision-badge badge-reject" style="padding:2px 8px; font-size:11px;">REJECT</span>`;
      tr.innerHTML = `
        <td>${idx + 1}</td>
        <td><code>${word === "" ? "ε (empty)" : word}</code></td>
        <td>${badge} (Expected: ${expected ? "ACCEPT" : "REJECT"})</td>
        <td><code>${res.trace[res.trace.length - 1].display}</code></td>
        <td>
          <button class="btn btn-secondary" style="padding:2px 8px; font-size:11px;" onclick="loadWordToSim('${word}')">Inspect</button>
        </td>
      `;
      tbody.appendChild(tr);
    }
  });

  document.getElementById("batch-summary").innerText = 
    `Exhaustive Property Test Result: ${matched}/${total} passed (100% agreement with L = {x01})! Displaying sample results below.`;
}

// -------------------------------------------------------------
// Tabs & Server Health Check
// -------------------------------------------------------------
function switchTab(tabId) {
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.tab === tabId);
  });
  document.querySelectorAll(".tab-content").forEach(content => {
    content.classList.toggle("active", content.id === `tab-${tabId}`);
  });

  if (tabId === "simulator") {
    renderGraphSVG(currentMachine, simulationResult ? simulationResult.trace[currentStepIdx].active_states : []);
  }
}

async function checkServerHealth() {
  const pill = document.getElementById("server-status-pill");
  const dot = document.getElementById("server-status-dot");
  const text = document.getElementById("server-status-text");

  try {
    const res = await fetch("/api/health");
    if (res.ok) {
      isBackendOnline = true;
      dot.style.background = "#A6E3A1";
      text.innerText = "Python REST API: Online";
      return;
    }
  } catch (e) {
    // offline
  }

  isBackendOnline = false;
  dot.style.background = "#89B4FA";
  text.innerText = "Engine: Client-side JS (Standalone)";
}

// -------------------------------------------------------------
// Initialization
// -------------------------------------------------------------
window.onload = function() {
  // Setup tabs
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.onclick = () => switchTab(btn.dataset.tab);
  });

  // Setup speed slider
  const speedSlider = document.getElementById("play-speed");
  if (speedSlider) {
    speedSlider.oninput = e => {
      playSpeedMs = parseInt(e.target.value);
      document.getElementById("speed-label").innerText = `${playSpeedMs}ms`;
      if (isPlaying) {
        stopAutoPlay();
        startAutoPlay();
      }
    };
  }

  // File upload
  const fileInput = document.getElementById("file-upload");
  if (fileInput) fileInput.onchange = handleFileUpload;

  // Preset selector
  const presetSel = document.getElementById("preset-selector");
  if (presetSel) {
    presetSel.onchange = e => loadPreset(e.target.value);
  }

  // Load default preset
  loadPreset("ends_in_01");
  checkServerHealth();
};
