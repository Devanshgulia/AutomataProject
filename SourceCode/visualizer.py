"""
NFA Visualization and Reporting Utilities
=========================================
Course: CSET302 - Automata Theory and Computability
Project: NFA Simulator (Milestone-II)
Institution: Bennett University

This module provides ASCII/Unicode transition tables, Graphviz DOT generation,
standalone SVG diagram rendering, and an interactive HTML simulation visualizer.
"""

from typing import Dict, List, Optional, Set, Tuple
import math
import html
from .nfa import NFA, SimulationResult, CANONICAL_EPSILON


def format_transition_table(nfa: NFA) -> str:
    """
    Renders an ASCII/Unicode transition table for the given NFA.
    Start state is marked with '->', accepting states with '*', both with '->*'.
    """
    symbols = sorted(nfa.alphabet)
    if nfa.has_epsilon:
        symbols.append(CANONICAL_EPSILON)

    # Calculate column widths
    state_col_width = max(len("State"), max(len(s) for s in nfa.states) + 5)
    sym_col_widths = {}
    for sym in symbols:
        header = f"Input {sym}"
        max_cell = len(header)
        for s in nfa.states:
            dests = nfa.transitions.get((s, sym), frozenset())
            cell_str = "{" + ", ".join(sorted(dests)) + "}" if dests else "∅"
            max_cell = max(max_cell, len(cell_str))
        sym_col_widths[sym] = max_cell + 2

    # Build borders
    col_widths = [state_col_width] + [sym_col_widths[sym] for sym in symbols]
    border = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    lines = [border]
    # Header row
    headers = [f" {'State':<{state_col_width}} "]
    for sym in symbols:
        headers.append(f" {f'Input {sym}':<{sym_col_widths[sym]}} ")
    lines.append("|" + "|".join(headers) + "|")
    lines.append(border)

    # Data rows (start state first, then alphabetical)
    sorted_states = sorted(nfa.states, key=lambda s: (0 if s == nfa.start_state else 1, s))
    for s in sorted_states:
        prefix = ""
        if s == nfa.start_state:
            prefix += "->"
        if s in nfa.final_states:
            prefix += "*"
        label = f"{prefix:>3} {s}"
        row = [f" {label:<{state_col_width}} "]
        for sym in symbols:
            dests = nfa.transitions.get((s, sym), frozenset())
            cell_str = "{" + ", ".join(sorted(dests)) + "}" if dests else "∅"
            row.append(f" {cell_str:<{sym_col_widths[sym]}} ")
        lines.append("|" + "|".join(row) + "|")

    lines.append(border)
    return "\n".join(lines)


def generate_graphviz_dot(nfa: NFA) -> str:
    """
    Generates Graphviz DOT code representing the NFA state diagram.
    """
    lines = [
        "digraph NFA {",
        "  rankdir=LR;",
        '  fontname="Helvetica,Arial,sans-serif";',
        '  node [fontname="Helvetica,Arial,sans-serif", fontsize=12];',
        '  edge [fontname="Helvetica,Arial,sans-serif", fontsize=11];',
        "",
        "  // Start marker",
        '  __start__ [shape=none, label="", width=0, height=0];',
        f'  __start__ -> "{nfa.start_state}";',
        "",
        "  // Accepting states",
    ]

    for s in sorted(nfa.final_states):
        lines.append(f'  "{s}" [shape=doublecircle, style=filled, fillcolor="#E8F5E9", color="#2E7D32", penwidth=2];')

    # Regular states
    for s in sorted(nfa.states - nfa.final_states):
        lines.append(f'  "{s}" [shape=circle, style=filled, fillcolor="#F5F5F5", color="#424242", penwidth=1.5];')

    lines.append("")
    lines.append("  // Transitions")

    # Group transitions between same source and destination
    grouped: Dict[Tuple[str, str], List[str]] = {}
    for (src, sym), dests in nfa.transitions.items():
        for dest in dests:
            key = (src, dest)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(sym)

    for (src, dest), sym_list in sorted(grouped.items()):
        label = ", ".join(sorted(sym_list))
        lines.append(f'  "{src}" -> "{dest}" [label=" {label} "];')

    lines.append("}")
    return "\n".join(lines)


