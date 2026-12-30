# cisco-aci-endpoint-triage

A skill for AI agents that triages internal endpoint reachability problems in
Cisco ACI from read-only APIC evidence.

> **Status: 0.4.0, early preview. Tested on a simulator only.** It has not been
> run against a real APIC, real switches or real traffic. Read "Safe setup" in
> [SKILL.md](SKILL.md) before you point it at anything real.

## What it does

Give it a symptom, such as "web can't reach the database on TCP 3306" or "this
EPG binding fails". It reads the APIC and answers in three lines: Cause (marked
confirmed, likely or unknown), Evidence and Fix. It is written to change nothing.

The bundled helper, `scripts/apic_get.py`, sends only named GET queries after
the login, and refuses an account that has write roles. The one exception is the
public Cisco DevNet sandbox, when you switch on the lab setting. The helper does
not limit what else your agent can do. Enforce read-only access on the APIC.

## Tested on

Cisco DevNet Always-On APIC simulator, APIC 6.1(4h), one OpenClaw-based agent,
2026-12-28. Eight scenarios, one run each:

- Claude Sonnet 5.6: 8 of 8 passed. One of them (S5) had a gap, see below.
- Claude Haiku 5.5: 2 of 8 passed in full, 4 had the right content but answered
  too long, 2 were partial.

Only one of the eight scenarios was new to the skill. The others had shaped its
rules. This is not a success rate. Details and every earlier fail are in
[TEST-RESULTS.md](TEST-RESULTS.md).

## Install

Copy this folder into your agent's skills folder, **without** `TEST-RESULTS.md`
(it holds expected answers) and `tests/`. Then start a new session. The helper
needs Python 3.9+.

## Known limits

- Internal EPGs only. No L3Out, multi-site, service graphs or VMM.
- When a binding fault and a missing contract both block two EPGs, the Cause
  line may name only the fault. Read the Evidence line too.
- The read-only account check has not been tried with a real read-only user.
- A built-in ACI skill in your agent may be picked over this one.
- A skill cannot stop an agent from reaching other systems. In earlier versions
  the test agent tried to reach an unrelated system although told not to.
- Leaf CLI commands come from Cisco documentation and were not run by us.

## Feedback

Open an issue. Remove addresses, names, passwords and keys from anything you paste.

## Credits and license

Copyright 2026 Atynk. Written for Atynk with AI assistance. Apache License 2.0,
see [LICENSE](../LICENSE).

The first draft followed the structure of the
[CiscoDevNet skill template](https://github.com/CiscoDevNet/skills) (Apache-2.0).
The [CiscoDevNet ACI community MCP](https://github.com/CiscoDevNet/mcp_server_cisco_aci_community)
was read as a reference for APIC object names. No code from either project, or
from any agent framework, is included. Not affiliated with or endorsed by Cisco.
