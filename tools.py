
SERVICES = {
    "wohnsitzummeldung": {
        "fee": 25,
        "currency": "CHF"
    },
    "parkkarte": {
        "fee": 40,
        "currency": "CHF"
    },
    "wohnsitzbescheinigung": {
        "fee": 15,
        "currency": "CHF"
    }
}


def get_service_fee(service: str) -> dict:
    """Gibt die Gebühr einer städtischen Dienstleistung zurück.

    Args:
        service: Name der Dienstleistung, entweder
            wohnsitzummeldung, parkkarte oder
            wohnsitzbescheinigung.
    """
    service = service.strip().lower()

    if service not in SERVICES:
        return {
            "error": "Dienstleistung nicht gefunden"
        }

    return SERVICES[service]
