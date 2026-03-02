from flask import Flask, request, jsonify
import socket

app = Flask(__name__)

FS_PORT = 9090
DNS_UDP_PORT = 53533

def fibonacci(n):
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def register_with_as(hostname, ip, as_ip, as_port):
    """Register this server's hostname with the Authoritative Server via UDP."""
    message = f"TYPE=A\nNAME={hostname} VALUE={ip} TTL=10\n"
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5)
    try:
        sock.sendto(message.encode("utf-8"), (as_ip, int(as_port)))
        data, _ = sock.recvfrom(4096)
        print(f"Registration response from AS: {data.decode('utf-8')}")
        return True
    except socket.timeout:
        print("Registration with AS timed out")
        return False
    finally:
        sock.close()

@app.route("/register", methods=["PUT"])
def register():
    data = request.get_json()
    if not data:
        return "Bad request\n", 400

    hostname = data.get("hostname")
    ip = data.get("ip")
    as_ip = data.get("as_ip")
    as_port = data.get("as_port")

    if not all([hostname, ip, as_ip, as_port]):
        return "Missing fields\n", 400

    success = register_with_as(hostname, ip, as_ip, as_port)
    if success:
        return "Registered\n", 201
    else:
        return "Registration failed\n", 500

@app.route("/fibonacci", methods=["GET"])
def get_fibonacci():
    number = request.args.get("number")
    if number is None:
        return "Bad request\n", 400
    try:
        n = int(number)
    except ValueError:
        return "Bad format\n", 400

    result = fibonacci(n)
    return str(result) + "\n", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=FS_PORT)
