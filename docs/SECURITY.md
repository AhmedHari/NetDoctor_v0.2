# Security and privacy review

The service is intended for a trusted, single local OS user. Do not expose it to other devices or the internet. Local processes may access it. Host/client/origin and cross-site checks, a custom mutation header, frame denial, CSP, bounded inputs and a loopback bind reduce browser abuse, not replace authentication. Run only one Uvicorn worker with proxy headers disabled. Commands use argument arrays, never shell interpolation. The optional TCP form requires affirmative authorization, but cannot independently verify permission.

Stored history is unencrypted; file permissions restrict other OS users but not malware, administrators, or backups. Reports redact interface, IP and gateway, DNS answer addresses and raw errors. Passive cache results are not persisted. Private mode defaults on; explicitly saving it redacts legacy rows. No secure erasure is promised. Deletion and retention affect logical rows only.

Skydive reported a possible earlier database in a cloud-synced Documents directory. The uploaded ZIP includes the old project structure but this environment cannot inspect your Mac or iCloud. Inspect the old data folder and iCloud copies via Finder; consult the owner before removing any backup. Do not publish the original ZIP, which included .git and .venv; this clean release deliberately excludes both and prior screenshots. Keep original private.

## Remaining before a pilot
Verify Safari on macOS; validate dependency installation on the actual Mac; test safe isolated outage scenarios; review physical device/data protection and accessibility; run a customer-authorized trial. No independent penetration test has occurred.
