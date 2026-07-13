import os
import socket
import ssl
import time

SERVER = os.getenv("TWITCH_SERVER", "irc.chat.twitch.tv")
PORT = int(os.getenv("TWITCH_PORT", "6697"))  # TLS
NICK = os.getenv("TWITCH_NICK", "").strip()
TOKEN = os.getenv("TWITCH_TOKEN", "").strip()
CHANNELS = [c.strip() for c in os.getenv("TWITCH_CHANNELS", "").split(",") if c.strip()]

RECONNECT_DELAY = int(os.getenv("RECONNECT_DELAY", "15"))
BUF_SIZE = 4096

if not NICK:
    raise RuntimeError("TWITCH_NICK is empty")
if not TOKEN.startswith("oauth:"):
    raise RuntimeError("TWITCH_TOKEN must start with 'oauth:'")
if not CHANNELS:
    raise RuntimeError("TWITCH_CHANNELS is empty")


def connect():
    raw_sock = socket.create_connection((SERVER, PORT), timeout=30)
    sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=SERVER)

    # После подключения убираем таймаут чтения, чтобы не падать на "read timed out"
    sock.settimeout(None)

    sock.sendall(f"PASS {TOKEN}\r\n".encode("utf-8"))
    sock.sendall(f"NICK {NICK}\r\n".encode("utf-8"))

    for ch in CHANNELS:
        channel = ch if ch.startswith("#") else f"#{ch}"
        sock.sendall(f"JOIN {channel}\r\n".encode("utf-8"))

    return sock


while True:
    try:
        print("Connecting...")
        with connect() as sock:
            print("Connected and joined channels")
            buffer = ""

            while True:
                data = sock.recv(BUF_SIZE)
                if not data:
                    raise ConnectionError("Server closed connection")

                buffer += data.decode("utf-8", errors="ignore")

                while "\r\n" in buffer:
                    line, buffer = buffer.split("\r\n", 1)
                    if not line:
                        continue

                    # Поддерживаем соединение живым
                    if line.startswith("PING "):
                        payload = line.split(" ", 1)[1]
                        sock.sendall(f"PONG {payload}\r\n".encode("utf-8"))

                    # Все остальные сообщения игнорируем:
                    # нам важно только присутствие в чате

    except Exception as e:
        print(f"Connection lost: {e}. Reconnecting in {RECONNECT_DELAY}s...")
        time.sleep(RECONNECT_DELAY)
