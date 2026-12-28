# NetDoctor — Intelligent Network Diagnostics

**v0.2.0 | local-first diagnostic prototype**

NetDoctor helps a single user investigate connectivity by measuring real ICMP, DNS and TCP probes and showing evidence-based recommendations. It is not a root-cause oracle, certified audit, or production monitoring platform.

## Quick start (macOS)
Python 3.9+ and a system browser are required. In Terminal, navigate into this extracted folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

Open **http://127.0.0.1:8000**. Click Run diagnostics. Press Ctrl-C in Terminal to stop. You can also run `bash start.sh` to install dependencies on the first launch and open the dashboard. Internet access is required for initial dependency installation.

## Features
- Default IPv4 route and interface detection on macOS and best-effort Linux support.
- Four ICMP requests to the gateway and 1.1.1.1; mean round-trip time, loss and round-trip standard deviation (not one-way jitter).
- System DNS lookup for example.com and TCP connection to 1.1.1.1:443.
- Evidence-based English/Arabic guidance; Arabic labels and recommendations, with raw technical output and PDF reports in English.
- History charts of latency and packet loss; missing measurements remain gaps.
- Optional tab-based periodic monitoring, 60–3600 seconds between completed checks. Starts only by request; stop prevents future checks but does not interrupt an in-flight probe. Closing the tab stops scheduling; browser sleep/throttling can delay measurements. Alerts are in-app only, not OS notifications.
- Privacy-safe JSON and PDF reports for individual saved runs.
- Default 30-day retention, configurable 1–365 days; applied during history access/saves. User can clear history and choose to remove local identifiers from stored results. Privacy mode is on by default; saving enabled privacy mode also redacts existing rows.
- One authorized TCP host and port test; passive ARP/neighbor cache view, no active subnet scanning.

## Architecture
Browser → FastAPI loopback API → diagnostics adapter (OS commands and sockets) → SQLite → reports and visualizations.
No cloud API, analytics, AI service, or account required. Default connectivity checks contact public endpoints and your resolver, so they are not offline.
Read [architecture](docs/ARCHITECTURE.md), [security](docs/SECURITY.md), [verification](docs/TESTING_V02.md), and [demo](docs/DEMO.md).

## Tests
```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
Tests include actual loopback TCP open/closed and localhost resolution; API and ICMP error tests use fixtures. Ping integration is skipped if the executable is missing. See verification for the actual test environment and browser limitation.

## Privacy
History is stored outside this project in `~/Library/Application Support/NetDoctor/history.sqlite3` with user-only permissions (the location can be overridden with NETDOCTOR_DATA_DIR). SQLite storage is **not encrypted**. Retention/deletion/redaction do not securely wipe prior copies, SQLite freed pages, backups, cloud sync or downloads. Older v0.1 history may contain raw identifiers: enabling privacy and explicitly saving settings redacts old rows; the default view/export also masks them. Never share the database. See security notes about the earlier possible iCloud copy. Do not bind the backend publicly, use a reverse proxy, run multiple workers, or treat the API as authenticated. Only test authorized hosts.

## Limitations
ICMP filtering can look like packet loss; 4 probes are a small sample. DNS results can be cached. An unavailable probe is not an outage. A single target cannot prove an ISP fault. IPv6-only networks, VPNs, captive portals and broader site testing need additional work. Reports omit local identifiers and raw errors but retain timestamps and endpoint measurements; review before sharing. Linux support is best-effort; macOS and browser acceptance testing of this updated release remains required. No encryption, authentication, OS alerts, throughput testing, or multi-user support.

## Publication
This archive contains source and documentation, not the original Git metadata, machine-specific virtual environment, private data or original screenshots. No remote has been created. After local review, initialize a new Git repo or copy the changes into your existing one. Review the license before publishing.
