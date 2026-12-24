from datetime import datetime, timezone


def calculate_order_status(order):

    if order.status == "CANCELLED":
        return "CANCELLED"

    elapsed = (
        datetime.now(timezone.utc) - order.created_at
    ).total_seconds()

    if elapsed < 30:
        return "PLACED"

    elif elapsed < 60:
        return "ACCEPTED"

    elif elapsed < 120:
        return "PREPARING"

    elif elapsed < 180:
        return "OUT_FOR_DELIVERY"

    return "DELIVERED"