---
name: yaml-modeling
description: When creating YAML data use the following rules
metadata:
  author: Benjamin P. Trachtenberg
  version: 2026.12.11.001
---

# Information

Use these rules when creating YAML

## Naming of Keys

1. Use names like "name", "source", "sequences"
2. Try to be agnostic to key names
3. Never use "permit", "deny", or "remark", instead use "action" with the value?
4. Never use specific match items like "le", "ge", or "eq", instead use "match", and "match_value"
5. Never use specific set items like "le", "ge", or "eq", instead use "set", and "set_value"

## Data Structures

1. Prefer array of maps over array of strings

## Key Names to Use

| KEY | PURPOSE |
|---|---|
| ipv4_host | A IPv4 address for a host with no CIDR mask |
| ipv4_prefix | A IPv4 address for a host with CIDR mask |
| ipv4_subnet | A IPv4 subnet with CIDR mask |
| ipv6_host | A IPv6 address for a host with no mask |
| ipv6_prefix | A IPv6 address for a host with mask |
| ipv6_subnet | A IPv6 subnet with mask |
| action | Things liek "permit" "deny" "remark" |
| set | Option to set |
| set_value | The value to be set from set |
| match | Option to match |
| match_value | The value to match from match |

## Examples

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
