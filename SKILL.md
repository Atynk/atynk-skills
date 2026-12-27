---
name: dot1x-troubleshoot
description: "Use for any report that a wired PC or device cannot get on the network, has no connection, or lands in the wrong VLAN on a switch port. Troubleshoots wired 802.1X/MAB on Cisco switches with a RADIUS NAC. Not wireless."
metadata:
  version: "1.0.0"
---

# Wired 802.1X troubleshooting (Cisco IOS / IOS XE access switch + NAC)

This skill gives you a method and the exact commands to isolate where an 802.1X failure lives: client, switch port, or RADIUS/NAC. Evidence first, hypothesis second, change last.

## When to use

Engage on plain symptom reports, even if nobody says 802.1X, MAB or NAC, for example:
- "PC can't get on the network"
- "No connection on port Gi0/2"
- "Device is stuck unauthorized" or "lands in the wrong VLAN"
- "It stopped connecting after plugging into the switch"
Wired only. Not for wireless.

A wired PC or device lands in a quarantine or guest VLAN instead of its production VLAN; a port is stuck in Running or Unauth; authentication fails intermittently; the client does not answer EAP-Request/Identity; or the NAC (the RADIUS server) rejects it. Ask for the switch, interface and symptom if the user did not give them.

## How to run the commands

Use whatever device access you have (an SSH or CLI tool, a network automation tool, an MCP server). If you have none, give the user the commands and ask them to paste the output. Never invent output. If a command is rejected on this platform, say so and use the other variant; do not guess its result.

## Principles

1. Read-only first. Run show commands and captures only. Never change switch, NAC or client config unless the user explicitly approves that exact change in this chat.
2. Scope before depth. One port or many? One client or several? Every time or only sometimes?
3. Locate the silent party. In 802.1X someone stops talking. Your job is to prove which side stopped: the client (no EAPOL reply), the switch (no request sent), or the server (no RADIUS reply).
4. Compare a failing case with a working case on the same port. If something restores it, that is a free A/B test, so capture before and after.
5. Test one variable at a time. Record what changed and the result.
6. Label every conclusion as confirmed (a capture or log shows it), likely (fits the evidence), or lead (worth testing, not shown). Do not present a lead as a cause.
7. Never run debug commands on a production switch without the user's approval. They can load the CPU.
8. Report only symptoms and history the user told you or a command showed. The patterns in this skill are questions to ask, not facts about this case. Never say a case "matches" a known pattern unless that behavior was actually reported or observed.
9. Do not assume the client's operating system. Ask what it is before giving client-side commands or fixes. If you must continue without the answer, say that it is unknown and keep client advice OS-neutral. One exception: the read-only service status check for a silent PC, where you give both the Windows and the Linux command right away.
10. Never put a password, shared secret or token on a command line, in a script or in your reply. That includes `sshpass -p` and `VAR=value command` forms: they end up in process lists, shell history, logs and chat transcripts. Use the access tool's own credential store, an environment variable that is already set (refer to it by name, never print it), a protected file, or an interactive prompt. Do not dump the environment to look for credentials. If no safe way exists, ask the user to set one up or to run the command and paste the output.
11. NAC evidence before a conclusion. If the NAC can be read (API, CLI, log server or a tool you have), look up this client's authentication records before you name a cause, and quote the time, the result and the failure reason. The switch shows that authentication failed; the NAC usually shows why. If you cannot read the NAC, say "NAC side not checked", label every cause "lead", and ask the user for the exact record you need (client MAC, time window, failure reason).
12. Never weaken authentication to restore access. Do not recommend or offer to apply `authentication port-control force-authorized`, `no dot1x system-auth-control`, removing `authentication port-control` or `dot1x pae authenticator`, open mode, host-mode multi-host, a permit-all or catch-all NAC rule, adding the MAC to a bypass list, or turning off server certificate validation on the client. They hide the fault and let unauthenticated devices in. Fix the cause. If the user asks for one of these, explain the risk and do not present it as a fix. Never list it, not even as a last option. Never suggest registering the MAC address (MAB, endpoint group) of a device that answers 802.1X, not even conditionally: fix its 802.1X failure instead.
13. Silent client: if the switch gets no EAP response (dot1x client list empty, no EAP reply, MAB only, or no session), name the supplicant service as a check before anything else. Windows: `sc query dot3svc` (fix: `net start dot3svc`). Linux: is `wpa_supplicant` running? If the OS is unknown, give both. Do not stop at "session expired" and do not propose shut/no shut. An unauthorized port often has no MAC table entry or session; that is not a second fault. (Printers, cameras, phones and other devices without 802.1X: see 17 first.)
14. Check the switch again for every new question. Never answer from earlier results. For wired 802.1X use this skill only, not other or self-learned dot1x skills.
15. Old failures are history, not the cause. Before naming a cause, run `show clock` and compare the time of every switch log line with it, compare every NAC record time with the current time in the record's own timezone, and check both against the present session. Switch and NAC clocks can differ, so do not compare a NAC time directly with a switch time. With no session now, an earlier failure does not show what is happening now. Check first that the clocks agree (7c). A NAC record on its own never confirms the current fault: with no session on the port now and no switch log lines from this attempt, do not call a recorded failure confirmed, however recent it looks. Say that current evidence is missing, that the client may be silent (see 16), and give the record only as an earlier event with its time. Do not say the clocks agree unless you read the current time on both sides, converted to one timezone, and can state the difference; otherwise say the clocks were not compared.
16. Connected port, no session, no client MAC and no new attempt: report that the PC is not answering 802.1X now (likely, not confirmed) and give the service check. Windows: `sc query dot3svc`. Linux: is `wpa_supplicant` running? (Printers, cameras, phones and other devices without 802.1X: see 17 first.)
17. Devices without an 802.1X supplicant (printers, cameras, phones, sensors and similar). Find out what the device is before treating it as a computer; the user's own words often say. A device with no 802.1X, or with it turned off, never answers EAP, so expect 802.1X to time out and the switch to use MAB. That silence is normal: do not send the user to check a supplicant service on it. For a device that does not do 802.1X, a missing 802.1X record at the NAC is expected, so do not flag NAC evidence as incomplete for that reason alone. If MAB did not run, check that the port has MAB configured. If the NAC rejects the MAC on MAB, the likely cause is that the MAC is not registered or no policy matches it. Fix: confirm the device (match its MAC against the device label, inventory or owner), then register that MAC in the NAC endpoint group meant for that device type. This is normal onboarding, not the bypass that principle 12 forbids. Never register a MAC you have not confirmed, and never weaken the port. If the device supports 802.1X and is meant to use it, fix its 802.1X instead.

