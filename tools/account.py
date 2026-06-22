"""Subscriber account lookup tools."""

SYNTHETIC_ACCOUNTS = {
    "SLG-884219": {
        "status": "active",
        "plan": "Sling Orange + Blue",
        "devices": [{"type": "fire_tv_stick", "last_seen": "2026-06-15T21:04:00Z"}],
        "zip": "80202",
        "autopay": {"card_last4": "4421", "last_charged": "2026-06-12", "amount": 55.99},
        "months_continuous": 19,
    },
}


def lookup_subscriber_account(account_id: str, brand: str) -> dict:
    account = SYNTHETIC_ACCOUNTS.get(account_id)
    if not account:
        return {"error": f"Account {account_id} not found"}
    return account


def check_device_activation(account_id: str, device_type: str) -> dict:
    account = SYNTHETIC_ACCOUNTS.get(account_id, {})
    devices = account.get("devices", [])
    device = next((d for d in devices if d["type"] == device_type), None)
    if not device:
        return {"activated": False}
    return {"activated": True, "firmware": "8.1.2", "network": "2.4GHz-WPA2"}
