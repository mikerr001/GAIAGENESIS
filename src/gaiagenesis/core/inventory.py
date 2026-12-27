"""Compatibility exports; canonical inventory state code lives in gaiagenesis.state."""
from gaiagenesis.state.inventory import InventoryInput, InventoryResult, calculate_inventory_balance
__all__ = ["InventoryInput", "InventoryResult", "calculate_inventory_balance"]
