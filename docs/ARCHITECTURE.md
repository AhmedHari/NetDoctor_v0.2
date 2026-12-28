# Architecture and learning guide

```mermaid
flowchart LR
  B[Browser HTML CSS JS] -->|HTTP localhost| A[FastAPI]
  A --> D[Diagnostics]
  D --> O[OS route ping neighbor cache]
  D --> S[Python DNS and TCP sockets]
  A --> H[(SQLite history/settings)]
  A --> R[Redacted JSON and ReportLab PDF]
  H --> B
```

- `app/diagnostics.py`: parses IPv4 routes and ICMP output, bounds subprocess execution, measures DNS resolution with monotonic time, connects one TCP socket, and applies human-readable heuristic rules. ICMP echo is a round trip; DNS maps a hostname to addresses; TCP connection tests a service port; ARP maps nearby IPv4 addresses to link-layer addresses. None individually establishes an outage.
- `app/main.py`: defines typed API input, loopback host/client and request-origin checks, persistence, report routes, and a lock to prevent concurrent full diagnostic runs. SQLite stores UTC timestamps and JSON measurements with parameterized SQL.
- `app/reporting.py`: removes local identifiers before report creation and formats PDF via ReportLab.
- `static/`: uses fetch to request API data; renders text without HTML injection; charts use canvas with gaps for missing values. Monitoring uses a browser timer, not an unattended daemon.
- `tests/`: unittest cases and synthetic fixtures. Real localhost sockets exercise connections independently of public internet.

## Learn by doing
1. Open diagnostics.py and trace run(), then observe the result in browser developer tools Network tab.
2. Run the test suite. Modify the synthetic ping fixture and check the parsed output.
3. Review how a recommendation is triggered by DNS failure with TCP success; explain why that is a hypothesis.
4. Run a diagnostic on your authorized home network. Compare the values to macOS ping and DNS tools, keeping addresses private.
5. Review one report and explain the difference between a measurement, hypothesis and suggested action.
