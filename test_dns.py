
import socket

server = ("127.0.0.1", 5300)

# payload DNS fake minimal (suffisant pour trigger)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


sock.sendto(
    b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00"
    b"\x06abc123"
    b"\x06local"
    b"\x00"
    b"\x00\x01\x00\x01",
    server
)

print("✅ DNS probe sent")
