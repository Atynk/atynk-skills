# dot1x-troubleshoot changelog

## 1.0.0 (2026-12-27)

First public release.

- Read-only method to place a wired 802.1X or MAB failure: client, switch port or RADIUS/NAC.
- Short answer: Cause, Evidence, Fix, with causes marked confirmed, likely or unknown.
- Never weakens authentication and applies no change without approval.
- Handles silent clients, devices without 802.1X, stale records, clock differences and incomplete NAC evidence.

Changes from the last pre-release build (0.4.14): NAC and hardware guidance made vendor neutral, the RADIUS test command that took a password on the command line removed, and the RADIUS config filter narrowed so it does not print server keys.
