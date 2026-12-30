#!/usr/bin/env python3
"""Read-only APIC helper: named GET queries only. Python 3.9+, standard library only.

The only non-GET request is the login POST (/api/aaaLogin.json).
Settings (environment): APIC_URL (https://host), APIC_USER, APIC_PASSWORD_FILE
(mode 600) or an interactive prompt, APIC_CA_FILE (optional private CA),
APIC_LAB_SANDBOX=1 (lab exception, only for the public DevNet Always-On sandbox).
There is deliberately no password argument and no free-form path argument.
"""
import argparse, datetime, getpass, json, os, re, socket, ssl, stat, sys, time
import urllib.error, urllib.parse, urllib.request

SANDBOX_HOST = "sandboxapicdc.cisco.com"
TIMEOUT, PAGE_SIZE, MAX_PAGES = 10, 50, 2

NAME = r"[A-Za-z0-9_.:-]{1,64}"
ARGS = {  # argument -> allowed pattern
    "tenant": NAME, "ap": NAME, "epg": NAME, "bd": NAME, "vrf": NAME,
    "contract": NAME, "filter": NAME, "domain": NAME, "pool": NAME, "aaep": NAME,
    "domain-type": r"phys|l3dom", "alloc": r"static|dynamic",
    "mac": r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}",
    "ip": r"(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)",
    "node": r"[1-9]\d{0,3}", "pod": r"[1-9]\d?", "port": r"eth\d{1,3}/\d{1,3}(?:/\d{1,2})?",
    "scope": r"\d{1,10}", "filter-id": r"\d{1,10}|implicit|implarp",
}
DEFAULTS = {"pod": "1", "domain-type": "phys", "alloc": "static"}

def _mo(dn, classes=None, target="subtree"):
    path = "mo/%s.json" % urllib.parse.quote(dn, safe="/-_.:[]")
    q = {"query-target": target}
    if classes:
        q["target-subtree-class"] = classes
    return path, q

def _cls(name, flt=None, **extra):
    q = dict(extra)
    if flt:
        q["query-target-filter"] = flt
    return "class/%s.json" % name, q

EPG = "uni/tn-{tenant}/ap-{ap}/epg-{epg}"
EPGKEY = "tn-{tenant}/ap-{ap}/epg-{epg}"

