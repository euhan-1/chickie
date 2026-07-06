import uuid

from sqlalchemy import Connection, text

from app.queries.ownership import assert_owned


def create_item(conn: Connection, org_id: str, item: dict) -> dict:
    if item.get("supplier_id"):
        assert_owned(conn, "suppliers", item["supplier_id"], org_id)

    row = conn.execute(
        text(
            "INSERT INTO inventory_items "
            "(id, organization_id, name, category, supplier_id, unit, quantity, par, reorder_point, unit_cost) "
            "VALUES (:id, :org_id, :name, :category, :supplier_id, :unit, :quantity, :par, :reorder_point, :unit_cost) "
            "RETURNING *"
        ),
        {**item, "id": str(uuid.uuid4()), "org_id": org_id},
    ).mappings().first()
    conn.commit()
    return dict(row)


def update_item(conn: Connection, item_id: str, org_id: str, item: dict) -> dict | None:
    if item.get("supplier_id"):
        assert_owned(conn, "suppliers", item["supplier_id"], org_id)

    row = conn.execute(
        text(
            "UPDATE inventory_items SET "
            "name = :name, category = :category, supplier_id = :supplier_id, unit = :unit, "
            "quantity = :quantity, par = :par, reorder_point = :reorder_point, unit_cost = :unit_cost "
            "WHERE id = :item_id AND organization_id = :org_id "
            "RETURNING *"
        ),
        {**item, "item_id": item_id, "org_id": org_id},
    ).mappings().first()
    conn.commit()
    return dict(row) if row else None


def delete_item(conn: Connection, item_id: str, org_id: str) -> bool:
    conn.execute(
        text("DELETE FROM purchase_records WHERE item_id = :item_id AND organization_id = :org_id"),
        {"item_id": item_id, "org_id": org_id},
    )
    result = conn.execute(
        text("DELETE FROM inventory_items WHERE id = :item_id AND organization_id = :org_id"),
        {"item_id": item_id, "org_id": org_id},
    )
    conn.commit()
    return result.rowcount > 0
