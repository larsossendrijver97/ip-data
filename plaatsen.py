"""
plaatsen.mmdb maken: een uitgeklede versie van IP to City Lite van DB-IP (CC BY 4.0, db-ip.com).

De volledige database is honderden MB's, te veel om op elke site te zetten. Deze versie houdt de plaats en de regio
alleen voor de landen die ertoe doen; overal elders alleen het land. Reeksen die daarna hetzelfde zeggen, worden
samengevoegd. Voor Nederland scheelt dat ruim een factor tien.

Eén verschil met de bron: adressen in 2002::/16 (6to4, een oude overgangsvorm van IPv4 naar IPv6 die nauwelijks nog
voorkomt) wijst de bron door naar het IPv4-adres erin. Hier leveren ze niets op.

De workflow .github/workflows/maken.yml draait dit elke maand.

    python3 plaatsen.py dbip-city-lite.mmdb plaatsen.mmdb NL,BE

Nodig: pip install maxminddb mmdb-writer netaddr
"""

import sys

import maxminddb
from mmdb_writer import MMDBWriter
from netaddr import IPRange, IPSet


def slim(record: dict, cities: set) -> dict | None:
    """Wat er van een regel overblijft: het land, en in de gekozen landen ook de regio en de plaats."""
    country = (record.get('country') or {}).get('iso_code')

    if not country:
        return None

    kept = {'country': {'iso_code': country}}

    if country in cities:
        region = ((record.get('subdivisions') or [{}])[0].get('names') or {}).get('en')
        city = ((record.get('city') or {}).get('names') or {}).get('en')

        if region:
            kept['subdivisions'] = [{'names': {'en': region}}]

        if city:
            kept['city'] = {'names': {'en': city}}

    return kept


def build(source: str, target: str, cities: set) -> int:
    reader = maxminddb.open_database(source)

    # De naam houdt "City" erin: daaraan herkent Insight een plaatsendatabase. Dezelfde velden als de bron.
    writer = MMDBWriter(
        ip_version=6,
        ipv4_compatible=True,
        database_type='DBIP-City-Lite (subset)',
        languages=['en'],
        description={'en': f"Subset of DB-IP City Lite (db-ip.com, CC BY 4.0): cities for {', '.join(sorted(cities))}, countries elsewhere"},
    )

    # De bron geeft de netwerken op volgorde. Wat aansluit op het vorige en hetzelfde zegt, hoort bij dezelfde reeks.
    count = 0
    kept = first = last = None

    def write() -> None:
        nonlocal count

        if kept is not None:
            writer.insert_network(IPSet(IPRange(str(first), str(last))), kept)
            count += 1

    for network, record in reader:
        low, high = network.network_address, network.broadcast_address
        now = slim(record, cities)

        if now == kept and last is not None and low.version == last.version and int(low) == int(last) + 1:
            last = high
            continue

        write()
        kept, first, last = now, low, high

    write()
    writer.to_db_file(target)

    return count


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)

    print(build(sys.argv[1], sys.argv[2], set(sys.argv[3].upper().split(','))), 'reeksen')
