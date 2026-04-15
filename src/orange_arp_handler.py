from pox.core import core
import pox.openflow.libopenflow_01 as of
from pox.lib.packet.arp import arp
from pox.lib.packet.ethernet import ethernet

log = core.getLogger()

class ArpHandler(object):
    def __init__(self, connection):
        self.connection = connection
        connection.addListeners(self)

        self.arp_table = {}     # IP -> MAC
        self.mac_to_port = {}   # MAC -> Port

    def _handle_PacketIn(self, event):
        packet = event.parsed
        if not packet.parsed:
            return

        # Learn MAC → Port
        self.mac_to_port[packet.src] = event.port

        # ======================
        # ARP HANDLING
        # ======================
        if packet.type == ethernet.ARP_TYPE:
            arp_pkt = packet.payload

            # Learn IP → MAC
            self.arp_table[arp_pkt.protosrc] = arp_pkt.hwsrc
            log.info("Learned: %s -> %s", arp_pkt.protosrc, arp_pkt.hwsrc)

            if arp_pkt.opcode == arp.REQUEST:
                if arp_pkt.protodst in self.arp_table:
                    log.info("Replying to ARP for %s", arp_pkt.protodst)

                    reply = arp()
                    reply.opcode = arp.REPLY
                    reply.hwsrc = self.arp_table[arp_pkt.protodst]
                    reply.hwdst = arp_pkt.hwsrc
                    reply.protosrc = arp_pkt.protodst
                    reply.protodst = arp_pkt.protosrc

                    eth = ethernet()
                    eth.type = ethernet.ARP_TYPE
                    eth.src = reply.hwsrc
                    eth.dst = reply.hwdst
                    eth.payload = reply

                    msg = of.ofp_packet_out()
                    msg.data = eth.pack()
                    msg.actions.append(of.ofp_action_output(port=event.port))
                    self.connection.send(msg)

                    return

        # ======================
        # FORWARDING LOGIC
        # ======================
        if packet.dst in self.mac_to_port:
            out_port = self.mac_to_port[packet.dst]

            # Install flow rule
            msg = of.ofp_flow_mod()
            msg.match = of.ofp_match.from_packet(packet)
            msg.actions.append(of.ofp_action_output(port=out_port))
            msg.idle_timeout = 30
            self.connection.send(msg)

            # Send packet
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.actions.append(of.ofp_action_output(port=out_port))
            self.connection.send(msg)

        else:
            # Flood if unknown
            msg = of.ofp_packet_out()
            msg.data = event.ofp
            msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
            self.connection.send(msg)


def launch():
    def start_switch(event):
        log.info("Switch connected")
        ArpHandler(event.connection)

    core.openflow.addListenerByName("ConnectionUp", start_switch)