from fastapi import APIRouter, Depends, HTTPException
from ..schemas.models import Item
from ..security import get_current_user, require_role
from ..services.items import create_item, get_item, list_items, update_item, delete_item

router = APIRouter(prefix="/items", tags=["items"])

@router.post("", response_model=Item, summary="Create an item (any authenticated user)")
def create(item: Item, user = Depends(get_current_user)):
    try:
        return create_item(item, owner=user["username"])
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.get("/{item_id}", response_model=Item, summary="Get an item by id")
def read(item_id: int, user = Depends(get_current_user)):
    it = get_item(item_id)
    if not it:
        raise HTTPException(404, "Item not found")
    return it

@router.get("", response_model=list[Item], summary="List all items (admin only)")
def read_all(user = Depends(require_role("admin"))):
    return list_items()

@router.put("/{item_id}", response_model=Item, summary="Update an item (admin only)")
def update(item_id: int, new_item: Item, user = Depends(require_role("admin"))):
    try:
        return update_item(item_id, new_item)
    except KeyError:
        raise HTTPException(404, "Item not found")

@router.delete("/{item_id}", status_code=204, summary="Delete an item (admin only)")
def remove(item_id: int, user = Depends(require_role("admin"))):
    delete_item(item_id)
    return None
