import pytest
from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_new_item():
    stock = {}
    assert add_stock(stock, "pen", 10) == 10
    assert stock == {"pen": 10}


@pytest.mark.core
def test_remove_stock_reduces_quantity():
    stock = {"pen": 10}
    assert remove_stock(stock, "pen", 4) == 6


@pytest.mark.core
def test_remove_more_than_held_raises():
    stock = {"pen": 3}
    with pytest.raises(ValueError):
        remove_stock(stock, "pen", 5)
    assert stock["pen"] == 3          # stock unchanged after the error


def test_add_stock_existing_item():
    stock = {"pen": 5}
    assert add_stock(stock, "pen", 2) == 7


def test_remove_unknown_item_raises():
    with pytest.raises(ValueError):
        remove_stock({}, "book", 1)


def test_low_stock():
    stock = {"pen": 2, "book": 10, "bag": 0}
    assert low_stock(stock, 5) == ["bag", "pen"]


def test_non_positive_quantity_raises():
    with pytest.raises(ValueError):
        add_stock({}, "pen", 0)
