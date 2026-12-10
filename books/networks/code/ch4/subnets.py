import ipaddress

net = ipaddress.ip_network("192.168.10.0/24")
for sub in net.subnets(prefixlen_diff=3):
    hosts = list(sub.hosts())
    print(sub, " first", hosts[0], " last", hosts[-1], " broadcast", sub.broadcast_address, " hosts", len(hosts))
