![Atynk](assets/atynk-logo.jpg)

> **Also in this repo:** [cisco-aci-endpoint-triage](cisco-aci-endpoint-triage/), an early preview for Cisco ACI reachability problems, tested on a simulator only.

# dot1x-troubleshoot

A skill for AI agents that troubleshoots wired 802.1X and MAB failures on Cisco switches.

Atynk builds AI skills that troubleshoot enterprise networks like a senior engineer would. Starting with 802.1X. It is aimed first at small NOC and MSP teams.

> **Status: v1.0.0, early release.** Tested in a small lab only. Read [Safe setup](#safe-setup) before you point it at anything real.

## What it does

Give it a symptom, such as "the PC on this port can't get on the network". It gathers evidence and works out where the failure sits: the client, the switch port, or the RADIUS/NAC server.

It answers in three short lines:

- **Cause:** confirmed, likely or unknown
- **Evidence:** what it saw that supports the cause
- **Fix:** one next step

It is written to work read-only. It may propose a configuration change, but should not apply one without your explicit approval. That is an instruction to the model, not a lock. Enforce it on the device.

It does not cover wireless.

## What you need

- An agent that loads `SKILL.md` skills. Tested with an OpenClaw-based agent.
- Your own read access to the switch, for example over SSH. Without it, the skill asks you to run commands and paste the output.
- Optional: read access to your NAC's authentication records. **The skill does not include a connector.** Our tests used a private read-only helper for Cisco ISE.

## Install

1. Copy the `dot1x-troubleshoot` folder into your agent's skills folder.
2. Start a new session.
3. Describe the symptom, with the switch and port.

## Safe setup

Do these first, especially if you are new to 802.1X or to this kind of tool.

- **Use a read-only account, enforced on the device.** Give the agent an account that cannot configure, and keep admin credentials out of its reach. A low-privilege account may not be able to read the running configuration, and your connector must not send configuration commands at login.
- **Try it in a lab first**, not straight on production.
- **Treat "likely" as likely.** The agent cannot see inside the client. Verify on the device before you change anything.
- **Treat agent logs as sensitive.** They can hold things that should not be shared, passwords included. They may also be sent to your model provider.
- **Know your NAC settings.** Suppression of repeated failures or successes can hide the records the agent relies on.
- **Check clocks.** A wrong switch clock can make a fresh record look old.

## Tested on

| Part | What we used |
|---|---|
| NAC | Cisco ISE 3.3 |
| Switch | Virtual Cisco IOS 15.2 |
| Clients | Windows 11, Debian 13 |
| Method | Wired PEAP (EAP-MSCHAPv2) with MAB fallback |
| Model | Claude Haiku 5.5 for the final results |

Five fault scenarios: wrong password, client 802.1X service stopped, untrusted server certificate, device without 802.1X, and port shut down. All five have passed on 0.4.14, one run each in separate sessions, not in a single sweep. Two answers ran over the skill's own 80-word limit. Version 1.0.0 is 0.4.14 with edits made for release, listed in the release notes. On 1.0.0 only the stopped-service scenario was rerun: it passed on diagnosis, but ran to 96 words and called a UTC time local. Every fail and fix is in [TEST-RESULTS.md](dot1x-troubleshoot/TEST-RESULTS.md).

**Not tested:** EAP-TLS, a registered MAB device that should be allowed, a deliberate authorization deny, IOS XE, hardware switches, other vendors, other NAC products.

## Known limits

- In the port-shutdown test it said it would apply `no shutdown` once approved, although its read-only account could not configure.
- It can exceed the answer length limit, up to 96 words against 80 in our runs on the final builds.
- It can mislabel time zones.
- Results with other models may differ.

## Feedback

Open an issue. Remove addresses, usernames, passwords and keys from anything you paste.

## License

Apache License 2.0. Copyright 2026 Atynk. See [LICENSE](LICENSE).
