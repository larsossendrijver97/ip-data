"""
netwerken.mmdb maken uit IP to ASN Lite van DB-IP (CC BY 4.0, db-ip.com).

Bij een IP-adres hoort een netwerk: dat van een provider, of het eigen netwerk van een organisatie. DB-IP geeft die
lijst als CSV: eerste adres, laatste adres, nummer van het netwerk (AS-nummer), naam. Dit maakt er een database van
in het gebruikelijke formaat (MMDB), met de velden die daar gebruikelijk voor zijn (autonomous_system_number en
autonomous_system_organization).

De workflow .github/workflows/maken.yml draait dit elke maand.

    python3 netwerken.py dbip-asn-lite.csv netwerken.mmdb

Nodig: pip install mmdb-writer netaddr
"""

import csv
import ipaddress
import sys

from mmdb_writer import MMDBWriter
from netaddr import IPRange, IPSet

# Minder reeksen dan dit en er is iets mis met de bron: dan liever geen database dan een halve.
ENOUGH = 100_000


def build(source: str, target: str) -> int:
    writer = MMDBWriter(
        ip_version=6,
        ipv4_compatible=True,
        database_type='DBIP-ASN-Lite',
        languages=['en'],
        description={'en': 'DB-IP IP to ASN Lite (db-ip.com, CC BY 4.0)'},
    )

    count = 0

    with open(source, newline='', encoding='utf-8') as file:
        for row in csv.reader(file):
            try:
                low, high, number, name = ipaddress.ip_address(row[0]), ipaddress.ip_address(row[1]), int(row[2]), row[3].strip()
            except (IndexError, ValueError):
                continue  # Een kopregel of een regel die niet klopt.

            writer.insert_network(IPSet(IPRange(str(low), str(high))), {'autonomous_system_number': number, 'autonomous_system_organization': name})
            count += 1

    if count < ENOUGH:
        sys.exit(f'Maar {count} reeksen gelezen uit {source}: dat is geen volledige lijst. Er is niets geschreven.')

    writer.to_db_file(target)

    return count


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)

    print(build(sys.argv[1], sys.argv[2]), 'reeksen')