# name -> (required args, optional args, list of requests)
QUERIES = {
    "nodes": ([], [], lambda a: [_cls("fabricNode")]),
    "endpoint-mac": (["mac"], [], lambda a: [_cls("fvCEp", 'eq(fvCEp.mac,"%s")' % a["mac"].upper(),
                     **{"rsp-subtree": "children", "rsp-subtree-class": "fvIp,fvRsCEpToPathEp"})]),
    "endpoint-ip": (["ip"], [], lambda a: [_cls("fvIp", 'eq(fvIp.addr,"%s")' % a["ip"]),
                     _cls("fvCEp", 'eq(fvCEp.ip,"%s")' % a["ip"])]),
    "epg": (["tenant", "ap", "epg"], [], lambda a: [
        _mo(EPG.format(**a), target="self"),
        _mo(EPG.format(**a), "fvRsBd,fvRsPathAtt,fvRsDomAtt,fvRsCons,fvRsProv,fvRsConsIf,"
                             "fvRsProtBy,fvRsSecInherited,fvRsIntraEpg", "children")]),
    "bd": (["tenant", "bd"], [], lambda a: [_mo("uni/tn-{tenant}/BD-{bd}".format(**a), "fvBD,fvRsCtx,fvSubnet")]),
    "vrf": (["tenant", "vrf"], [], lambda a: [_mo("uni/tn-{tenant}/ctx-{vrf}".format(**a),
            "fvCtx,vzAny,vzRsAnyToCons,vzRsAnyToProv,vzRsAnyToConsIf")]),
    "contract": (["tenant", "contract"], [], lambda a: [_mo("uni/tn-{tenant}/brc-{contract}".format(**a),
            "vzBrCP,vzSubj,vzRsSubjFiltAtt,vzInTerm,vzOutTerm,vzRsFiltAtt,vzRsSubjGraphAtt")]),
    "filter": (["tenant", "filter"], [], lambda a: [_mo("uni/tn-{tenant}/flt-{filter}".format(**a), "vzFilter,vzEntry")]),
    "zoning-filter": (["node", "filter-id"], ["pod"], lambda a: [_mo(
            "topology/pod-{pod}/node-{node}/sys/actrl/filt-{filter-id}".format(**a), "actrlFlt,actrlEntry")]),
    "tenant-relations": (["tenant"], [], lambda a: [
            _cls(c, 'wcard(%s.dn,"^uni/tn-%s/")' % (c, a["tenant"])) for c in ("fvRsProv", "fvRsCons")]),
    "domain": (["domain"], ["domain-type"], lambda a: [_mo("uni/{domain-type}-{domain}".format(**a),
            "infraRsVlanNs,infraRtDomP", "children")]),
    "vlan-pool": (["pool"], ["alloc"], lambda a: [_mo("uni/infra/vlanns-[{pool}]-{alloc}".format(**a),
            "fvnsEncapBlk", "children")]),
    "aaep": (["aaep"], [], lambda a: [_mo("uni/infra/attentp-{aaep}".format(**a),
            "infraRsDomP,infraRtAttEntP", "children")]),
    "port": (["node", "port"], ["pod"], lambda a: [_mo(
            "topology/pod-{pod}/node-{node}/sys/phys-[{port}]".format(**a),
            "l1PhysIf,ethpmPhysIf,l1RsAttEntityPCons")]),
    "faults": (["tenant", "ap", "epg"], [], lambda a: [_cls("faultInst",
            'wcard(faultInst.dn,"%s[]/]")' % EPGKEY.format(**a))]),
    "fault-history": (["tenant", "ap", "epg"], [], lambda a: [_cls("faultRecord",
            'wcard(faultRecord.affected,"%s($|/)")' % EPGKEY.format(**a),
            **{"order-by": "faultRecord.created|desc"})]),
    "zoning-rules": (["scope"], [], lambda a: [_cls("actrlRule", 'eq(actrlRule.scopeId,"%s")' % a["scope"])]),
}

COMMON = ["dn", "name", "tDn", "state", "stateQual"]
KEEP = {
    "fabricNode": ["id", "name", "role", "fabricSt", "version"],
    "fvCEp": ["mac", "ip", "encap", "lcC", "modTs"], "fvIp": ["addr", "modTs"],
    "fvRsCEpToPathEp": ["lcC", "modTs"],
    "fvAEPg": ["pcTag", "scope", "pcEnfPref", "prefGrMemb"],
    "fvRsPathAtt": ["encap", "mode"], "fvBD": ["unkMacUcastAct", "unicastRoute", "arpFlood"],
    "fvSubnet": ["ip", "scope"], "fvCtx": ["pcEnfPref", "pcEnfDir", "pcTag", "scope"],
    "vzAny": ["prefGrMemb", "matchT"], "vzBrCP": ["scope"], "vzSubj": ["revFltPorts"],
    "vzRsSubjFiltAtt": ["action"], "vzFilter": ["fwdId", "revId"],
    "actrlFlt": ["id"], "actrlEntry": ["etherT", "prot", "sFromPort", "sToPort", "dFromPort", "dToPort"], "vzRsFiltAtt": ["action"],
    "vzEntry": ["etherT", "prot", "sFromPort", "sToPort", "dFromPort", "dToPort", "stateful", "tcpRules"],
    "fvnsEncapBlk": ["from", "to", "allocMode"],
    "l1PhysIf": ["adminSt", "mode"], "ethpmPhysIf": ["operSt", "operStQual", "lastLinkStChg", "allowedVlans"],
    "faultInst": ["code", "type", "severity", "lc", "created", "lastTransition", "changeSet", "descr"],
    "faultRecord": ["code", "severity", "created", "affected", "changeSet", "ind"],
    "actrlRule": ["sPcTag", "dPcTag", "fltId", "action", "direction", "prio", "operSt", "scopeId"],
}

class Refused(Exception):
    pass

