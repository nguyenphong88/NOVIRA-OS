"""CONNECT to the approved Zalo endpoints inside a private network namespace."""
import os
import socket
import socketserver
import ssl
import struct
import subprocess
import sys
import threading

# Observed during pre-login on the pinned PC build. QR appeared as a denied
# CONNECT only after the first two origins were available. No wildcard.
LOGIN = ('wpa.zaloapp.com', 'stc-chat.zdn.vn', 'qr-id.zaloapp.com')
# Literal candidates in the installed 26.11.12 assets. Only check on demand.
# Never trust a suffix, server-supplied redirect, dev, telemetry or update host.
SERVICES = ('vlogin.zaloapp.com', 'id.zalo.me', 'zwid.api.zalo.me',
            'api.zaloapp.com', 'srv.zaloapp.com', 'chat.zalo.me',
            'aextra-wpa.chat.zalo.me', 'zimsg.chat.zalo.me',
            'files-wpa.zaloapp.com', 'zfml.chat.zalo.me', 'media.zalo.me',
            'f6-group-zf.zdn.vn', 'f27-group-zfr.zdn.vn')
ORIGINS = LOGIN + SERVICES
LIMIT = 16384
SLOTS = 16
# The last slot is exclusively a stop signal. Never send application data on it.
END = (SLOTS - 1, 0, b'')
# One bit on the final frame. Rejected names never leave the namespace.
DENIED_END = (SLOTS - 1, 1, b'')
HEADER = struct.Struct('!BBH')


def exact(read, n):
    data = bytearray()
    while len(data) < n:
        chunk = read(n - len(data))
        if not chunk:
            raise EOFError
        data.extend(chunk)
    return bytes(data)


class Link:
    def __init__(self, channel):
        self.lock = threading.Lock()
        if isinstance(channel, socket.socket):
            self.read = channel.recv
            self.send = channel.sendall
        else:
            self.read = lambda n: os.read(0, n)
            self.send = self.write

    @staticmethod
    def write(data):
        while data:
            n = os.write(1, data)
            if n <= 0:
                raise EOFError
            data = data[n:]

    def put(self, slot, origin, data):
        if not 0 <= slot < SLOTS or not 0 <= origin < len(ORIGINS) or len(data) > LIMIT:
            raise ValueError('Frame')
        with self.lock:
            self.send(HEADER.pack(slot, origin, len(data)) + data)

    def get(self):
        slot, origin, n = HEADER.unpack(exact(self.read, HEADER.size))
        if slot >= SLOTS or origin >= len(ORIGINS) or n > LIMIT:
            raise ValueError('Frame')
        return slot, origin, exact(self.read, n)


def hello_size(header):
    if len(header) != 5 or header[:3] not in (b'\x16\x03\x01', b'\x16\x03\x03'):
        raise ValueError('Expected TLS')
    length = int.from_bytes(header[3:], 'big')
    if not 40 <= length <= LIMIT - 5:
        raise ValueError('Hello size')
    return length


def matches(hello, origin):
    """Let OpenSSL check just the ClientHello. Never complete a server handshake."""
    if (not 0 <= origin < len(ORIGINS) or hello_size(hello[:5]) != len(hello) - 5
            or hello[5] != 1 or int.from_bytes(hello[6:9], 'big') != len(hello) - 9):
        return False
    names = []

    def name(*args):
        names.append(args[1])
        return ssl.ALERT_DESCRIPTION_ACCESS_DENIED

    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.sni_callback = name
    buf = ssl.MemoryBIO()
    stream = ctx.wrap_bio(buf, ssl.MemoryBIO(), server_side=True)
    buf.write(hello)
    try:
        stream.do_handshake()
    except ssl.SSLError:
        return names == [ORIGINS[origin]]
    return False


LOCAL = ('127.0.0.1', 18881)
ALLOWED = tuple(f'CONNECT {host}:443 HTTP/1.1'.encode() for host in ORIGINS)
streams = {}
lock = threading.Lock()
closed = threading.Event()


def request_origin(header):
    if (len(header) > 4096 or not header.endswith(b'\r\n\r\n')
            or header.count(b'\r\n\r\n') != 1):
        raise ValueError('Header')
    return ALLOWED.index(header.split(b'\r\n', 1)[0])


def responses(link):
    try:
        while True:
            slot, origin, data = link.get()
            with lock:
                pair = streams.get(slot)
                if pair is None or pair[0] != origin:
                    continue
                peer = pair[1]
                if not data:
                    del streams[slot]
            try:
                if data:
                    peer.sendall(data)
                else:
                    peer.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
    except (OSError, ValueError, EOFError):
        closed.set()
        with lock:
            for _, peer in streams.values():
                try:
                    peer.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass



class Client(socketserver.BaseRequestHandler):
    def handle(self):
        conn = self.request
        conn.settimeout(15)
        slot = None
        try:
            header = bytearray()
            while not header.endswith(b'\r\n\r\n') and len(header) <= 4096:
                header.extend(exact(conn.recv, 1))
            try:
                origin = request_origin(bytes(header))
            except ValueError:
                self.server.denied.set()
                conn.sendall(b'HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n')
                return
            if closed.is_set():
                return
            conn.sendall(b'HTTP/1.1 200 Connection Established\r\n\r\n')
            packet = exact(conn.recv, 5)
            packet += exact(conn.recv, hello_size(packet))
            if not matches(packet, origin):
                return
            with lock:
                slot = next((n for n in range(SLOTS - 1) if n not in streams), None)
                if slot is None:
                    return
                streams[slot] = (origin, conn)

            self.server.link.put(slot, origin, packet)
            # An idle WebSocket is still part of the session. Revocation
            # closes the channel and responses() wakes idle readers.
            conn.settimeout(5)
            while not closed.is_set():
                try:
                    data = conn.recv(LIMIT)
                except socket.timeout:
                    continue
                if not data:
                    return
                with lock:
                    if streams.get(slot) != (origin, conn):
                        return
                    self.server.link.put(slot, origin, data)
        except (OSError, ValueError, EOFError):
            return
        finally:
            with lock:
                if slot is not None and streams.get(slot) == (origin, conn) and not closed.is_set():
                    try:
                        self.server.link.put(slot, origin, b'')
                    except OSError:
                        closed.set()


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    # Bound even clients still sending their CONNECT line.
    slots = threading.BoundedSemaphore(32)

    def process_request(self, request, address):
        if not self.slots.acquire(False):
            return self.shutdown_request(request)
        try:
            super().process_request(request, address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()

    def handle_error(self, request, client_address):
        pass


def main():
    if os.getuid() == 0 or {i[1] for i in socket.if_nameindex()} != {'lo'}:
        return 1
    link = Link(None)
    with Server(LOCAL, Client) as server:
        server.link = link
        server.denied = threading.Event()
        threading.Thread(target=responses, args=(link,), daemon=True).start()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            return subprocess.call(sys.argv[1:], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, close_fds=True)
        finally:
            server.shutdown()
            if not closed.is_set():
                try:
                    link.put(*(DENIED_END if server.denied.is_set() else END))
                except OSError:
                    pass


if __name__ == '__main__':
    sys.exit(main())
