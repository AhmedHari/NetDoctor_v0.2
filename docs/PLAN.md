# NetDoctor implementation plan

1. Inspect the Mac and isolate project dependencies in a virtual environment.
2. Build a macOS diagnostics core: route/interface, ICMP samples, DNS and one TCP connection. Never fabricate values.
3. Expose a loopback-only FastAPI service, persist runs locally in SQLite and generate JSON reports.
4. Build a responsive English/Arabic dashboard. Passive ARP cache inspection is opt-in; no active subnet scan.
5. Test local success/failure paths and real measurements without changing system settings. Record limitations.
6. Capture a privacy-safe genuine screenshot, review all files and ignore local data before any GitHub publication.
