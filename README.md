# TCPEchoServer

A multithreaded TCP client-server application implemented in Python using the Berkeley Socket API.

The project implements a lightweight application-layer protocol over TCP using JSON messages with a fixed-size length header. It demonstrates socket programming, thread-per-connection concurrency, dual-stack IPv4/IPv6 networking and application-layer message framing.

---

## Features

* TCP client-server communication
* Dual-stack IPv4/IPv6 server
* Thread-per-connection concurrency model
* Length-prefixed message framing
* JSON serialization
* Persistent client connections
* Interactive command-line client
* Request-response protocol (`ping` / `echo`)

---

## Project Structure

```text
.
├── server.py
└── interactive_client.py
```

| File                    | Description                                                                               |
| ----------------------- | ----------------------------------------------------------------------------------------- |
| `server.py`             | Creates the listening socket, accepts incoming client connections and processes requests. |
| `interactive_client.py` | Interactive TCP client for sending protocol messages to the server.                       |

---

# Architecture

```text
                    Client
                       │
        socket.create_connection()
                       │
                TCP Connection
                       │
                       ▼
              Listening Socket
             AF_INET6 | Port 8080
                       │
                    accept()
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
   Worker Thread               Worker Thread
   Client Socket A             Client Socket B
         │                           │
    recv_message()             recv_message()
         │                           │
    Request Handler            Request Handler
         │                           │
    send_message()             send_message()
```

The listening socket accepts incoming TCP connections and remains dedicated to accepting new clients. Each accepted connection is assigned to an independent worker thread responsible for the lifetime of that client session.

---

# Protocol Specification

Communication is performed using UTF-8 encoded JSON messages.

Each message is transmitted as:

```text
+----------------+----------------------+
| 4-byte Length  | JSON Payload (bytes) |
+----------------+----------------------+
```

The 4-byte header stores the payload length as an unsigned 32-bit integer encoded in network byte order (big-endian).

This framing protocol allows the receiver to determine the exact payload size before reading the message body.

### Supported Requests

| Request                           | Description          |
| --------------------------------- | -------------------- |
| `{"type":"ping"}`                 | Health check request |
| `{"type":"echo","payload":"..."}` | Echo request         |

### Server Responses

| Response                          | Description             |
| --------------------------------- | ----------------------- |
| `{"type":"pong"}`                 | Reply to a ping request |
| `{"type":"echo","payload":"..."}` | Echoed payload          |
| `{"error":"unknown type"}`        | Unsupported request     |

---

# Implementation

## Socket Creation

The server creates an IPv6 TCP socket (`AF_INET6`, `SOCK_STREAM`) and enables dual-stack operation by disabling the `IPV6_V6ONLY` socket option. A single listening socket therefore accepts both IPv6 clients and IPv4-mapped IPv6 clients.

---

## Connection Handling

The listening socket accepts incoming client connections using `accept()`.

Each accepted connection is processed in a dedicated daemon worker thread while the listening socket immediately resumes accepting additional connections.

This implementation follows a thread-per-connection concurrency model.

---

## Message Framing

TCP provides a continuous byte stream and does not preserve application message boundaries.

To reconstruct complete application messages, every outgoing payload is prefixed with a fixed-size 4-byte header containing the payload length.

The receiver:

1. Reads the 4-byte header.
2. Decodes the payload length.
3. Reads exactly *N* bytes from the socket.
4. Deserializes the JSON payload.

The helper function `recv_exact()` guarantees that the requested number of bytes has been received before parsing the payload.

---

## Serialization

Application messages are serialized to UTF-8 encoded JSON prior to transmission and reconstructed after reception.

This separates the application protocol from the underlying transport layer.

---

# Running

Start the server:

```bash
python3 server.py
```

Start the client:

```bash
python3 interactive_client.py
```

Example session:

```text
>> ping
<< {'type': 'pong'}

>> echo Hello World
<< {'type': 'echo', 'payload': 'Hello World'}

>> exit
```

---

# Design Decisions

| Decision                | Rationale                                                 |
| ----------------------- | --------------------------------------------------------- |
| TCP                     | Reliable, ordered delivery of request-response messages   |
| JSON                    | Human-readable application protocol                       |
| Length-prefixed framing | Correct reconstruction of messages over a TCP byte stream |
| Thread-per-connection   | Independent client sessions with simple concurrency       |
| Dual-stack IPv6 socket  | Single implementation supporting both IPv4 and IPv6       |

---

# Limitations

* No TLS encryption
* No client authentication
* No graceful server shutdown
* Thread-per-connection architecture is not intended for high connection counts
* Intended for local experimentation and learning rather than Internet-facing deployment


