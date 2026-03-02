import socket
import threading
import json
import os

DNS_FILE = "dns_records.json"
UDP_PORT = 53533

def load_records():
    if os.path.exists(DNS_FILE):
        with open(DNS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_records(records):
    with open(DNS_FILE, "w") as f:
        json.dump(records, f)

def parse_message(data):
    """Parse a DNS-style message into a dict of fields."""
    fields = {}
    for line in data.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        for part in parts:
            if "=" in part:
                key, value = part.split("=", 1)
                fields[key] = value
    return fields

def handle_request(data):
    fields = parse_message(data)

    if "VALUE" in fields:
        name = fields.get("NAME", "")
        value = fields.get("VALUE", "")
        record_type = fields.get("TYPE", "A")
        ttl = fields.get("TTL", "10")

        records = load_records()
        records[name] = {
            "VALUE": value,
            "TYPE": record_type,
            "TTL": ttl
        }
        save_records(records)
        return f"TYPE={record_type}\nNAME={name} VALUE={value} TTL={ttl}\n"
    else:
        name = fields.get("NAME", "")
        record_type = fields.get("TYPE", "A")

        records = load_records()
        if name in records:
            rec = records[name]
            return f"TYPE={rec['TYPE']}\nNAME={name} VALUE={rec['VALUE']} TTL={rec['TTL']}\n"
        else:
            return ""

def udp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", UDP_PORT))
    print(f"AS listening on UDP port {UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(4096)
        message = data.decode("utf-8")
        print(f"Received from {addr}: {message}")
        response = handle_request(message)
        if response:
            sock.sendto(response.encode("utf-8"), addr)
            print(f"Sent to {addr}: {response}")

if __name__ == "__main__":
    udp_server()
