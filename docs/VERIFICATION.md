# Verification log

## Environment and setup
2026-12-26: Inspected arm64 macOS 27.3, Python 3.9.6, pip 21.2.4 and Git 2.54.0. FastAPI and Uvicorn were absent from system Python. With user approval, installed FastAPI 0.115.12 and Uvicorn 0.34.3 with dependencies from PyPI into the project virtual environment. No system network settings were changed.

## Tests
- Python compilation passed. Five unittest cases passed on the Mac, including real loopback ICMP, real local TCP open then closed, localhost DNS, mocked DNS failure and unparseable ping. Mock results are test fixtures, not network measurements.
- A live dashboard run used real probes: ICMP to 1.1.1.1 received 4 of 4 with 0% loss and a 6.164 ms mean; example.com DNS took 47.2 ms in that run; TCP to 1.1.1.1:443 succeeded. Gateway also responded. These are time-specific observations, not guarantees.
- The API returned `ok` for the running loopback server on port 8000 and `failed` for loopback port 1; the latter is a real local failure case. Cross-origin POST with an untrusted Origin was rejected with 403. Passive ARP cache read succeeded without a subnet scan.
- Safari displayed the live run and recent history. The JSON report downloaded and was inspected. History survived a reload and relocation of the SQLite file. English and partial RTL Arabic layouts were inspected; dynamic recommendations remain English. Two genuine captures show collapsed private connection details.

## Privacy and remaining work
The initial prototype briefly stored history under the project in Documents, which on this Mac is iCloud-backed. It was moved to user-only Application Support; an earlier iCloud copy may exist and should be reviewed separately. Browser downloads and backups are separate copies. The database is not part of Git. No subnet scan was performed.

A real disconnected-network or DNS outage was not induced. DNS failure and malformed ping output were mocked; further isolated failure testing, accessibility and broader platform testing remain. SQLite history is unencrypted. Recommendations are heuristics, not root-cause proof. No remote or publication was created; inspect all files and screenshots before sharing.
