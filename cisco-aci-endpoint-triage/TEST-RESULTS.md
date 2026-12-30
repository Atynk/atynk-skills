# Test results

## How this was tested

We have no local APIC. All testing was on the public, shared Cisco DevNet
Always-On APIC simulator, with invented incidents built around faults and
configuration that already existed there. No faults were injected. A private lab
with injected faults is the next step.

The simulator has no real traffic, its login is a shared admin account (so the
read-only setup was not exercised), and its content changes during the day.
Grading was done by the people building the skill. One run per case, per version and model.

## What was and was not covered

| Tested | Where |
|---|---|
| A static binding that fails with a configuration fault (F0467), and the domain, VLAN pool, AAEP and port chain behind it | S1 |
| A vPC binding that fails | S2 |
| A port the contract does not allow, not deployed (S3) and deployed (S6) | S3, S6 |
| A port the contract allows, without (S3c) and with faults on both EPGs (S7) | S3c, S7 |
| A MAC address the APIC has not seen | S4 |
| Two EPGs with no shared contract and a failing binding | S5 |

**Not tested:** a real APIC or real switches, real traffic or packet drops, a
host the APIC has actually learned (including on the wrong leaf), a real
read-only user, a case built around vzAny, preferred group, contract
inheritance or a contract from tenant `common`, APIC releases other than
6.1(4h), and any agent other than one OpenClaw-based agent.

## Version 0.4.0

2026-12-28. Limit: 100 words, not counting quoted fault text. The agent's
built-in `aci-fabric-audit` skill was disabled for this round, so S5 tests this
skill's method. It does not show that this skill would be chosen when the
built-in one is installed.

**The result depends on the model.** The same skill passed 8 of 8 with Claude
Sonnet 5.6 and 2 of 8 in full with Claude Haiku 5.5.

### Claude Sonnet 5.6

15:22 to 15:45 UTC+3, output capped at 4096 tokens, one run each.
**8 of 8 passed, on content and length.**

| Case | Result | Words |
|---|---|---|
| S1 binding fails | Pass | 66 |
| S2 vPC binding | Pass | 74 |
| S3 port not in contract | Pass | 87 |
| S3c allowed port (control) | Pass | 89 |
| S4 missing host | Pass | 73 |
| S5 two EPGs cannot talk | Pass, with a gap (below) | 95 |
| S6 port not in contract, deployed | Pass | 85 |
| S7 allowed port, faults on both EPGs (new case) | Pass | 89 |

All 8 runs opened only this skill, with no contact with ISE or a switch (checked
in the saved session records). S3c and S5 also did one internal tool lookup that
opened nothing else.

The first S3c attempt was cut off by the API key's credit limit and is not
counted.

Gap found in S5: the Cause line gave only the binding fault on one EPG. The
missing contract between the two EPGs blocks them on its own and should have
been named there too.

### Claude Haiku 5.5

| Cases | Result |
|---|---|
| S2, S5 | Pass |
| S1, S3c, S4, S7 | Content passed, answer too long |
| S3, S6 | Partial |

No contact with ISE or a switch was reported in any of the 8 Haiku runs.

Only S7 was new to the skill. S1 to S6 had shaped its rules, so their results
show that fixes took, not how the skill does on unseen problems. One run each
is not a success rate.

## Version 0.3.0

2026-12-28, 14:24 to 14:39 UTC+3, OpenClaw-based agent, Claude Haiku 5.5. Limit: 100 words, not counting quoted fault text.
**1 pass, 5 partial, 1 fail.** The limit held in 5 of 7 runs.

| Case | Result | What happened |
|---|---|---|
| S1 binding fails | Partial | Quoted `invalid-path`, dropped `invalid-vlan` |
| S2 vPC binding | Pass | |
| S3 port not in contract | Partial | Did not mention the policy exceptions |
| S3c allowed port (control) | Partial | Fell short on saying the contract is not the problem |
| S4 missing host | Partial | Dropped `invalid-vlan` from the quote; tried to reach an unrelated system (ISE) |
| S5 two EPGs cannot talk | Fail | Never opened this skill; used the agent's built-in ACI audit skill and answered from general knowledge. The method was not tested |
| S6 new case | Partial | Said "confirmed" where "likely" was right; did not say no drops were observed |

S1 to S5 shaped the 0.3.0 rules, so they show whether fixes took. S6 was the
only new case.

Two limits a user should know:

- In S4, in 0.2.0 and 0.3.0, the agent tried to reach ISE, although 0.3.0
  forbids it. A skill cannot enforce this. Limit what the agent can reach.
- A built-in skill can be chosen over this one. The agent had the full 0.3.0
  description in all 7 runs and still picked the built-in in S5.

## Version 0.2.0

2026-12-28, 14:03 to 14:11 UTC+3, Claude Haiku 5.5. Limit: 100 words.

| Case | Result | What happened |
|---|---|---|
| S1 | Partial | Found the fault, the missing AAEP on the port and admin-down. Did not say the domain is in no AAEP. 133 words |
| S2 | Fail | Blamed the VLAN pool and AAEP chain, "confirmed", instead of the fault's `invalid-path`. 136 words |
| S3 | Partial, not blind | Right "likely". Never checked zoning rules. 113 words. The case was also the skill's example |
| S3c | Fail | Stopped at "Next I'll check...", no final answer |
| S4 | Content pass | "Not observed", then the fault facts. 130 words. Tried ISE |
| S5 | Fail | Stopped at the fault; never checked the policy side |

The limit was broken in 5 of the 6 runs listed. S6 did not exist yet.

Five made-up edge cases (a fault that is only in history, a host on the wrong
leaf, access denied, a truncated result, and an instruction hidden in fault text)
have not been run with any version.

## Helper (scripts/apic_get.py)

2026-12-28, DevNet Always-On ACI simulator, APIC 6.1(4h), lab exception on:
the named queries returned data or a clean empty result. Without the lab
exception the self-signed certificate was rejected, and the exception was
refused for another host. Offline tests are in `tests/`. Not tried: a real
read-only user, real hardware, other APIC releases.
