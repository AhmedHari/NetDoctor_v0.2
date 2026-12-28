# NetDoctor — Intelligent Network Diagnostics

**v0.2.0 | Local-first networking engineering prototype**

[Try the live interactive demo](https://ahmedhari.github.io/NetDoctor_v0.2/) · [Download v0.2.0 preview](https://github.com/AhmedHari/NetDoctor_v0.2/releases/tag/v0.2.0) · [Automated test runs](https://github.com/AhmedHari/NetDoctor_v0.2/actions)

NetDoctor helps users investigate connectivity with real ICMP, DNS and TCP measurements, historical charts, evidence-based troubleshooting and privacy-conscious reports. It is an AI-assisted engineering project, not an automated root-cause oracle or production monitoring platform.

## Try it online
The public demo is deliberately **simulation-only**. Select healthy connection, DNS failure, elevated latency/packet loss or connection failure. Try history, charts, monitoring, English/Arabic mode and JSON export. It does not run real network probes or collect device information. For actual measurements, install the local Python application below.

![NetDoctor public demo showing fictional healthy and failure scenarios, history, and trends](docs/netdoctor-demo-1798428025876.jpg)

### Web demo verification (December 28, 2026)
The deployed HTTPS page was opened in a browser. All four fictional scenarios, Arabic mode (including translated DNS/outage guidance), monitoring start/stop with repeated samples, historical selection, chart updates and clearing session history were manually checked. The JSON export action was exercised; the browser print-to-PDF action was not independently verified. These are simulated scenarios, not actual network outages.

## Verified on macOS
On December 28, 2026, the application was installed and tested on an Apple Silicon MacBook Air M2 with Python 3.9 and Safari. **All 13 automated tests passed in 3.138 seconds.** Live ICMP, DNS, TCP, periodic monitoring, historical charts, PDF export and an authorized loopback TCP port test were also verified. See [verification](docs/TESTING_V02.md) for the distinction between live and mocked tests.

## Quick start (macOS)
Clone or download the repository, open Terminal in the project folder and run:

```sh
bash start.sh
```

Alternatively:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

Open **http://127.0.0.1:8000**, click Run diagnostics, and keep Terminal open. Stop with Ctrl-C. Python 3.9+ is required; initial dependency installation needs internet access. Prefer a maintained Python version for future development.

## Features
- Default IPv4 route and interface detection on macOS; best-effort Linux support.
- Four ICMP requests to the gateway and 1.1.1.1; mean RTT, loss and RTT standard deviation (not one-way jitter).
- System DNS lookup for example.com and TCP connectivity to 1.1.1.1:443.
- Rule-based English and Arabic guidance; technical output and PDF reports remain in English.
- History charts for latency and packet loss; missing measurements remain gaps.
- Opt-in periodic monitoring in an open browser tab, 60–3600 seconds between completed checks. Stop prevents future checks, not an in-flight probe. Browser throttling may delay checks. Alerts are in-app only.
- Redacted JSON and PDF reports for individual saved runs.
- Configurable history retention (1–365 days; default 30), history deletion and privacy settings.
- Authorized single-host TCP port tests and passive ARP cache inspection; no active subnet scanning.

## Architecture
Browser → FastAPI loopback API → operating-system diagnostics and sockets → SQLite → reports and charts.

No cloud API, analytics, AI service or account is required. Default probes contact public endpoints and your configured DNS resolver.

[Architecture guide](docs/ARCHITECTURE.md) · [Security](docs/SECURITY.md) · [Testing](docs/TESTING_V02.md) · [Demo guide](docs/DEMO.md) · [Changelog](docs/CHANGELOG.md)

## Automated testing

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests include live localhost TCP and DNS, real loopback ping on supported systems, and fixtures for ICMP parsing, failure handling, history, privacy, reports and API validation. The test using system ping is skipped if that command is unavailable. GitHub Actions runs a macOS/Ubuntu matrix with Python 3.11 and 3.12; consult the Actions tab for actual results.

## Privacy and safety
History is stored outside the repository at `~/Library/Application Support/NetDoctor/history.sqlite3` with user-only permissions. SQLite is **not encrypted**. Redaction and deletion do not securely erase prior copies, backups, freed database pages or downloads. Keep privacy mode enabled and explicitly save its settings to redact legacy rows. Never share the database. Review reports before sharing.

Run only on localhost. Do not bind the backend publicly, reverse proxy it, use multiple workers, or assume the API is authenticated. Only test hosts you own or have permission to test.

## Limitations
ICMP filtering can appear as packet loss; four probes are a small sample. DNS may be cached. A failed probe does not prove an outage or identify an ISP fault. Linux support is best-effort; IPv6-only networks, captive portals, VPNs, broader platform testing, controlled outages and accessibility need further validation. There is no encryption, authentication, OS-level alerting, throughput testing or multi-user support. Arabic interface acceptance on the actual local app and commercial deployment remain pending.

## Portfolio status
Working local prototype, verified on macOS, with a public simulation and tagged preview release. Intended for education and portfolio review, not production deployment. License selection remains pending. Original private databases, local environments and personal screenshots are excluded.
