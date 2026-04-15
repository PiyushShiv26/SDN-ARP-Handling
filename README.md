# ARP Handling in SDN using POX Controller

## Overview
This project demonstrates ARP request and reply handling in a Software Defined Network (SDN) using a POX controller. The controller intercepts ARP packets, performs host discovery, and installs flow rules to enable efficient communication.

---

## Objectives
- Intercept ARP packets using SDN controller
- Generate ARP replies at the controller
- Enable host discovery (IP → MAC mapping)
- Install flow rules for efficient forwarding

---

## Network Topology
Single switch topology:
- 1 switch (s1)
- 3 hosts (h1, h2, h3)

---

## Technologies Used
- Mininet
- POX Controller
- OpenFlow Protocol
- Python

---

## Working Principle

1. Host sends ARP request
2. Switch forwards packet to controller (PacketIn)
3. Controller learns IP-MAC mapping
4. Controller generates ARP reply
5. Flow rules are installed in the switch
6. Subsequent packets are forwarded directly

---

## Results

| Metric | Result |
|------|--------|
| Packet Loss | 0% |
| Latency | ~0.05 ms |
| Throughput | ~25 Gbits/sec |

---

## Screenshots

### Controller Logs
![Controller](Screenshots/controller_logs.png)

### Ping Test
![Ping](Screenshots/ping.png)

### Pingall
![Pingall](Screenshots/pingall.png)

### Throughput (iperf)
![Iperf](Screenshots/iperf.png)

### Flow Table
![Flows](Screenshots/flows.png)

---


# Folder Structure

```bash
SDN-ARP-Handling/
│
├── README.md
├── src/
│   └── orange_arp_handler.py
├── screenshots/
│   ├── controller_logs.png
│   ├── ping.png
│   ├── pingall.png
│   ├── iperf.png
│   ├── flows.png
```

---

## How to Run

### Start Controller
```bash
cd ~/pox
python3 pox.py openflow.of_01 orange_arp_handler
````

### Start Mininet

```bash
sudo mn --topo single,3 --controller=remote
```

### Run Tests

```bash
h1 ping h2
pingall
iperf h1 h2
sh ovs-ofctl dump-flows s1
```

---

## Key Concepts

* Software Defined Networking (SDN)
* Control Plane vs Data Plane
* ARP Protocol
* PacketIn events
* Flow rules (Match-Action)

---

## Key Insight

This implementation follows a **reactive SDN model**, where flow rules are dynamically installed after the first packet is processed by the controller.

---

## Author

Piyush Shiv