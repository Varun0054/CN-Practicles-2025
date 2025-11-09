import ipaddress

# Step 1: take user input
network_ip = input("Enter network (e.g., 192.168.10.0): ")
prefix = int(input("Enter original prefix (e.g., 24): "))
subnets = int(input("Enter number of required subnets: "))

# Step 2: calculate bits to borrow
import math
bits_to_borrow = math.ceil(math.log2(subnets))

new_prefix = prefix + bits_to_borrow
if new_prefix > 32:
    print("Error: too many subnets requested.")
    exit()

# Step 3: calculate new subnet mask
network = ipaddress.IPv4Network(f"{network_ip}/{new_prefix}", strict=False)
subnet_mask = network.netmask

print("\n--- Subnetting Details ---")
print(f"Original Prefix : /{prefix}")
print(f"Bits Borrowed   : {bits_to_borrow}")
print(f"New Prefix      : /{new_prefix}")
print(f"Subnet Mask     : {subnet_mask}")
print(f"Total Subnets   : {2 ** bits_to_borrow}")
print(f"Hosts per Subnet: {network.num_addresses - 2}")

# Step 4: list all subnets
print("\n--- Subnets ---")
for i, subnet in enumerate(ipaddress.IPv4Network(f"{network_ip}/{prefix}", strict=False).subnets(prefixlen_diff=bits_to_borrow), start=1):
    print(f"Subnet {i}: {subnet.network_address} - {subnet.broadcast_address}")
