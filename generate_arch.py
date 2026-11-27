"""
Generate System Architecture SVG and PNG diagram.
"""
import os
import subprocess

svg_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 620" width="100%" height="620" style="background:#ffffff; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <defs>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="1" dy="3" stdDeviation="4" flood-opacity="0.10"/>
    </filter>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1565C0"/>
    </marker>
    <marker id="arrow-dark" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#37474F"/>
    </marker>
  </defs>

  <!-- Title Header -->
  <rect x="20" y="15" width="920" height="50" rx="8" fill="#0D47A1"/>
  <text x="480" y="46" font-size="20" font-weight="700" fill="#FFFFFF" text-anchor="middle">
    NFA Simulator System Architecture &amp; Dataflow
  </text>

  <!-- LAYER 1: CLIENT & PRESENTATION -->
  <g filter="url(#shadow)">
    <rect x="30" y="85" width="900" height="95" rx="10" fill="#E3F2FD" stroke="#90CAF9" stroke-width="1.5"/>
    <text x="50" y="112" font-size="13" font-weight="700" fill="#0D47A1" letter-spacing="0.5">LAYER 1: PRESENTATION &amp; CLIENT INTERFACES</text>
    
    <!-- Box 1: CLI Entry Point -->
    <rect x="60" y="125" width="250" height="42" rx="6" fill="#FFFFFF" stroke="#1565C0" stroke-width="1.5"/>
    <text x="185" y="150" font-size="13" font-weight="600" fill="#1565C0" text-anchor="middle">CLI Console (main.py)</text>

    <!-- Box 2: Interactive REPL -->
    <rect x="340" y="125" width="240" height="42" rx="6" fill="#FFFFFF" stroke="#1565C0" stroke-width="1.5"/>
    <text x="460" y="150" font-size="13" font-weight="600" fill="#1565C0" text-anchor="middle">Interactive Shell (REPL)</text>

    <!-- Box 3: Web Application -->
    <rect x="610" y="125" width="290" height="42" rx="6" fill="#FFFFFF" stroke="#1565C0" stroke-width="1.5"/>
    <text x="755" y="150" font-size="13" font-weight="600" fill="#1565C0" text-anchor="middle">Web Frontend (HTML / CSS / JS)</text>
  </g>

  <!-- Downward arrows from Layer 1 -->
  <line x1="185" y1="170" x2="185" y2="215" stroke="#1565C0" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="460" y1="170" x2="460" y2="215" stroke="#1565C0" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="755" y1="170" x2="755" y2="215" stroke="#1565C0" stroke-width="2" marker-end="url(#arrow)"/>

  <!-- LAYER 2: HTTP SERVER & REST API -->
  <g filter="url(#shadow)">
    <rect x="30" y="215" width="900" height="80" rx="10" fill="#EDE7F6" stroke="#D1C4E9" stroke-width="1.5"/>
    <text x="50" y="240" font-size="13" font-weight="700" fill="#4A148C" letter-spacing="0.5">LAYER 2: PYTHON WEB SERVER &amp; REST API (server.py)</text>
    
    <rect x="60" y="250" width="180" height="34" rx="5" fill="#FFFFFF" stroke="#512DA8" stroke-width="1"/>
    <text x="150" y="272" font-size="12" font-weight="600" fill="#4A148C" text-anchor="middle">POST /api/simulate</text>

    <rect x="270" y="250" width="180" height="34" rx="5" fill="#FFFFFF" stroke="#512DA8" stroke-width="1"/>
    <text x="360" y="272" font-size="12" font-weight="600" fill="#4A148C" text-anchor="middle">POST /api/validate</text>

    <rect x="480" y="250" width="180" height="34" rx="5" fill="#FFFFFF" stroke="#512DA8" stroke-width="1"/>
    <text x="570" y="272" font-size="12" font-weight="600" fill="#4A148C" text-anchor="middle">GET /api/presets</text>

    <rect x="690" y="250" width="210" height="34" rx="5" fill="#FFFFFF" stroke="#512DA8" stroke-width="1"/>
    <text x="795" y="272" font-size="12" font-weight="600" fill="#4A148C" text-anchor="middle">GET /api/run-tests</text>
  </g>

  <!-- Downward arrows from Layer 2 to Layer 3 -->
  <line x1="480" y1="295" x2="480" y2="335" stroke="#1565C0" stroke-width="2" marker-end="url(#arrow)"/>

  <!-- LAYER 3: CORE DOMAIN & SIMULATION ENGINE -->
  <g filter="url(#shadow)">
    <rect x="30" y="335" width="560" height="155" rx="10" fill="#E8F5E9" stroke="#A5D6A7" stroke-width="1.5"/>
    <text x="50" y="360" font-size="13" font-weight="700" fill="#1B5E20" letter-spacing="0.5">LAYER 3: CORE NFA ENGINE (SourceCode/nfa.py)</text>

    <!-- Submodule A -->
    <rect x="50" y="375" width="240" height="46" rx="6" fill="#FFFFFF" stroke="#2E7D32" stroke-width="1.2"/>
    <text x="170" y="395" font-size="12" font-weight="700" fill="#1B5E20" text-anchor="middle">Strict Formal Validator</text>
    <text x="170" y="412" font-size="11" fill="#555" text-anchor="middle">Validates Q, Σ, q0, F, δ &amp; Inputs</text>

    <!-- Submodule B -->
    <rect x="310" y="375" width="260" height="46" rx="6" fill="#FFFFFF" stroke="#2E7D32" stroke-width="1.2"/>
    <text x="440" y="395" font-size="12" font-weight="700" fill="#1B5E20" text-anchor="middle">ε-Closure Engine (BFS)</text>
    <text x="440" y="412" font-size="11" fill="#555" text-anchor="middle">Cycle-Safe Termination Invariant</text>

    <!-- Submodule C -->
    <rect x="50" y="432" width="240" height="46" rx="6" fill="#FFFFFF" stroke="#2E7D32" stroke-width="1.2"/>
    <text x="170" y="452" font-size="12" font-weight="700" fill="#1B5E20" text-anchor="middle">Active-State Transition Engine</text>
    <text x="170" y="469" font-size="11" fill="#555" text-anchor="middle">Set Union &amp; Step Invariant</text>

    <!-- Submodule D -->
    <rect x="310" y="432" width="260" height="46" rx="6" fill="#FFFFFF" stroke="#2E7D32" stroke-width="1.2"/>
    <text x="440" y="452" font-size="12" font-weight="700" fill="#1B5E20" text-anchor="middle">Accepting Path Finder (BFS)</text>
    <text x="440" y="469" font-size="11" fill="#555" text-anchor="middle">Reconstructs (q_i -a-&gt; q_j) chain</text>
  </g>

  <!-- LAYER 4: VISUALIZATION MODULE (RIGHT) -->
  <g filter="url(#shadow)">
    <rect x="610" y="335" width="320" height="155" rx="10" fill="#FFF8E1" stroke="#FFE082" stroke-width="1.5"/>
    <text x="630" y="360" font-size="13" font-weight="700" fill="#F57F17" letter-spacing="0.5">VISUALIZATION (visualizer.py)</text>

    <rect x="630" y="375" width="280" height="32" rx="5" fill="#FFFFFF" stroke="#FFA000" stroke-width="1"/>
    <text x="770" y="396" font-size="11.5" font-weight="600" fill="#795548" text-anchor="middle">Pure-Python SVG Vector Generator</text>

    <rect x="630" y="413" width="280" height="32" rx="5" fill="#FFFFFF" stroke="#FFA000" stroke-width="1"/>
    <text x="770" y="434" font-size="11.5" font-weight="600" fill="#795548" text-anchor="middle">ASCII / Unicode Table Formatter</text>

    <rect x="630" y="451" width="280" height="32" rx="5" fill="#FFFFFF" stroke="#FFA000" stroke-width="1"/>
    <text x="770" y="472" font-size="11.5" font-weight="600" fill="#795548" text-anchor="middle">Graphviz DOT Code Exporter</text>
  </g>

  <!-- Horizontal Arrow between Core and Visualizer -->
  <line x1="590" y1="412" x2="610" y2="412" stroke="#37474F" stroke-width="2" marker-end="url(#arrow-dark)"/>

  <!-- LAYER 5: STORAGE & TEST SUITE (BOTTOM) -->
  <g filter="url(#shadow)">
    <rect x="30" y="510" width="900" height="90" rx="10" fill="#F5F5F5" stroke="#BDBDBD" stroke-width="1.5"/>
    <text x="50" y="534" font-size="13" font-weight="700" fill="#424242" letter-spacing="0.5">LAYER 4: TESTCASES &amp; AUTOMATED VERIFICATION</text>

    <rect x="50" y="546" width="260" height="40" rx="5" fill="#FFFFFF" stroke="#757575" stroke-width="1"/>
    <text x="180" y="565" font-size="11.5" font-weight="600" fill="#333" text-anchor="middle">JSON Machines Catalog</text>
    <text x="180" y="579" font-size="10" fill="#666" text-anchor="middle">ends_in_01, contains_00, epsilon_nfa</text>

    <rect x="330" y="546" width="270" height="40" rx="5" fill="#FFFFFF" stroke="#757575" stroke-width="1"/>
    <text x="465" y="565" font-size="11.5" font-weight="600" fill="#333" text-anchor="middle">Unittest Suite (test_nfa.py)</text>
    <text x="465" y="579" font-size="10" fill="#666" text-anchor="middle">16 Automated Tests (100% Pass Rate)</text>

    <rect x="620" y="546" width="290" height="40" rx="5" fill="#FFFFFF" stroke="#757575" stroke-width="1"/>
    <text x="765" y="565" font-size="11.5" font-weight="600" fill="#333" text-anchor="middle">511 Binary Words Property Verifier</text>
    <text x="765" y="579" font-size="10" fill="#666" text-anchor="middle">Exhaustive check on {0,1}* (Lengths 0 to 8)</text>
  </g>

  <!-- Arrow from Core to Test Suite -->
  <line x1="310" y1="490" x2="310" y2="510" stroke="#37474F" stroke-width="2" marker-end="url(#arrow-dark)"/>
</svg>
"""

with open("Screenshots/system_architecture.svg", "w", encoding="utf-8") as f:
    f.write(svg_content)

print("Saved Screenshots/system_architecture.svg")

# Render to PNG
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
abs_svg = os.path.abspath("Screenshots/system_architecture.svg")
abs_png = os.path.abspath("Screenshots/system_architecture.png")

cmd = [
    CHROME,
    "--headless",
    "--user-data-dir=/tmp/chrome_dev_user_dir",
    "--no-sandbox",
    "--disable-gpu",
    f"--screenshot={abs_png}",
    "--window-size=980,640",
    "--hide-scrollbars",
    f"file://{abs_svg}"
]

subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("Rendered Screenshots/system_architecture.png")
