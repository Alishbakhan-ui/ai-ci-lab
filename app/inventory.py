def add_stock(stock, item, qty):
    """Add qty of item to the stock dict and return the new amount."""
    if qty <= 0:
        raise ValueError("quantity must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock[item]


def remove_stock(stock, item, qty):
    """Remove qty of item. Raises ValueError if more is requested than is held."""
    if qty <= 0:
        raise ValueError("quantity must be positive")
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"cannot remove {qty} {item}: only {held} in stock")
    stock[item] = held - qty
    return stock[item]


def low_stock(stock, threshold):
    """Return the items whose quantity is below threshold, sorted by name."""
    return sorted(item for item, qty in stock.items() if qty < threshold)
