import os
import socket
import threading
from datetime import datetime
import traceback

LOG_PATH = os.path.join('uploads', 'server.log')


def log(msg):
	os.makedirs('uploads', exist_ok=True)
	with open(LOG_PATH, 'a', encoding='utf-8') as f:
		f.write(msg + "\n")
	print(msg)

BUFFER_SIZE = 8192
HOST = "0.0.0.0"
PORT = 50000
UPLOAD_DIR = "uploads"


def recv_line(conn):
	data = bytearray()
	while True:
		b = conn.recv(1)
		if not b:
			break
		if b == b"\n":
			break
		data.extend(b)
	return data.decode('utf-8', errors='replace')


def handle_send_file(conn, fname, size, update):
	os.makedirs(UPLOAD_DIR, exist_ok=True)
	target_path = os.path.join(UPLOAD_DIR, fname)
	if not update and os.path.exists(target_path):
		# avoid overwriting: append timestamp
		base, ext = os.path.splitext(fname)
		ts = datetime.now().strftime('%Y%m%d%H%M%S')
		target_path = os.path.join(UPLOAD_DIR, f"{base}_{ts}{ext}")

	remaining = int(size)
	try:
		with open(target_path, 'wb') as f:
			while remaining > 0:
				chunk = conn.recv(min(BUFFER_SIZE, remaining))
				if not chunk:
					break
				f.write(chunk)
				remaining -= len(chunk)
		if remaining == 0:
			conn.sendall(f"OK Received {fname} saved as {os.path.basename(target_path)}\n".encode())
			print(f"Saved file: {target_path}")
		else:
			conn.sendall(f"ERROR incomplete transfer, {remaining} bytes missing\n".encode())
			print(f"Incomplete transfer for {fname}, {remaining} bytes missing")
	except Exception as e:
		conn.sendall(f"ERROR {e}\n".encode())
		print(f"Error saving file {fname}: {e}")


def handle_client(conn, addr):
	with conn:
		log(f"Connected with {addr}")
		try:
			line = recv_line(conn)
			if not line:
				log(f"Empty request from {addr}")
				return
			log(f"Received line from {addr}: {line!r}")
			parts = line.strip().split()
			if parts[0] == 'HELLO':
				conn.sendall(f"HELLO {addr[0]}\n".encode())
				log(f"Replied HELLO to {addr}")
				return
			elif parts[0] in ('SEND_FILE', 'UPDATE_FILE'):
				if len(parts) < 3:
					conn.sendall(b"ERROR missing arguments\n")
					log(f"Missing args from {addr}: {line!r}")
					return
				cmd = parts[0]
				fname = parts[1]
				size = parts[2]
				# acknowledge and allow client to send bytes
				conn.sendall(b"OK\n")
				log(f"Acknowledged {cmd} for {fname} ({size} bytes) from {addr}")
				update = (cmd == 'UPDATE_FILE')
				handle_send_file(conn, fname, size, update)
				return
			else:
				conn.sendall(b"ERROR unknown command\n")
				log(f"Unknown command from {addr}: {line!r}")
				return
		except Exception as e:
			err = traceback.format_exc()
			log(f"Error handling client {addr}: {e}\n{err}")


def main():
	os.makedirs(UPLOAD_DIR, exist_ok=True)
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
		server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
		server_socket.bind((HOST, PORT))
		server_socket.listen()
		print(f"Server is listening on {HOST}:{PORT}... (uploads -> {UPLOAD_DIR})")
		try:
			while True:
				conn, addr = server_socket.accept()
				t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
				t.start()
		except KeyboardInterrupt:
			print("Server shutting down")


if __name__ == '__main__':
	main()
