import socket
import struct
import json

def send_message(sock, message):
    data = json.dumps(message).encode()
    sock.sendall(struct.pack('!I', len(data)) + data)

def recv_exact(sock, n):
    data = b''
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            raise ConnectionError("Server closed")
        data += packet
    return data

def recv_message(sock):
    raw_len = recv_exact(sock, 4)
    msg_len = struct.unpack('!I', raw_len)[0]
    data = recv_exact(sock, msg_len)
    return json.loads(data.decode())

sock = socket.create_connection(('::1', 8080))  # localhost IPv6
send_message(sock, {"type": "echo", "payload": "hello server"})
print("Response:", recv_message(sock))
sock.close()

