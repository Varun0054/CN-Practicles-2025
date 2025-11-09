import socket

def dns_lookup():
    print("DNS Lookup Tool")
    print("1. Domain → IP")
    print("2. IP → Domain")
    choice = input("Enter your choice (1 or 2): ")

    try:
        if choice == "1":
            domain = input("Enter domain name (e.g., google.com): ")
            ip = socket.gethostbyname(domain)
            print(f"IP address of {domain} is: {ip}")

        elif choice == "2":
            ip = input("Enter IP address (e.g., 8.8.8.8): ")
            domain = socket.gethostbyaddr(ip)
            print(f"Domain name for {ip} is: {domain[0]}")

        else:
            print("Invalid choice. Please enter 1 or 2.")

    except socket.gaierror:
        print("Error: Invalid domain or IP address.")
    except socket.herror:
        print("Error: Host not found or no reverse DNS entry.")

if __name__ == "__main__":
    dns_lookup()
