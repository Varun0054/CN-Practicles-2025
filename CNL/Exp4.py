import ipaddress
import math

def subnetting():
    # Input IP address with CIDR
    ip_input = input("Enter an IP address with CIDR (e.g., 192.168.1.0/24): ")
    network = ipaddress.IPv4Network(ip_input, strict=False)

    print(f"\nNetwork Address: {network.network_address}")
    print(f"Broadcast Address: {network.broadcast_address}")
    print(f"Number of usable hosts: {network.num_addresses - 2}")
    print(f"Subnet Mask: {network.netmask}")
    print(f"Wildcard Mask: {network.hostmask}")

    # Optionally, create subnets
    choice = input("\nDo you want to divide into subnets? (y/n): ").lower()
    if choice == 'y':
        subnets = int(input("Enter number of subnets required: "))
        # Calculate new prefix
        bits_needed = math.ceil(math.log2(subnets))
        new_prefix = network.prefixlen + bits_needed
        print(f"New Subnet Mask: {ipaddress.IPv4Network('0.0.0.0/'+str(new_prefix)).netmask}")
        print("\nSubnets:")
        for i, subnet in enumerate(network.subnets(new_prefix=new_prefix)):
            print(f"Subnet {i+1}: {subnet.network_address}/{subnet.prefixlen} - Usable Hosts: {subnet.num_addresses-2}")

subnetting()
