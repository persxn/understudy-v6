---
title: The plan of this guide
---

# Computer networks, from bits on a wire to running a network

**The promise.** You know Class X maths: powers, place value, a little binary. By the end you can design an
addressing plan, build and break virtual networks, capture and read real traffic, and troubleshoot like a network
administrator (CCNA-level skills: VLANs, STP, OSPF, ACLs, NAT), and you can explain *why* each rule exists.

**The running story: the school network.** Your school is opening three new buildings (a lab block, a library and
an office), each with its own number of devices. You are the one who has to make them talk to each other, to the
internet, and never to the wrong place.

| # | Chapter | After it, you can… |
|---|---|---|
| 1 | Two computers, one cable | send bits between two machines and say what each one sees |
| 2 | Layers: who does what | place any network problem in the right layer, and know why layers exist |
| 3 | Frames and switches | read an Ethernet frame and predict what a switch does with it |
| **4** | **Addresses and subnets (this pilot)** | **read any address as one bar, N \| S \| H, and plan subnets and variable-size blocks by hand** |
| 5 | Routing: finding the way | read and build routing tables, and trace a packet across routers |
| 6 | TCP and UDP | follow a connection from handshake to close, and explain retransmission timers |
| 7 | DNS, DHCP and the services you never see | trace a name to an address and a laptop to its settings |
| 8 | Capturing traffic | capture and read your own traffic with Wireshark and tcpdump |
| 9–11 | VLANs, OSPF, ACLs and NAT | the administrator's toolkit, in virtual labs |
| 12 | Troubleshooting | a method that finds the fault, on networks broken on purpose |
| 13–14 | Wi-Fi; outage files | radio networks; real outages retold, and how to make them not happen |

**Versions and tools:** Python 3.13's `ipaddress` module checks every address calculation in this pilot
(run on 10 December 2026). Later chapters use virtual labs (GNS3 or Containerlab) and Wireshark.