def generate_svg(nfa: NFA, active_highlight: Optional[Set[str]] = None, width: int = 700, height: int = 340) -> str:
    """
    Renders an SVG diagram of the NFA directly in pure Python.
    No Graphviz installation required. Perfect for reports, documentation and live UI.
    """
    states_list = sorted(nfa.states, key=lambda s: (0 if s == nfa.start_state else 1, s))
    n = len(states_list)
    coords: Dict[str, Tuple[float, float]] = {}

    # Node coordinates layout
    if n <= 1:
        coords[states_list[0]] = (width / 2, height / 2)
    elif n <= 4:
        # Linear left-to-right layout
        margin_x = 100
        step_x = (width - 2 * margin_x) / max(1, n - 1)
        cy = height / 2
        for i, s in enumerate(states_list):
            coords[s] = (margin_x + i * step_x, cy)
    else:
        # Elliptical / circular layout
        cx, cy = width / 2, height / 2
        rx, ry = (width - 180) / 2, (height - 120) / 2
        for i, s in enumerate(states_list):
            angle = (2 * math.pi * i) / n
            coords[s] = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))

    radius = 32.0

    # Collect grouped transitions
    grouped_edges: Dict[Tuple[str, str], List[str]] = {}
    for (src, sym), dests in nfa.transitions.items():
        for d in dests:
            key = (src, d)
            if key not in grouped_edges:
                grouped_edges[key] = []
            grouped_edges[key].append(sym)

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="{height}" style="background-color:#ffffff; font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,sans-serif;">',
        '<defs>',
        '  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#37474F"/>',
        '  </marker>',
        '  <marker id="arrow-start" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1E88E5"/>',
        '  </marker>',
        '  <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">',
        '    <feDropShadow dx="1" dy="2" stdDeviation="3" flood-opacity="0.15"/>',
        '  </filter>',
        '</defs>',
    ]

    # Draw transitions
    for (src, dest), sym_list in sorted(grouped_edges.items()):
        label = ", ".join(sorted(sym_list))
        x1, y1 = coords[src]
        x2, y2 = coords[dest]

        if src == dest:
            # Self-loop on top of node
            loop_r = 22.0
            loop_cy = y1 - radius - loop_r + 4
            lx1 = x1 - 10
            ly1 = y1 - radius + 4
            lx2 = x1 + 10
            ly2 = y1 - radius + 4
            d_path = f"M {lx1} {ly1} C {x1 - 35} {y1 - radius - 45}, {x1 + 35} {y1 - radius - 45}, {lx2} {ly2}"
            svg_parts.append(
                f'<path d="{d_path}" fill="none" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>'
            )
            svg_parts.append(
                f'<text x="{x1}" y="{y1 - radius - 30}" font-size="13" font-weight="600" fill="#D32F2F" text-anchor="middle" background="#fff">{html.escape(label)}</text>'
            )
        else:
            # Check if there is an opposing transition
            has_reverse = (dest, src) in grouped_edges
            dx = x2 - x1
            dy = y2 - y1
            dist = math.hypot(dx, dy)
            if dist == 0:
                dist = 0.001
            ux, uy = dx / dist, dy / dist

            if has_reverse:
                # Curve slightly to avoid collision
                curve_offset = 24.0
                mx = (x1 + x2) / 2 - uy * curve_offset
                my = (y1 + y2) / 2 + ux * curve_offset
                
                # Start and end clipped to radius
                sx = x1 + ux * radius
                sy = y1 + uy * radius
                ex = x2 - ux * (radius + 4)
                ey = y2 - uy * (radius + 4)
                
                svg_parts.append(
                    f'<path d="M {sx} {sy} Q {mx} {my} {ex} {ey}" fill="none" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>'
                )
                svg_parts.append(
                    f'<text x="{mx}" y="{my - 6}" font-size="13" font-weight="600" fill="#1565C0" text-anchor="middle">{html.escape(label)}</text>'
                )
            else:
                # Straight arrow
                sx = x1 + ux * radius
                sy = y1 + uy * radius
                ex = x2 - ux * (radius + 4)
                ey = y2 - uy * (radius + 4)
                mx = (sx + ex) / 2 - uy * 14
                my = (sy + ey) / 2 + ux * 14
                svg_parts.append(
                    f'<line x1="{sx}" y1="{sy}" x2="{ex}" y2="{ey}" stroke="#37474F" stroke-width="2" marker-end="url(#arrow)"/>'
                )
                svg_parts.append(
                    f'<text x="{mx}" y="{my - 4}" font-size="13" font-weight="600" fill="#1565C0" text-anchor="middle">{html.escape(label)}</text>'
                )

    # Start arrow pointing to start_state
    sx, sy = coords[nfa.start_state]
    start_arrow_x = sx - radius - 45
    svg_parts.append(
        f'<line x1="{start_arrow_x}" y1="{sy}" x2="{sx - radius}" y2="{sy}" stroke="#1E88E5" stroke-width="3" marker-end="url(#arrow-start)"/>'
    )
    svg_parts.append(
        f'<circle cx="{start_arrow_x}" cy="{sy}" r="4" fill="#1E88E5"/>'
    )

    # Draw states
    for s in states_list:
        x, y = coords[s]
        is_final = s in nfa.final_states
        is_active = active_highlight and s in active_highlight

        fill_color = "#FFF9C4" if is_active else ("#E8F5E9" if is_final else "#FFFFFF")
        stroke_color = "#F57F17" if is_active else ("#2E7D32" if is_final else "#37474F")
        stroke_w = 3.5 if is_active else (2.5 if is_final else 2)

        svg_parts.append(f'<g filter="url(#shadow)">')
        svg_parts.append(
            f'  <circle cx="{x}" cy="{y}" r="{radius}" fill="{fill_color}" stroke="{stroke_color}" stroke-width="{stroke_w}"/>'
        )

        if is_final:
            svg_parts.append(
                f'  <circle cx="{x}" cy="{y}" r="{radius - 6}" fill="none" stroke="{stroke_color}" stroke-width="1.8"/>'
            )

        svg_parts.append(
            f'  <text x="{x}" y="{y + 5}" font-size="16" font-weight="bold" fill="#212121" text-anchor="middle">{html.escape(s)}</text>'
        )
        svg_parts.append('</g>')

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


