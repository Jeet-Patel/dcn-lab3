from flask import Flask, request
import socket
import requests

app = Flask(__name__)

US_PORT = 8080
DNS_UDP_PORT = 53533

def dns_query(hostname, as_ip, as_port):
    """Query the Authoritative Server for the IP of a hostname."""
    message = f"TYPE=A\nNAME={hostname}\n"
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5)
    try:
        sock.sendto(message.encode("utf-8"), (as_ip, int(as_port)))
        data, _ = sock.recvfrom(4096)
        response = data.decode("utf-8")
        for line in response.strip().split("\n"):
            parts = line.strip().split()
            for part in parts:
                if part.startswith("VALUE="):
                    return part.split("=", 1)[1]
        return None
    except socket.timeout:
        return None
    finally:
        sock.close()

@app.route("/fibonacci", methods=["GET"])
def fibonacci():
    hostname = request.args.get("hostname")
    fs_port = request.args.get("fs_port")
    number = request.args.get("number")
    as_ip = request.args.get("as_ip")
    as_port = request.args.get("as_port")

    if not all([hostname, fs_port, number, as_ip, as_port]):
        return "Bad request\n", 400

    fs_ip = dns_query(hostname, as_ip, as_port)
    if not fs_ip:
        return "DNS resolution failed\n", 500

    try:
        url = f"http://{fs_ip}:{fs_port}/fibonacci?number={number}"
        resp = requests.get(url, timeout=5)
        return resp.text, resp.status_code
    except requests.exceptions.RequestException as e:
        return f"Error contacting Fibonacci Server: {e}\n", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=US_PORT)
