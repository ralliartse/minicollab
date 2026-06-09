from twisted.names import dns, server
from twisted.internet import reactor, defer
from twisted.names.common import ResolverBase
from twisted.names.dns import DNSDatagramProtocol

from dns_logger import save_dns_request

class CollaboratorResolver(ResolverBase):

    def __init__(self):
        self.last_client_ip = "unknown"

    def set_client_ip(self, ip):
        self.last_client_ip = ip

    def _lookup(self, name, cls, type, timeout):
        query_name = name.name.decode().rstrip(".")

        print(f"🔥 DNS HIT from {self.last_client_ip} → {query_name}")

        # ✅ log the request
        save_dns_request(query_name, self.last_client_ip)

        answers = []

        if type == dns.A:
            answers.append(
                dns.RRHeader(
                    name=name,
                    type=dns.A,
                    cls=dns.IN,
                    ttl=60,
                    payload=dns.Record_A("127.0.0.1")
                )
            )

        return defer.succeed((answers, [], []))

class LoggingDNSProtocol(DNSDatagramProtocol):

    def datagramReceived(self, data, addr):
        client_ip, _ = addr
        try:
            print(f"🔥 DNS HIT from {client_ip} (raw packet)")
            # extract the dns query
            query_name = self.extract_query_name(data)
            # ✅ log the DNS request
            save_dns_request(query_name, client_ip)

        except Exception as e:
            print("❌ DNS log error:", e)

        # ✅ IMPORTANT → laisser Twisted continuer
        return super().datagramReceived(data, addr)
    
    
    def extract_query_name(self, data):
        try:
            i = 12  # skip header
            labels = []

            while i < len(data):
                length = data[i]

                # end of query name
                if length == 0:
                    break

                # ✅ compression pointer (11000000 = 0xC0)
                if (length & 0xC0) == 0xC0:
                    return "compressed-name"

                # protection
                if length > 63:
                    return "invalid-label"

                i += 1

                if i + length > len(data):
                    return "truncated"

                label = data[i:i+length].decode(errors="ignore")
                labels.append(label)

                i += length

            if labels:
                return ".".join(labels)
            else:
                return "unknown-query"

        except Exception:
            return "parse-error"



def setup_dns():
    resolver = CollaboratorResolver()

    factory = server.DNSServerFactory(clients=[resolver])

    protocol = LoggingDNSProtocol(factory, resolver)

    PORT = 5300

    reactor.listenUDP(PORT, protocol, interface="127.0.0.1")

    print(f"✅ DNS server running on 127.0.0.1:{PORT}")

    reactor.run()

