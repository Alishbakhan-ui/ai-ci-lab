def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    orders = []
    append = orders.append          # optimised: look up the method once, not on every line
    for line in lines:
        # optimised: no strip() needed, int() and float() already ignore spaces and newlines.
        # Unpacking still fails with ValueError if a line has too few (or too many) values.
        order_id, item, qty, price = line.split(",")
        append({"id": int(order_id), "item": item, "qty": int(qty), "price": float(price)})
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
