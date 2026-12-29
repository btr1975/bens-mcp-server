# Examples

* Bad

```yaml
---
ntp:
  vrf_name: some_vrf
  source_interface: Loopback0
  ntp_servers:
    - 192.168.1.1
    - 192.168.2.1
```

* Good

```yaml
---
ntp:
  vrf: some_vrf
  source: Loopback0
  servers:
    - ipv4_host: 192.168.1.1
      prefer: false
    - ipv4_host: 192.168.2.1
      prefer: true
```
