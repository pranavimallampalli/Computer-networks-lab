import socket
import threading

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("localhost", 12345))
server.listen()

clients = []
clients_lock = threading.Lock()

print("Chat Server Started...")


def broadcast(message, sender):
    with clients_lock:
        recipients = [client for client in clients if client != sender]

    for client in recipients:
        try:
            client.sendall(message)
        except OSError:
            with clients_lock:
                if client in clients:
                    clients.remove(client)
            client.close()


def handle_client(client, addr):
    print("Connected:", addr)

    try:
        while True:
            message = client.recv(1024)

            if not message:
                break

            print(message.decode(errors="replace"))
            broadcast(message, client)
    except OSError:
        pass
    finally:
        with clients_lock:
            if client in clients:
                clients.remove(client)

        client.close()
        print("Disconnected:", addr)


try:
    while True:
        client, addr = server.accept()

        with clients_lock:
            clients.append(client)

        threading.Thread(
            target=handle_client,
            args=(client, addr),
            daemon=True,
        ).start()
except KeyboardInterrupt:
    print("\nStopping server...")
finally:
    server.close()