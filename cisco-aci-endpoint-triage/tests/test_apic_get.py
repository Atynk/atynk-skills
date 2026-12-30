import importlib.util, os, pathlib, unittest
p = pathlib.Path(__file__).parents[1] / "scripts" / "apic_get.py"
s = importlib.util.spec_from_file_location("h", p); h = importlib.util.module_from_spec(s); s.loader.exec_module(h)

class Guards(unittest.TestCase):
    def test_injection_rejected(self):
        for argv in (["epg", "--tenant", 'a")', "--ap", "b", "--epg", "c"],
                     ["epg", "--tenant", "../x", "--ap", "b", "--epg", "c/d"],
                     ["endpoint-mac", "--mac", "zz"], ["endpoint-ip", "--ip", "999.1.1.1"],
                     ["nodes", "--tenant", "x"], ["contract", "--tenant", "x"]):
            with self.assertRaises(h.Refused, msg=argv):
                h.plan(argv)

    def test_no_password_or_path_option(self):
        for opt in ("--password", "--path", "--url"):
            with self.assertRaises(SystemExit):
                h.plan(["nodes", opt, "x"])

    def test_lab_exception_only_for_sandbox(self):
        os.environ["APIC_LAB_SANDBOX"] = "1"
        try:
            for url in ("https://apic.example.com", "https://sandboxapicdc.cisco.com.evil.test",
                        "http://sandboxapicdc.cisco.com", "https://sandboxapicdc.cisco.com:8443"):
                with self.assertRaises(h.Refused, msg=url):
                    h.build_context(url)
            self.assertTrue(h.build_context("https://sandboxapicdc.cisco.com")[1])
        finally:
            del os.environ["APIC_LAB_SANDBOX"]
        ctx, lab = h.build_context("https://sandboxapicdc.cisco.com")
        self.assertTrue(ctx.check_hostname and not lab)

    def test_write_account_refused(self):
        def fake(roles):
            a = h.Apic("https://x", None)
            a._send = lambda *_: {"imdata": [{"aaaLogin": {"attributes": {"token": "t"}, "children": roles}}]}
            return a
        dom = lambda w: [{"aaaUserDomain": {"attributes": {"name": "all", "rolesR": "admin", "rolesW": w}}}]
        for roles in (dom("admin"), []):
            with self.assertRaises(h.Refused):
                fake(roles).login("u", "p", False)
        fake(dom("")).login("u", "p", False)

    def test_truncation_is_flagged(self):
        a = h.Apic("https://x", None)
        a._send = lambda *_: {"totalCount": "500", "imdata": [{"fvTenant": {"attributes": {}}}] * 50}
        items, total = a.get("class/fvTenant.json", {})
        self.assertEqual((len(items), total), (100, 500))

    def test_missing_link_is_named(self):
        q = {"target-subtree-class": "infraRsVlanNs,infraRtDomP"}
        self.assertEqual(h.not_found(q, [{"infraRsVlanNs": {"attributes": {}}}]), ["infraRtDomP"])

    def test_every_reason_is_quoted(self):
        two = ("configQual:invalid-path,invalid-vlan, configSt:failed-to-apply, debugMessage:invalid-vlan: vlan-9 "
               ":Either A, or B;invalid-path: Either C;, temporaryError:no")
        new = "configQual (New: invalid-path), debugMessage (New: invalid-path: Interface does not exist;)"
        def f(change, lc="raised", kind="config"):
            return {"faultInst": {"attributes": {"changeSet": change, "lc": lc, "type": kind}}}
        self.assertEqual(h.must_quote([f(two)]),
                         "invalid-vlan: vlan-9 :Either A, or B; invalid-path: Either C")
        self.assertEqual(h.must_quote([f(new), f(new)]), "invalid-path: Interface does not exist")
        self.assertEqual(h.must_quote([f(two, lc="retaining"), f("dropRate:5", kind="operational")]), "")
        self.assertEqual(h.must_quote([f("configQual:invalid-vlan, configSt:failed-to-apply")]), "invalid-vlan")

if __name__ == "__main__":
    unittest.main()