def build_context(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username or u.path not in ("", "/") or u.query:
        raise Refused("APIC_URL must be https://host with no path or credentials")
    if os.environ.get("APIC_LAB_SANDBOX") == "1":
        if u.hostname != SANDBOX_HOST or u.port not in (None, 443):
            raise Refused("APIC_LAB_SANDBOX is allowed only for " + SANDBOX_HOST)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx, True
    return ssl.create_default_context(cafile=os.environ.get("APIC_CA_FILE") or None), False

def read_password():
    path = os.environ.get("APIC_PASSWORD_FILE")
    if path:
        if os.name == "posix" and stat.S_IMODE(os.stat(path).st_mode) & 0o077:
            raise Refused("APIC_PASSWORD_FILE must be readable by you only (chmod 600)")
        with open(path, encoding="utf-8") as f:
            return f.read().rstrip("\r\n")
    if sys.stdin.isatty():
        return getpass.getpass("APIC password: ")
    raise Refused("no password source: set APIC_PASSWORD_FILE")

def write_roles(login):
    """Write roles listed in the login response, per security domain."""
    found, seen = [], False
    for child in login.get("children", []):
        dom = child.get("aaaUserDomain")
        if dom:
            seen = True
            attr = dom.get("attributes", {})
            roles = [r for r in attr.get("rolesW", "").split(",") if r]
            found += ["%s:%s" % (attr.get("name"), r) for r in roles]
    return seen, found

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None

class Apic:
    def __init__(self, url, ctx):
        self.base = url.rstrip("/") + "/api/"
        self.opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), NoRedirect)
        self.token = None

    def _send(self, path, data=None):
        req = urllib.request.Request(self.base + path, data=data)
        if self.token:
            req.add_header("Cookie", "APIC-cookie=" + self.token)
        for attempt in (1, 2):
            try:
                with self.opener.open(req, timeout=TIMEOUT) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code >= 500 and attempt == 1 and data is None:
                    time.sleep(2); continue
                try:
                    err = json.load(e)["imdata"][0]["error"]["attributes"]
                    detail = "APIC %s: %s" % (err.get("code"), err.get("text", "")[:200])
                except Exception:
                    detail = "no APIC error body"
                raise Refused("HTTP %s, %s. Stop; do not retry with other credentials." % (e.code, detail))
            except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
                reason = getattr(e, "reason", e)
                if isinstance(reason, ssl.SSLError):
                    raise Refused("TLS verification failed: %s" % reason)
                if attempt == 1 and data is None:
                    continue
                raise Refused("cannot reach APIC: %s" % reason)

    def login(self, user, password, lab):
        body = json.dumps({"aaaUser": {"attributes": {"name": user, "pwd": password}}}).encode()
        item = self._send("aaaLogin.json", body)["imdata"][0]
        if "aaaLogin" not in item:
            raise Refused("login failed")
        login = item["aaaLogin"]
        seen, writes = write_roles(login)
        if not lab and (not seen or writes):
            raise Refused("account is not provably read-only (write roles: %s). Use a read-only APIC user."
                          % (", ".join(writes) or "not reported"))
        self.token = login["attributes"]["token"]
        return login["attributes"].get("version")

    def get(self, path, params):
        items, total = [], 0
        for page in range(MAX_PAGES):
            q = dict(params, page=page, **{"page-size": PAGE_SIZE})
            d = self._send(path + "?" + urllib.parse.urlencode(q))
            data = d.get("imdata")
            if data is None or any("error" in x for x in data):
                raise Refused("APIC returned an error object; evidence unavailable")
            total = int(d.get("totalCount", len(data)))
            items += data
            if len(items) >= total or not data:
                break
        return items, total

def trim(obj):
    (cls, body), = obj.items()
    attr = body.get("attributes", {})
    out = {"class": cls}
    for k in COMMON + KEEP.get(cls, []):
        if attr.get(k) not in (None, ""):
            out[k] = attr[k]
    if body.get("children"):
        out["children"] = [trim(c) for c in body["children"]]
    return out

def classes_in(items):
    found = set()
    for obj in items:
        for cls, body in obj.items():
            found.add(cls)
            found |= classes_in(body.get("children", []))
    return found

def not_found(params, items):
    """Requested child classes with no object, so that a missing link is explicit."""
    asked = params.get("target-subtree-class") or params.get("rsp-subtree-class") or ""
    have = classes_in(items)
    return [c for c in asked.split(",") if c and c not in have]

