# Key Naming

1. Use names like "name", "source", "sequences"
2. Try to be agnostic to key names
3. Never use "permit", "deny", or "remark", instead use "action" with the value?
4. Never use specific match items like "le", "ge", or "eq", instead use "match", and "match_value"
5. Never use specific set items like "le", "ge", or "eq", instead use "set", and "set_value"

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
