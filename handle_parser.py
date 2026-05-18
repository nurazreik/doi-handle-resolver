import struct
import ipaddress
import json

# Note: On https://hdl.handle.net/21.11125 the HS_SITE data value is displayed as a HEX string.
# therefore, conversion from hex is used here.
def parse_hs_site(hs_site_data_string: str) -> dict:
    """
    Parses a hexadecimal string representation of an HS_SITE record.
    Extracts protocol version, instance type, IP addresses (IPv4 & IPv6),
    attributes, and service interfaces (ports).

    Args:
        hs_site_data_string (str): The hexadecimal string of the HS_SITE data.

    Returns:
        dict: A dictionary containing the parsed HS_SITE information.
    """
    hs_site_hex = "".join(hs_site_data_string.split())
    hs_site_bytes = bytes.fromhex(hs_site_hex)

    # Protocol version number (Bytes 2-3)
    (proto_number,) = struct.unpack_from(">H", hs_site_bytes, 2)

    major = proto_number >> 8
    minor = proto_number & 0xFF
    proto_string = f"{major}.{minor}"

    # Instance type (Byte 6: PrimaryMask)
    (primary_mask,) = struct.unpack_from(">B", hs_site_bytes, 6)
    primary_site = (primary_mask & 0x80) != 0
    multi_primary = (primary_mask & 0x40) != 0

    if not primary_site:
        instance_name = "Mirror"
    elif multi_primary:
        instance_name = "Multiprimary"
    else:
        instance_name = "Primary"

    # HashFilter
    (hash_len,) = struct.unpack_from(">I", hs_site_bytes, 8)
    current_offset = 8 + 4 + hash_len

    # Instance attributes (4 Bytes)
    (num_attributes,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
    current_offset += 4

    attr_result = {}
    for _ in range(num_attributes):
        # Name
        name_len = struct.unpack_from(">I", hs_site_bytes, current_offset)[0]
        current_offset += 4
        attr_name = hs_site_bytes[current_offset: current_offset + name_len].decode("utf-8")
        current_offset += name_len

        # Value
        value_len = struct.unpack_from(">I", hs_site_bytes, current_offset)[0]
        current_offset += 4
        attr_value = hs_site_bytes[current_offset: current_offset + value_len].decode("utf-8")
        current_offset += value_len

        attr_result[attr_name] = attr_value

    # Server instances (4 Bytes)
    (server_count,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
    current_offset += 4

    # Output lists (IPv4, IPv6, ports)
    ipv4_list = []
    ipv6_list = []
    ports_list = []

    for _ in range(server_count):
        # ServerID (4 Bytes)
        (server_id,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
        current_offset += 4

        # IPAddress (16 Bytes)
        ip_bytes = hs_site_bytes[current_offset: current_offset + 16]
        current_offset += 16

        # IPv4 or IPv6
        if ip_bytes[:12] == b"\x00" * 12:
            ip = str(ipaddress.IPv4Address(ip_bytes[12:]))
        else:
            ip_obj = ipaddress.ip_address(ip_bytes)
            if getattr(ip_obj, "ipv4_mapped", None):
                ip = str(ip_obj.ipv4_mapped)
            else:
                ip = str(ip_obj)

        if ":" in ip:
            ipv6_list.append(ip)
        else:
            ipv4_list.append(ip)


        # Skip PublicKey
        (public_key_len,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
        current_offset += 4 + public_key_len

        # Number of interfaces (4 Bytes)
        (interface_count,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
        current_offset += 4

        for _ in range(interface_count):
            # ServiceType (1 Byte)
            current_offset += 1

            # Protocol (1 Byte)
            (proto_type,) = struct.unpack_from(">B", hs_site_bytes, current_offset)
            current_offset += 1

            # Port (4 Bytes)
            (port_number,) = struct.unpack_from(">I", hs_site_bytes, current_offset)
            current_offset += 4

            protocol_map = {0: "UDP", 1: "TCP", 2: "HTTP", 3: "HTTPS"}
            ports_list.append({
                "protokoll": protocol_map.get(proto_type, "Unknown"),
                "port": port_number
            })

    result = {
        "protokollversionsnummer": proto_string,
        "instanztyp": instance_name,
        "ip_adressen": {
            "ipv4": ipv4_list,
            "ipv6": ipv6_list
        },
        "attribute": attr_result,
        "ports": ports_list
    }

    return result


if __name__ == "__main__":
    hs_site_data_string_input = input("Paste HS_SITE hex string: ")
    parsed_result = parse_hs_site(hs_site_data_string_input)
    print(json.dumps(parsed_result, indent=2, ensure_ascii=False))