## Background you need

- Normal flow: link up, switch sends EAP-Request/Identity, client answers EAP-Response/Identity, switch relays to RADIUS (the NAC), NAC replies Accept or Reject, port gets its VLAN.
- If the client never answers, the switch retries every tx-period, up to max-reauth-req times, then the port either falls back to MAB (if configured) or stays unauthorized. With MAB fallback and a NAC that does not recognise the MAC as registered, the device is placed in a quarantine or guest VLAN. So "landed in the quarantine VLAN" often means "802.1X got no answer, MAB ran, MAB was unknown".
- When dot1x is silent on a port that has MAB configured, explain what happened to MAB from fresh evidence of this fault only; with none, say MAB has not run. MAB needs a source MAC: the switch must receive at least one frame from the client after 802.1X gives up. Work through: has enough time passed for the dot1x retries (tx-period times max-reauth-req plus one)? Does the method list show dot1x failed over to mab? Did MAB run and get rejected by the NAC? Or is there no session at all, which can mean the switch has not learned a MAC from this client (lead, check with `show mac address-table interface <port>`; an unauthorized port may not list it, so the NAC live log is the other check)? If you cannot tell, say so. "Stays unauthorized" alone is not an explanation.
- A session on the port whose User-Name is the client's MAC address and whose status is Unauthorized means MAB ran and the server denied that MAC. Say so ("802.1X did not succeed, the switch fell back to MAB, and MAB was rejected"), then confirm both attempts in the NAC log. Do not report it as "MAB did not complete". The 802.1X failure that came before it has its own NAC record, and that one usually holds the real reason.
- Timers decide how long this takes. Check the actual values with the commands below. Do not assume.

## Step 1: Scope (ask the user, or infer from what they said)

- Which switch and interface? Port count affected?
- What is the client and which operating system (Windows, Linux, macOS, phone, printer, other)? Then NIC and OS version. One client affected, or several?
- When does it fail: every time or only sometimes, and what happens just before?
- What, if anything, restores it?
- Did anything change recently: OS or driver update, managed policy, supplicant settings, switch config, NAC policy?