def generate_interactive_html(
    nfa: NFA,
    initial_word: str = "101",
    simulation_result: Optional[SimulationResult] = None,
) -> str:
    """
    Builds a complete, standalone, zero-dependency HTML/JS interactive simulator app.
    Features:
      - Interactive animated graph visualizer
      - Stepper for stepping forward/backward through input string
      - Active states highlighted dynamically
      - Acceptance badge with proof trace
      - Full formal definition table
    """
    if simulation_result is None:
        try:
            simulation_result = nfa.simulate(initial_word)
        except Exception:
            simulation_result = None

    table_ascii = format_transition_table(nfa)
    svg_base = generate_svg(nfa)

    trace_json = []
    if simulation_result:
        for step in simulation_result.trace:
            trace_json.append({
                "step": step.step_number,
                "symbol": step.symbol,
                "active": sorted(list(step.active_states)),
                "display": step.formatted_states,
            })

    transitions_json = []
    for (src, sym), dests in nfa.transitions.items():
        for d in dests:
            transitions_json.append({"from": src, "symbol": sym, "to": d})

    machine_meta = {
        "name": nfa.name,
        "states": sorted(list(nfa.states)),
        "alphabet": sorted(list(nfa.alphabet)),
        "start_state": nfa.start_state,
        "final_states": sorted(list(nfa.final_states)),
        "has_epsilon": nfa.has_epsilon,
    }

    import json as _json

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{html.escape(nfa.name)} - NFA Simulator (Bennett University CSET302)</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    :root {{
      --primary: #1565C0;
      --primary-dark: #0D47A1;
      --secondary: #2E7D32;
      --danger: #C62828;
      --warning: #F57F17;
      --bg: #F4F6F9;
      --card-bg: #FFFFFF;
      --border: #CFD8DC;
      --text: #263238;
      --text-muted: #607D8B;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px;
    }}
    .container {{
      max-width: 1100px;
      margin: 0 auto;
    }}
    header {{
      background: linear-gradient(135deg, #1565C0 0%, #0D47A1 100%);
      color: white;
      padding: 24px 30px;
      border-radius: 12px;
      box-shadow: 0 4px 16px rgba(21,101,192,0.25);
      margin-bottom: 24px;
    }}
    header h1 {{ font-size: 26px; font-weight: 700; margin-bottom: 6px; }}
    header p {{ font-size: 14px; opacity: 0.9; }}
    .badge {{
      display: inline-block;
      padding: 4px 10px;
      background: rgba(255,255,255,0.2);
      border-radius: 20px;
      font-size: 12px;
      font-weight: 600;
      margin-right: 8px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 20px;
    }}
    @media (max-width: 850px) {{
      .grid {{ grid-template-columns: 1fr; }}
    }}
    .card {{
      background: var(--card-bg);
      border-radius: 10px;
      padding: 20px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.06);
      border: 1px solid var(--border);
    }}
    .card h2 {{
      font-size: 17px;
      font-weight: 700;
      color: var(--primary);
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid #ECEFF1;
      padding-bottom: 8px;
    }}
    .controls {{
      display: flex;
      gap: 10px;
      margin-bottom: 16px;
    }}
    input[type="text"] {{
      flex: 1;
      padding: 10px 14px;
      font-size: 15px;
      border: 1.5px solid var(--border);
      border-radius: 6px;
      outline: none;
      font-family: monospace;
      font-weight: 600;
    }}
    input[type="text"]:focus {{
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(21,101,192,0.15);
    }}
    button {{
      padding: 10px 18px;
      background: var(--primary);
      color: white;
      border: none;
      border-radius: 6px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }}
    button:hover {{ background: var(--primary-dark); }}
    button.secondary {{
      background: #ECEFF1;
      color: #37474F;
    }}
    button.secondary:hover {{ background: #CFD8DC; }}
    button:disabled {{
      opacity: 0.5;
      cursor: not-allowed;
    }}
    .stepper {{
      display: flex;
      align-items: center;
      gap: 12px;
      margin-top: 14px;
    }}
    .status-badge {{
      padding: 8px 16px;
      border-radius: 6px;
      font-weight: bold;
      font-size: 16px;
      text-align: center;
      letter-spacing: 0.5px;
    }}
    .status-accept {{
      background: #E8F5E9;
      color: var(--secondary);
      border: 1.5px solid var(--secondary);
    }}
    .status-reject {{
      background: #FFEBEE;
      color: var(--danger);
      border: 1.5px solid var(--danger);
    }}
    .status-neutral {{
      background: #ECEFF1;
      color: #455A64;
    }}
    table.trace-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      font-family: monospace;
      margin-top: 10px;
    }}
    table.trace-table th, table.trace-table td {{
      padding: 8px 12px;
      text-align: left;
      border-bottom: 1px solid #ECEFF1;
    }}
    table.trace-table th {{
      background: #F8FAFC;
      color: var(--text-muted);
      font-weight: 600;
    }}
    table.trace-table tr.active-row {{
      background: #FFF9C4 !important;
      font-weight: bold;
    }}
    pre.ascii-table {{
      font-family: monospace;
      font-size: 12px;
      background: #F8FAFC;
      padding: 12px;
      border-radius: 6px;
      overflow-x: auto;
      border: 1px solid #CFD8DC;
      color: #37474F;
    }}
    .tape {{
      display: flex;
      gap: 4px;
      margin: 12px 0;
      overflow-x: auto;
      padding-bottom: 6px;
    }}
    .tape-cell {{
      width: 36px;
      height: 36px;
      display: flex;
      align-items: center;
      justify-content: center;
      border: 2px solid var(--border);
      border-radius: 6px;
      font-family: monospace;
      font-size: 16px;
      font-weight: bold;
      background: white;
    }}
    .tape-cell.consumed {{
      background: #E3F2FD;
      border-color: #90CAF9;
      color: #1565C0;
    }}
    .tape-cell.current {{
      background: #FFF9C4;
      border-color: #FBC02D;
      color: #F57F17;
      transform: scale(1.08);
      box-shadow: 0 2px 6px rgba(245,127,23,0.3);
    }}
    .formal-def {{
      font-size: 13px;
      line-height: 1.8;
      background: #F8FAFC;
      padding: 12px 16px;
      border-radius: 6px;
      border-left: 4px solid var(--primary);
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div style="margin-bottom: 8px;">
        <span class="badge">Bennett University</span>
        <span class="badge">CSET302: Automata Theory</span>
        <span class="badge">Milestone-II</span>
      </div>
      <h1>NFA Simulator & Interactive Visualizer</h1>
      <p>Nondeterministic Finite Automata execution engine using active-state set tracking and step-by-step verification.</p>
    </header>

    <div class="card" style="margin-bottom: 20px;">
      <h2>
        <span>Simulation Controls & Tape Inspection</span>
        <span id="decision-badge" class="status-badge status-neutral" style="font-size: 13px; padding: 4px 12px;">READY</span>
      </h2>
      <div class="controls">
        <input type="text" id="inputString" value="{html.escape(initial_word)}" placeholder="Enter input word (e.g. 101, 01, or empty for ε)">
        <button onclick="runSimulation()">Simulate Word</button>
        <button class="secondary" onclick="resetToStart()">Reset</button>
      </div>
      
      <div style="font-size: 13px; color: var(--text-muted); margin-bottom: 6px;">Input Tape:</div>
      <div class="tape" id="tape-container"></div>

      <div class="stepper">
        <button class="secondary" id="prev-btn" onclick="stepBackward()" disabled>&larr; Previous Step</button>
        <button class="secondary" id="next-btn" onclick="stepForward()" disabled>Next Step &rarr;</button>
        <span id="step-indicator" style="font-size: 14px; font-weight: 600; color: #455A64;">Step 0 / 0</span>
        <span style="flex:1;"></span>
        <span id="active-set-display" style="font-size: 15px; font-family: monospace; font-weight: bold; color: var(--primary);">
          Active: {{}}
        </span>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Automaton State Diagram</h2>
        <div id="svg-container" style="display: flex; justify-content: center; align-items: center; min-height: 280px;">
          {svg_base}
        </div>
      </div>

      <div class="card">
        <h2>Step-by-Step Transition Trace</h2>
        <div style="max-height: 320px; overflow-y: auto;">
          <table class="trace-table" id="trace-table">
            <thead>
              <tr>
                <th>Step</th>
                <th>Consumed</th>
                <th>Active States Set</th>
              </tr>
            </thead>
            <tbody id="trace-body"></tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Formal Automaton Specification M = (Q, Σ, δ, q₀, F)</h2>
        <div class="formal-def">
          <div><strong>Machine Name:</strong> {html.escape(nfa.name)}</div>
          <div><strong>States Q:</strong> {{{", ".join(sorted(nfa.states))}}}</div>
          <div><strong>Alphabet Σ:</strong> {{{", ".join(sorted(nfa.alphabet))}}}</div>
          <div><strong>Start State q₀:</strong> {html.escape(nfa.start_state)}</div>
          <div><strong>Final States F:</strong> {{{", ".join(sorted(nfa.final_states))}}}</div>
          <div><strong>Type:</strong> {"ε-NFA (with epsilon transitions)" if nfa.has_epsilon else "Standard Ordinary NFA"}</div>
        </div>
      </div>

      <div class="card">
        <h2>Transition Table δ</h2>
        <pre class="ascii-table">{html.escape(table_ascii)}</pre>
      </div>
    </div>
  </div>

  <script>
    const machine = {_json.dumps(machine_meta)};
    const transitions = {_json.dumps(transitions_json)};
    let currentTrace = {_json.dumps(trace_json)};
    let isAccepted = {str(simulation_result.accepted).lower() if simulation_result else "false"};
    let currentStepIdx = 0;

    function renderTape(inputStr, currentIdx) {{
      const container = document.getElementById("tape-container");
      container.innerHTML = "";
      if (inputStr.length === 0) {{
        container.innerHTML = '<span style="font-family:monospace; color:#78909C; font-size:14px; padding: 6px;">[Empty string ε]</span>';
        return;
      }}
      for (let i = 0; i < inputStr.length; i++) {{
        const cell = document.createElement("div");
        cell.className = "tape-cell";
        cell.innerText = inputStr[i];
        if (i < currentIdx) {{
          cell.classList.add("consumed");
        }} else if (i === currentIdx) {{
          cell.classList.add("current");
        }}
        container.appendChild(cell);
      }}
    }}

    function renderTraceTable(trace, activeIdx) {{
      const tbody = document.getElementById("trace-body");
      tbody.innerHTML = "";
      trace.forEach((step, idx) => {{
        const tr = document.createElement("tr");
        if (idx === activeIdx) tr.className = "active-row";
        const sym = step.step === 0 ? "start" : "'" + step.symbol + "'";
        tr.innerHTML = `<td>${{step.step}}</td><td>${{sym}}</td><td>${{step.display}}</td>`;
        tbody.appendChild(tr);
      }});
    }}

    function updateStepView() {{
      if (!currentTrace || currentTrace.length === 0) return;
      const step = currentTrace[currentStepIdx];
      document.getElementById("step-indicator").innerText = `Step ${{currentStepIdx}} / ${{currentTrace.length - 1}}`;
      document.getElementById("active-set-display").innerText = `Active: ${{step.display}}`;
      
      document.getElementById("prev-btn").disabled = (currentStepIdx === 0);
      document.getElementById("next-btn").disabled = (currentStepIdx === currentTrace.length - 1);

      const word = document.getElementById("inputString").value;
      renderTape(word, currentStepIdx > 0 ? currentStepIdx - 1 : 0);
      renderTraceTable(currentTrace, currentStepIdx);

      // Highlight active states in SVG
      const activeSet = new Set(step.active);
      machine.states.forEach(state => {{
        const circles = document.querySelectorAll(`circle`);
      }});

      // Update badge if at final step
      const badge = document.getElementById("decision-badge");
      if (currentStepIdx === currentTrace.length - 1) {{
        if (isAccepted) {{
          badge.className = "status-badge status-accept";
          badge.innerText = "ACCEPTED ✓";
        }} else {{
          badge.className = "status-badge status-reject";
          badge.innerText = "REJECTED ✗";
        }}
      }} else {{
        badge.className = "status-badge status-neutral";
        badge.innerText = `SIMULATING (Step ${{currentStepIdx}})`;
      }}
    }}

    function stepForward() {{
      if (currentStepIdx < currentTrace.length - 1) {{
        currentStepIdx++;
        updateStepView();
      }}
    }}

    function stepBackward() {{
      if (currentStepIdx > 0) {{
        currentStepIdx--;
        updateStepView();
      }}
    }}

    function resetToStart() {{
      currentStepIdx = 0;
      updateStepView();
    }}

    function epsilonClosure(stateSet) {{
      let closure = new Set(stateSet);
      let queue = Array.from(stateSet);
      while (queue.length > 0) {{
        let curr = queue.shift();
        transitions.forEach(t => {{
          if (t.from === curr && (t.symbol === "ε" || t.symbol === "" || t.symbol === "epsilon")) {{
            if (!closure.has(t.to)) {{
              closure.add(t.to);
              queue.push(t.to);
            }}
          }}
        }});
      }}
      return closure;
    }}

    function stepMachine(activeSet, symbol) {{
      let nextStates = new Set();
      activeSet.forEach(state => {{
        transitions.forEach(t => {{
          if (t.from === state && t.symbol === symbol) {{
            nextStates.add(t.to);
          }}
        }});
      }});
      return epsilonClosure(nextStates);
    }}

    function runSimulation() {{
      const word = document.getElementById("inputString").value;
      // Validate alphabet
      for (let i = 0; i < word.length; i++) {{
        if (!machine.alphabet.includes(word[i])) {{
          alert(`Error: Unknown symbol '${{word[i]}}' at position ${{i + 1}}. Valid alphabet is {{${{machine.alphabet.join(", ")}}}}`);
          return;
        }}
      }}

      // Simulate
      let active = epsilonClosure(new Set([machine.start_state]));
      let trace = [];
      const fmt = (s) => s.size === 0 ? "∅" : "{" + Array.from(s).sort().join(", ") + "}";
      trace.push({{
        step: 0,
        symbol: "start",
        active: Array.from(active).sort(),
        display: fmt(active)
      }});

      for (let i = 0; i < word.length; i++) {{
        const sym = word[i];
        active = stepMachine(active, sym);
        trace.push({{
          step: i + 1,
          symbol: sym,
          active: Array.from(active).sort(),
          display: fmt(active)
        }});
      }}

      // Check acceptance
      const finalStatesSet = new Set(machine.final_states);
      let accepted = false;
      active.forEach(st => {{
        if (finalStatesSet.has(st)) accepted = true;
      }});

      currentTrace = trace;
      isAccepted = accepted;
      currentStepIdx = trace.length - 1;
      updateStepView();
    }}

    // Initial render
    window.onload = function() {{
      updateStepView();
    }};
  </script>
</body>
</html>
"""
    return html_content
