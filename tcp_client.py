import socket
import sys
import time
import argparse
import os
import socket
import sys

BUFFER_SIZE = 8192
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 50000


def recv_line(sock):
	# read until newline
	data = bytearray()
	while True:
		try:
			b = sock.recv(1)
		except ConnectionResetError:
			raise
		if not b:
			break
		if b == b"\n":
			break
		data.extend(b)
	return data.decode('utf-8', errors='replace')


def say_hello(host, port):
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
		s.connect((host, port))
		s.sendall(b"HELLO\n")
		reply = recv_line(s)
		print("Server reply:", reply)


def send_file(host, port, path, update=False):
	if not os.path.isfile(path):
		print("File not found:", path)
		return 2
	fname = os.path.basename(path)
	size = os.path.getsize(path)
	cmd = ("UPDATE_FILE" if update else "SEND_FILE") + f" {fname} {size}\n"
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
		s.connect((host, port))
		try:
			s.sendall(cmd.encode())
		except Exception as e:
			print(f"Failed to send command: {e}")
			return 4
		# wait for server OK or ERROR
		try:
			reply = recv_line(s)
		except ConnectionResetError as e:
			print(f"Connection reset while waiting for server response: {e}")
			return 5
		if not reply.startswith("OK"):
			print("Server rejected request:", reply)
			return 3
		# send file bytes
		sent = 0
		with open(path, 'rb') as f:
			while True:
				chunk = f.read(BUFFER_SIZE)
				if not chunk:
					break
				s.sendall(chunk)
				sent += len(chunk)
		# receive final response
		final = recv_line(s)
		print(final)
		return 0


def main():
	p = argparse.ArgumentParser(description="Simple TCP client: HELLO, SEND_FILE, UPDATE_FILE")
	p.add_argument("--host", default=DEFAULT_HOST)
	p.add_argument("--port", type=int, default=DEFAULT_PORT)
	sub = p.add_subparsers(dest='cmd')

	sub_hello = sub.add_parser('hello')

	sub_send = sub.add_parser('send')
	sub_send.add_argument('file', help='path to file to send')

	sub_update = sub.add_parser('update')
	sub_update.add_argument('file', help='path to file to update on server (overwrite)')

	args = p.parse_args()
	if args.cmd == 'hello':
		say_hello(args.host, args.port)
	elif args.cmd == 'send':
		sys.exit(send_file(args.host, args.port, args.file, update=False) or 0)
	elif args.cmd == 'update':
		sys.exit(send_file(args.host, args.port, args.file, update=True) or 0)
	else:
		p.print_help()


if __name__ == '__main__':
	main()