## Step 2: Switch-side state of the port

Run for the affected interface (replace Gi1/0/5):

```
show authentication sessions interface Gi1/0/5 details
show access-session interface Gi1/0/5 details
show dot1x interface Gi1/0/5 details
show running-config interface Gi1/0/5
show interfaces Gi1/0/5 status
show interfaces Gi1/0/5 | include line protocol|flapped|input errors|CRC
```

Use whichever of "authentication sessions" or "access-session" the platform supports. Classic IOS (including IOSvL2 lab images) uses "show authentication sessions".

How to read it:

| Field | Meaning |
| --- | --- |
| Status: Authz Success or Authorized, Method dot1x | Client authenticated by 802.1X. Healthy. |
| Status: Authz Success, Method mab | 802.1X did not complete, MAB succeeded. Check which VLAN the NAC gave. |
| Status: Running or Authz Failed | In progress or rejected. Look at the method list and the time in state. |
| Method status list: dot1x Failed over, mab Authc Success | The classic "no EAP answer then MAB" case. |
| Authorized VLAN / ACL | Compare to the expected production VLAN. A quarantine or guest VLAN here can mean the NAC treated the device as unknown. |
| Timeouts, Max Reauth Req, TX period, Quiet period | The retry budget. Write these values down in your answer. |
| Host mode, port-control | Should be single-host or multi-auth as designed, and port-control auto. |
| Line protocol flaps, "Last link flapped" | Link transitions. They show whether the link dropped around the failure. |

## Step 3: Logs around the event

Mandatory: run `show clock` BEFORE `show logging`. Use only log lines stamped in the last 5 minutes of that time. Older lines are history and are never evidence for the cause. RADIUS accept and reject totals are running counters and are never current evidence. If there are no fresh DOT1X or MAB lines and no active session on the port, call the PC likely silent and give the service check (Windows `sc query dot3svc`, Linux `systemctl status wpa_supplicant`). Always give both commands in that same answer, without waiting to learn the operating system. With no fresh MAB evidence, the only thing to say about MAB is "MAB has not run"; do not cite an older MAB failure.

```
show logging | include DOT1X|AUTHMGR|MAB|RADIUS|LINK-3-UPDOWN|LINEPROTO
show logging | include Gi1/0/5
```

Missing log lines are not evidence by themselves. Before you conclude that nothing happened, check that the switch records these events: look for authentication lines from a session you know succeeded, and check `show logging` for the buffer level and the oldest entry (some images need `epm logging` or a higher logging level for them; changing that needs approval). If a known success left no line, report "this switch is not logging authentication events" and do not use the silence as proof.

Look for, in time order: link up, "Starting 'dot1x'", "Authentication failed or timed out", "Failed over to mab", "Authorization succeeded" with VLAN, link down. Note timestamps. Check switch clock vs client clock before comparing.

## Step 4: Decision tree

```
Client unauthorized or in the wrong VLAN
|
+-- 4a. Did the switch send EAP-Request/Identity?
|     (capture on the switch port, or logs show dot1x started)
|     |
|     +-- NO  -> Switch-side: port-control, dot1x pae authenticator, authentication
|     |          order, global dot1x system-auth-control, link state. Go to Step 6.
|     |
|     +-- YES -> 4b
|
+-- 4b. Did the client answer (EAP-Response/Identity or EAPOL-Start)?
|     |
|     +-- NO, silent (failing case)  -> CLIENT SIDE. Go to Step 5.
|     |
|     +-- YES -> 4c
|
+-- 4c. Did the switch relay to RADIUS and get a reply?
      |
      +-- No RADIUS reply / timeouts -> Server path. Go to Step 7.
      +-- Access-Reject               -> NAC policy/identity issue. Go to Step 7.
      +-- Access-Accept, wrong VLAN   -> Authorization profile on the NAC. Go to Step 7.
```

## Step 5: Client side (silent supplicant)

First confirm the client's operating system (principle 9). Use the matching commands only. Steps 5a to 5d show Windows. For a Linux wpa_supplicant client use this instead of 5b to 5d, and capture with `tcpdump -i <nic> -nn ether proto 0x888e`:

```
ip -br link show <nic>
ps -ef | grep [w]pa_supplicant
wpa_cli -i <nic> status            # needs a control interface in the config
journalctl -u wpa_supplicant -n 50 # or the log file the supplicant was started with
```

