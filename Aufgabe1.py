import struct
import ipaddress
import json

# Hinweis: Auf https://hdl.handle.net/21.11125 wird der HS_SITE data Wert als HEX String angezeigt.
# deshalb wird hier die Umwandlung von hex verwendet
def parse_hs_site(hs_site_data_string: str) -> dict:
    hs_site_hex = "".join(hs_site_data_string.split())
    hs_site_bytes = bytes.fromhex(hs_site_hex)

    # Protokollversionsnummer (Byte 2-3)
    (protoNummer,) = struct.unpack_from(">H", hs_site_bytes, 2)

    major = protoNummer >> 8
    minor = protoNummer & 0xFF
    protoString = f"{major}.{minor}"

    # Instanztyp (Byte 6: PrimaryMask)
    (primaryMask,) = struct.unpack_from(">B", hs_site_bytes, 6)
    primarySite = (primaryMask & 0x80) != 0
    multiPrimary = (primaryMask & 0x40) != 0

    if not primarySite:
        instanzName = "Mirror"
    elif multiPrimary:
        instanzName = "Multiprimary"
    else:
        instanzName = "Primary"

    # HashFilter
    (hashLen,) = struct.unpack_from(">I", hs_site_bytes, 8)
    currentOffset = 8 + 4 + hashLen

    # Attribute der Instanz (4 Bytes)
    (numAttributes,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
    currentOffset += 4

    attErgebnis = {}
    for x in range(numAttributes):
        # Name
        nameLen = struct.unpack_from(">I", hs_site_bytes, currentOffset)[0]
        currentOffset += 4
        attName = hs_site_bytes[currentOffset: currentOffset + nameLen].decode("utf-8")
        currentOffset += nameLen

        # Wert
        wertLen = struct.unpack_from(">I", hs_site_bytes, currentOffset)[0]
        currentOffset += 4
        attWert = hs_site_bytes[currentOffset: currentOffset + wertLen].decode("utf-8")
        currentOffset += wertLen

        attErgebnis[attName] = attWert

    # Server-Instanzen (4 Bytes)
    (serverCount,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
    currentOffset += 4

    # Ausgabe Listen (IPv4, IPv6, ports)
    ipv4_list = []
    ipv6_list = []
    ports_liste = []

    for i in range(serverCount):
        # ServerID (4 Bytes)
        (serverID,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
        currentOffset += 4

        # IPAdresse (16 Bytes)
        ipBytes = hs_site_bytes[currentOffset: currentOffset + 16]
        currentOffset += 16

        # IPv4 oder IPv6
        if ipBytes[:12] == b"\x00" * 12:
            ip = str(ipaddress.IPv4Address(ipBytes[12:]))
        else:
            ipObj = ipaddress.ip_address(ipBytes)
            if getattr(ipObj, "ipv4_mapped", None):
                ip = str(ipObj.ipv4_mapped)
            else:
                ip = str(ipObj)

        if ":" in ip:
            ipv6_list.append(ip)
        else:
            ipv4_list.append(ip)


        # PublicKey überspringen
        (publicKeyLen,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
        currentOffset += 4 + publicKeyLen

        # Anzahl Interfaces (4 Bytes)
        (interfaceCount,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
        currentOffset += 4

        for j in range(interfaceCount):
            # ServiceType (1 Byte)
            currentOffset += 1

            # Protocol (1 Byte)
            (protoTyp,) = struct.unpack_from(">B", hs_site_bytes, currentOffset)
            currentOffset += 1

            # Port (4 Bytes)
            (portNummer,) = struct.unpack_from(">I", hs_site_bytes, currentOffset)
            currentOffset += 4

            protokollMap = {0: "UDP", 1: "TCP", 2: "HTTP", 3: "HTTPS"}
            ports_liste.append({
                "protokoll": protokollMap.get(protoTyp, "Unknown"),
                "port": portNummer
            })

    result = {
        "protokollversionsnummer": protoString,
        "instanztyp": instanzName,
        "ip_adressen": {
            "ipv4": ipv4_list,
            "ipv6": ipv6_list
        },
        "attribute": attErgebnis,
        "ports": ports_liste
    }

    return result


if __name__ == "__main__":
    hs_site_data_string = input("Paste HS_SITE hex string: ")
    result = parse_hs_site(hs_site_data_string)
    print(json.dumps(result, indent=2, ensure_ascii=False))
