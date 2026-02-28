import socket
import struct
import json

def send_message(sock, message):
    data = json.dumps(message).encode()
    header = struct.pack('!I', len(data))
    sock.sendall(header + data)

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

def main():
    sock = socket.create_connection(('::1', 8080))
    print("Connected to server. Type 'ping', 'echo <text>', or 'exit'.")

    try:
        while True:
            line = input(">> ").strip()
            if line == "exit":
                break
            elif line == "ping":
                send_message(sock, {"type": "ping"})
            elif line.startswith("echo "):
                payload = line[5:]
                send_message(sock, {"type": "echo", "payload": payload})
            else:
                print("Unknown command.")
                continue

            reply = recv_message(sock)
            print("<<", reply)

    except Exception as e:
        print("Error:", e)
    finally:
        sock.close()

if __name__ == '__main__':
    main()

