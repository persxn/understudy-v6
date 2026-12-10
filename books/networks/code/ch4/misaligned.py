import ipaddress

try:
    ipaddress.ip_network("198.16.8.0/19")
except ValueError as e:
    print("ValueError:", e)