def reasons(attr):
    """Every reason a configuration fault states, text unchanged."""
    change, descr = attr.get("changeSet", ""), attr.get("descr", "")
    m = (re.search(r"debugMessage:(.*?)(?=, [A-Za-z]+(?::| \()|$)", change, re.S)
         or re.search(r"debugMessage \((?:Old: .*?, )?New: (.*?)\)(?=, [A-Za-z]+(?::| \()|$)", change, re.S)
         or re.search(r"debug message: (.*)$", descr, re.S))
    found = [r.strip() for r in m.group(1).split(";") if r.strip()] if m else []
    codes = re.search(r"configQual(?::| \((?:Old: .*?, )?New: )(.*?)(?=\)|, [A-Za-z]+(?::| \()|$)", change)
    for code in (codes.group(1).split(",") if codes else []):
        if code.strip() and not any(r.startswith(code.strip()) for r in found):
            found.append(code.strip())
    return found

def must_quote(items):
    """All reasons of all current configuration faults, each listed once."""
    out = []
    for i in items:
        a = i.get("faultInst", {}).get("attributes", {})
        if a.get("type") == "config" and a.get("lc") in ("raised", "soaking", "raised-clearing"):
            out += [r for r in reasons(a) if r not in out]
    return "; ".join(out)

def plan(argv):
    p = argparse.ArgumentParser(description="Read-only APIC queries", allow_abbrev=False)
    p.add_argument("query", choices=sorted(QUERIES))
    for a in ARGS:
        p.add_argument("--" + a)
    p.add_argument("--dry-run", action="store_true", help="print the GET paths, do not connect")
    ns = vars(p.parse_args(argv))
    req, opt, build = QUERIES[ns["query"]]
    vals = {}
    for a in ARGS:
        v = ns[a.replace("-", "_")]
        if v is not None and a not in req + opt:
            raise Refused("--%s does not apply to %s" % (a, ns["query"]))
        if v is None and a in req:
            raise Refused("--%s is required" % a)
        if a in req + opt:
            v = v if v is not None else DEFAULTS[a]
            if not re.fullmatch(ARGS[a], v):
                raise Refused("invalid value for --%s" % a)
            vals[a] = v
    return ns, build(vals)

def main(argv=None):
    try:
        ns, requests = plan(sys.argv[1:] if argv is None else argv)
        if ns["dry_run"]:
            for path, q in requests:
                print("GET /api/%s?%s" % (path, urllib.parse.unquote(urllib.parse.urlencode(q))))
            return 0
        url = os.environ.get("APIC_URL", "")
        ctx, lab = build_context(url)
        user = os.environ.get("APIC_USER") or ""
        if not user:
            raise Refused("set APIC_USER")
        apic = Apic(url, ctx)
        version = apic.login(user, read_password(), lab)
        top, _ = apic.get(*_cls("topSystem", 'eq(topSystem.role,"controller")'))
        now = top[0]["topSystem"]["attributes"].get("currentTime") if top else None
        results, complete, missing, raw = [], True, [], []
        for path, q in requests:
            items, total = apic.get(path, q)
            complete = complete and len(items) >= total
            results += [trim(i) for i in items]
            raw += items
            missing += not_found(q, items) if len(items) >= total else []
        out = {"query": ns["query"], "apic_version": version, "apic_time": now,
               "host_time_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "complete": complete, "count": len(results), "not_found": missing, "items": results}
        quote = must_quote(raw) if ns["query"] == "faults" else ""
        if quote:
            out = dict({"must_quote": quote,
                        "must_quote_rule": "Put all of must_quote, unchanged and in double quotes, in the Cause line."},
                       **out)
        if lab:
            out["warning"] = "LAB EXCEPTION: certificate not verified (public sandbox only); account not checked"
        print(json.dumps(out, indent=1))
        return 0
    except Refused as e:
        print(json.dumps({"error": str(e), "evidence": "unavailable"}))
        return 2
    except (OSError, ValueError, KeyError, IndexError) as e:
        print(json.dumps({"error": type(e).__name__, "evidence": "unavailable"}))
        return 2

if __name__ == "__main__":
    sys.exit(main())
