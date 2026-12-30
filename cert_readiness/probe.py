"""Read the certificate a server presents. Only connect to hosts you are responsible for."""

import socket
import ssl
from datetime import datetime, timezone


def row_from(host, cert):
    day = lambda text: datetime.fromtimestamp(ssl.cert_time_to_seconds(text), timezone.utc).date().isoformat()
    return {"name": host, "public": "yes", "issued": day(cert["notBefore"]), "expires": day(cert["notAfter"]),
            "renewal": "manual", "owner": ""}


def probe(target, timeout=5):
    host, _, port = target.partition(":")
    context = ssl.create_default_context()
    with socket.create_connection((host, int(port or 443)), timeout) as raw:
        with context.wrap_socket(raw, server_hostname=host) as connection:
            return row_from(host, connection.getpeercert())
