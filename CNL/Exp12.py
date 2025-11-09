import socket

def dns_lookup():
    print("DNS Lookup Tool")
    print("1. Domain → IP")
    print("2. IP → Domain")
    choice = input("Enter your choice (1 or 2): ")

    if choice == '1':
        domain = input("Enter domain name (e.g., www.google.com): ")
        try:
            ip = socket.gethostbyname(domain)
            print(f"IP address of {domain} is: {ip}")
        except socket.gaierror:
            print("Error: Invalid domain name or unable to resolve.")
    
    elif choice == '2':
        ip = input("Enter IP address (e.g., 8.8.8.8): ")
        try:
            domain = socket.gethostbyaddr(ip)
            print(f"Domain name of {ip} is: {domain[0]}")
        except socket.herror:
            print("Error: Invalid IP address or unable to resolve.")
    
    else:
        print("Invalid choice! Please select 1 or 2.")

# Run the program
dns_lookup()
