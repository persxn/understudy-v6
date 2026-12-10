import ipaddress, math

need = {"D": 8000, "A": 4000, "C": 4000, "B": 2000}
start = ipaddress.ip_address("198.16.0.0")
for name, hosts in sorted(need.items(), key=lambda kv: -kv[1]):       # biggest first
    host_bits = math.ceil(math.log2(hosts + 2))
    block = ipaddress.ip_network(f"{start}/{32 - host_bits}")
    print(f"{name} needs {hosts}: {host_bits} host bits -> {block}  {block.network_address} - {block.broadcast_address}")
    start = block.broadcast_address + 1
