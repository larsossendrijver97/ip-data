# ip-data

Gegevens over IP-adressen voor mijn eigen WordPress-plugin voor statistieken: bij welk land, welke plaats en welk
netwerk een IP-adres hoort. De plugin zoekt dat op de site zelf op; hier staat alleen wat hij daarvoor nodig heeft.

## Wat er staat

- **`plaatsen.mmdb.gz`** (bij de [release `data`](../../releases/tag/data)): land, regio en plaats voor de landen in
  `LANDEN` (zie de workflow), elders alleen het land.
- **`netwerken.mmdb.gz`** (zelfde release): het netwerk (AS-nummer en naam) bij een IP-adres.
- **`providers.txt`**: welke netwerken van een internetprovider, hoster, cloud of VPN zijn.
- **`stand.txt`**: wanneer de databases voor het laatst gemaakt zijn.

De workflow [Databases maken](.github/workflows/maken.yml) maakt de databases elke maand opnieuw met `plaatsen.py`
en `netwerken.py`.

## Bron en licentie

De databases zijn afgeleid van IP to City Lite en IP to ASN Lite van DB-IP en vallen, net als de bron, onder
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Wat er veranderd is: de plaatsendatabase is uitgekleed
(zie hierboven), de netwerkendatabase is van CSV naar MMDB omgezet.

<a href='https://db-ip.com'>IP Geolocation by DB-IP</a>
