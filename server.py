import socket
import threading
import struct
import json

HOST = '::'        # dual-stack bind: all IPv6 + IPv4-mapped
PORT = 8080

def recv_exact(conn, n):
    data = b''
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            raise ConnectionError("Client disconnected")
        data += packet
    return data

def recv_message(conn):
    raw_len = recv_exact(conn, 4)
    msg_len = struct.unpack('!I', raw_len)[0]
    data = recv_exact(conn, msg_len)
    return json.loads(data.decode())

def send_message(conn, message):
    data = json.dumps(message).encode()
    header = struct.pack('!I', len(data))
    conn.sendall(header + data)

def handle_client(conn, addr):
    print(f"[+] Connection from {addr}")
    try:
        while True:
            msg = recv_message(conn)
            print(f"[>] Received: {msg}")
            if msg.get("type") == "echo":
                send_message(conn, {"type": "echo", "payload": msg.get("payload")})
            elif msg.get("type") == "ping":
                send_message(conn, {"type": "pong"})
            else:
                send_message(conn, {"error": "unknown type"})
    except (ConnectionError, json.JSONDecodeError) as e:
        print(f"[!] Disconnected {addr}: {e}")
    finally:
        conn.close()

def main():
    server = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[*] Listening on port {PORT} (dual stack enabled)")

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == '__main__':
    main()
