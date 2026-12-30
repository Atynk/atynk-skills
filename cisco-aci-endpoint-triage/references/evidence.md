# APIC queries

Generated from `scripts/apic_get.py`. Every request is a GET under `/api/`, after the login POST to `/api/aaaLogin.json`. Each run also reads the controller time from `topSystem`. Paging: 50 records, at most 2 pages; more sets `complete: false`. `not_found` lists requested child classes with no object.

## nodes
Options: none

```
GET /api/class/fabricNode.json
```

## endpoint-mac
Options: --mac

```
GET /api/class/fvCEp.json?rsp-subtree=children&rsp-subtree-class=fvIp,fvRsCEpToPathEp&query-target-filter=eq(fvCEp.mac,"{mac}")
```

## endpoint-ip
Options: --ip

```
GET /api/class/fvIp.json?query-target-filter=eq(fvIp.addr,"{ip}")
GET /api/class/fvCEp.json?query-target-filter=eq(fvCEp.ip,"{ip}")
```

## epg
Options: --tenant --ap --epg

```
GET /api/mo/uni/tn-{tenant}/ap-{ap}/epg-{epg}.json?query-target=self
GET /api/mo/uni/tn-{tenant}/ap-{ap}/epg-{epg}.json?query-target=children&target-subtree-class=fvRsBd,fvRsPathAtt,fvRsDomAtt,fvRsCons,fvRsProv,fvRsConsIf,fvRsProtBy,fvRsSecInherited,fvRsIntraEpg
```

## bd
Options: --tenant --bd

```
GET /api/mo/uni/tn-{tenant}/BD-{bd}.json?query-target=subtree&target-subtree-class=fvBD,fvRsCtx,fvSubnet
```

## vrf
Options: --tenant --vrf

```
GET /api/mo/uni/tn-{tenant}/ctx-{vrf}.json?query-target=subtree&target-subtree-class=fvCtx,vzAny,vzRsAnyToCons,vzRsAnyToProv,vzRsAnyToConsIf
```

## contract
Options: --tenant --contract

```
GET /api/mo/uni/tn-{tenant}/brc-{contract}.json?query-target=subtree&target-subtree-class=vzBrCP,vzSubj,vzRsSubjFiltAtt,vzInTerm,vzOutTerm,vzRsFiltAtt,vzRsSubjGraphAtt
```

## filter
Options: --tenant --filter

```
GET /api/mo/uni/tn-{tenant}/flt-{filter}.json?query-target=subtree&target-subtree-class=vzFilter,vzEntry
```

## zoning-filter
Options: --node --filter-id [--pod]

```
GET /api/mo/topology/pod-1/node-{node}/sys/actrl/filt-{filter-id}.json?query-target=subtree&target-subtree-class=actrlFlt,actrlEntry
```

## tenant-relations
Options: --tenant

```
GET /api/class/fvRsProv.json?query-target-filter=wcard(fvRsProv.dn,"^uni/tn-{tenant}/")
GET /api/class/fvRsCons.json?query-target-filter=wcard(fvRsCons.dn,"^uni/tn-{tenant}/")
```

## domain
Options: --domain [--domain-type]

```
GET /api/mo/uni/phys-{domain}.json?query-target=children&target-subtree-class=infraRsVlanNs,infraRtDomP
```

## vlan-pool
Options: --pool [--alloc]

```
GET /api/mo/uni/infra/vlanns-[{pool}]-static.json?query-target=children&target-subtree-class=fvnsEncapBlk
```

## aaep
Options: --aaep

```
GET /api/mo/uni/infra/attentp-{aaep}.json?query-target=children&target-subtree-class=infraRsDomP,infraRtAttEntP
```

## port
Options: --node --port [--pod]

```
GET /api/mo/topology/pod-1/node-{node}/sys/phys-[{port}].json?query-target=subtree&target-subtree-class=l1PhysIf,ethpmPhysIf,l1RsAttEntityPCons
```

## faults
Options: --tenant --ap --epg

```
GET /api/class/faultInst.json?query-target-filter=wcard(faultInst.dn,"tn-{tenant}/ap-{ap}/epg-{epg}[]/]")
```

## fault-history
Options: --tenant --ap --epg

```
GET /api/class/faultRecord.json?order-by=faultRecord.created|desc&query-target-filter=wcard(faultRecord.affected,"tn-{tenant}/ap-{ap}/epg-{epg}($|/)")
```

## zoning-rules
Options: --scope

```
GET /api/class/actrlRule.json?query-target-filter=eq(actrlRule.scopeId,"{scope}")
```

## Limits

- A simulator has no data path: it cannot show learned endpoints from real hosts, forwarding or drops.
- Class and attribute availability depends on the APIC release. Verified only against APIC 6.1(4h) on the DevNet simulator, 2026-12-28.
- The CiscoDevNet ACI community MCP has write tools and turns off TLS verification. This skill does not use it.
