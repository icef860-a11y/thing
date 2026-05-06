import socket
import threading

PORT = 5555
clients = []
lock = threading.Lock()

def broadcast(msg, sender=None):
    with lock:
        for c in list(clients):
            if c != sender:
                try:
                    c.send(msg.encode("utf-8"))
                except:
                    clients.remove(c)

def handle_client(c, addr):
    print(f"[+] {addr[0]} connected")
    with lock:
        clients.append(c)
    broadcast(f"[+] {addr[0]} joined.", sender=c)
    while True:
        try:
            data = c.recv(1024).decode("utf-8")
            if not data:
                break
            broadcast(data, sender=c)
        except:
            break
    with lock:
        if c in clients:
            clients.remove(c)
    c.close()
    print(f"[-] {addr[0]} disconnected")
    broadcast(f"[-] {addr[0]} left.")

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", PORT))
    server.listen(10)
    print(f"[Relay] Listening on port {PORT}")
    while True:
        c, addr = server.accept()
        threading.Thread(target=handle_client, args=(c, addr), daemon=True).start()

if __name__ == "__main__":
    main()