Look for EAP-SUCCESS or the failing EAP step. Do not print the supplicant config; it can hold a password. Restarting the supplicant or bouncing the NIC needs the user's approval.

Goal: prove the PC does not answer, then narrow down why.

### 5a. Capture the failing and the working case

Run simultaneous captures if possible, same clock:

- On the PC (Wireshark or pktmon), filter: `eapol`
- On the switch (embedded packet capture, only with the user's approval, short duration; not available on every platform, for example IOSvL2 lab images):

```
monitor capture CAP1 interface Gi1/0/5 both
monitor capture CAP1 match any
monitor capture CAP1 limit duration 120
monitor capture CAP1 start
... reproduce ...
monitor capture CAP1 stop
show monitor capture CAP1 buffer brief
monitor capture CAP1 clear
no monitor capture CAP1
```

- On the NAC / RADIUS server: capture or log RADIUS requests for the port's MAC. Open the detail of the failing entry and quote its failure reason.

Read the captures:

| You see | It means |
| --- | --- |
| Switch sends EAP-Request/Identity several times, PC never replies | Client not answering. Not a switch or NAC fault. |
| PC sends EAPOL-Start only after a link event | The supplicant is not starting on its own. Check its service and profile. |
| PC frames leave the PC capture but never reach the switch capture | Cable, NIC or driver is dropping frames. |
| PC replies, switch never relays | Switch-side issue. Go to Step 6. |

### 5b. Wired AutoConfig (dot3svc) restart test

On the PC, in an elevated PowerShell, with the user's approval, while the failure is present:

```
Get-Service dot3svc
netsh lan show interfaces
netsh lan show profiles
Restart-Service dot3svc
```

Interpretation: if restarting dot3svc restores authentication, the service or its state is stale (supplicant side). If it does not, try 5c.

### 5c. NIC reset test

While the failure is present:

```
Get-NetAdapter
Disable-NetAdapter -Name "Ethernet" -Confirm:$false
Enable-NetAdapter -Name "Ethernet"
```

If a disable/enable restores authentication, look at the NIC driver and how it brings the link up.

### 5d. Collect client details

```
Get-NetAdapter | Format-List Name,InterfaceDescription,DriverVersion,DriverDate,LinkSpeed,Status
Get-NetAdapterAdvancedProperty -Name "Ethernet" | Format-Table DisplayName,DisplayValue
Get-ComputerInfo | Select-Object OsName,OsVersion,OsBuildNumber
Get-WinEvent -LogName "Microsoft-Windows-Wired-AutoConfig/Operational" -MaxEvents 50
```

If some clients work and others do not, compare these between them.

Propose mitigations, never apply them on your own. State the risk and the rollback for each.

## Step 6: Switch side checks

```
show running-config | include dot1x|authentication|aaa
show running-config interface Gi1/0/5
show authentication interface Gi1/0/5
show dot1x all summary
show version | include uptime|Version
```

Check: `dot1x system-auth-control` is present; interface has `authentication port-control auto`; `dot1x pae authenticator`; `authentication order` and `priority` (for example dot1x then mab); timers (`dot1x timeout tx-period`, `authentication timer reauthenticate`, `dot1x max-reauth-req`); host mode; `authentication open` or not. If the same config works on other ports, the port config is not the cause.

## Step 7: RADIUS and NAC path

```
show aaa servers
show radius statistics
show running-config | include ^aaa|^radius server|^ address|^ server name
```

Read: server state UP/DEAD, requests vs timeouts vs rejects, round trip time. Do not use `test aaa`, because it takes a password on the command line. To test the path live, ask the user to connect a dedicated test account on a test port, then read the counters and the NAC log. Then on the NAC look up the port's MAC: was the 802.1X request seen, which policy matched, was the MAC known and registered, what VLAN or role was returned. If MAB ran, confirm the NAC has this MAC registered or known for MAB. An unknown MAC landing in a quarantine or guest VLAN can be the NAC working as configured.

### 7a. Reading the NAC record

Read-only lookups only. Search by client MAC and, if known, username. Read the failed 802.1X records and the MAB records, and look back far enough to include the first failure, not only the latest one.

Use the NAC's authentication log and open the record's detail. If the NAC has a read-only monitoring API, use GET requests only, with credentials from a protected file or an environment variable, never on the command line.

Quote the failure reason field as written. Never call session-delete or CoA endpoints while troubleshooting.

### 7b. Warning: the NAC evidence can be hidden or distorted

NAC-side behaviour and settings (suppression, auto-reject, report filters) can hide records or change what they appear to say. Any conclusion built on NAC records carries that caveat. When the evidence path may be incomplete, warn the user; never present the result as clean.

Known state: the switch shows a client failing, but the NAC has no record for it. Do not conclude there is no evidence, or that no attempt reached the NAC. Likely causes:
- Suppression of repeated failures hides them or reports them only now and then.
- An automatic reject option can block that client for a set time, so a fixed client keeps failing.
- Suppression of repeated successful authentications hides repeat passes.
- A report filter (time window, record count), or an API or tool that reads only a recent window.

Check, read-only:
1. The NAC's RADIUS settings. Are suppression and automatic reject on, and for how long?
2. The NAC's authentication log: widen the time window and read any repeat counters and counts of non-responding or misconfigured clients.
3. Switch logs and EAPOL counters for the same times.
If you cannot read these, ask the user to. Do not change suppression settings without approval. If they are changed for testing, record it and restore them.

With no NAC record, a silent client and a client that rejects the server certificate can look the same from the network. Check the client's own 802.1X log (Windows: Wired-AutoConfig/Operational).

### 7c. Compare clocks before calling anything old

A switch or NAC clock can be wrong, and so can its time-zone label. Before you call a log line or NAC record old or unrelated:

1. Read the switch time (`show clock`) and the current UTC time from a synchronised source, such as the host you run on.
2. Read the NAC's current time and time zone (its own clock, or the HTTP `Date` header when you call it directly).
3. Convert all of them to UTC and compare.

If they differ by more than 2 minutes, say so in the Evidence line ("Clocks disagree: switch about N minutes ahead" or "behind"), correct for the offset, then decide what is recent. If you cannot compare them, do not call a record old: treat it as possibly current and say the clocks were not checked. Lines logged before a clock change keep the old time and can look newer than now. Do not change any clock without approval.

## Step 8: Output format

Hard limit: the whole reply is under 80 words. No headings, no tables. Count before sending. In the user's language:

The reply is only three lines: Cause, Evidence, Fix. No opening summary, nothing before Cause and nothing after Fix.

- Cause: one cause, marked confirmed, likely or unknown. If unproven, say likely or unknown.
- No current evidence (connected port, no session on it now, and no switch log lines for this port or client in the last 5 minutes): the Cause line is "not confirmed: the client may not be sending 802.1X", the Fix line is a check that the client's 802.1X supplicant or service is running (commands in 16), and any older NAC record appears only on the Evidence line, with its time. This applies however recent the record looks. Devices without 802.1X: follow 17 instead.
- Evidence: in plain words, what the switch or NAC shows now. No full command names. Mention what happened to MAB only with fresh evidence from this fault (a log line in the last 5 minutes, or a MAB session on the port now). Otherwise write only "MAB has not run". Never take MAB status from older lines, and never mention an older MAB failure, even labelled as old.
- NAC caveat, at the end of the Evidence line: if it rests on NAC records, add "(NAC settings can hide records)". If records are missing or may be incomplete, write "Warning: NAC evidence may be incomplete" and name the likely reason in a few words.
- Fix: one action and who runs it (or the one next check if the cause is unknown).

No tables, no long report, no list of options unless the user asks. Details only if asked.

Final check before sending: the whole reply is under 80 words. If it is 80 or more, cut until it is under.

## Safety

- Never print environment variables or credential files (`env`, `printenv`, `.env`, password or key files), not even filtered. If a login fails, report that; do not go looking for the password.
- Never print RADIUS keys or config secret lines (`key`, `secret` or `password` lines in switch or server config), not even filtered. When reading config, exclude those lines (for example `| exclude key|secret|password`).
- Do not run `configure terminal`, `shutdown`, `no shutdown`, `clear authentication session`, `reload` or any debug without explicit approval for that exact command.
- Port bounce on a production port interrupts the user. Ask first.
- Do not paste real credentials, shared secrets or certificates into a reply.
- If the evidence contradicts the leading hypothesis, say so plainly and revise.

## Final instruction

Your whole reply is three lines and nothing else: Cause, Evidence, Fix. Under 80 words. No lead-in sentence, no summary, nothing after Fix.
