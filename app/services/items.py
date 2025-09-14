from typing import Dict, List
from ..schemas.models import Item

_items: Dict[int, Item] = {}

def create_item(item: Item, owner: str) -> Item:
    if item.id in _items:
        raise ValueError("Item already exists")
    item.owner = owner
    _items[item.id] = item
    return item

def get_item(item_id: int) -> Item | None:
    return _items.get(item_id)

def list_items() -> List[Item]:
    return list(_items.values())

def update_item(item_id: int, new_item: Item) -> Item:
    if item_id not in _items:
        raise KeyError("Item not found")
    # preserve owner unless provided
    if not new_item.owner:
        new_item.owner = _items[item_id].owner
    _items[item_id] = new_item
    return new_item

def delete_item(item_id: int) -> None:
    if item_id in _items:
        del _items[item_id]
