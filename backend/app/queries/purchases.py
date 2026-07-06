import uuid

from sqlalchemy import Connection, text

from app.queries.ownership import assert_owned


def submit_order(conn: Connection, org_id: str, records: list[dict]) -> dict:
    for r in records:
        assert_owned(conn, "inventory_items", r["item_id"], org_id)
        if r.get("supplier_id"):
            assert_owned(conn, "suppliers", r["supplier_id"], org_id)

    inserted = []
    for r in records:
        row = conn.execute(
            text(
                "INSERT INTO purchase_records "
                "(id, organization_id, item_id, supplier_id, date, expected_delivery, quantity, unit_price, delivered) "
                "VALUES (:id, :org_id, :item_id, :supplier_id, :date, :expected_delivery, :quantity, :unit_price, false) "
                "RETURNING *"
            ),
            {
                "id": str(uuid.uuid4()),
                "org_id": org_id,
                "item_id": r["item_id"],
                "supplier_id": r.get("supplier_id"),
                "date": r["date"],
                "expected_delivery": r["expected_delivery"],
                "quantity": r["quantity"],
                "unit_price": r["unit_price"],
            },
        ).mappings().first()
        inserted.append(dict(row))

    # Aggregate per item: sum quantities, last line's price/supplier wins —
    # mirrors the original client-side behavior in store-context.tsx.
    by_item: dict[str, dict] = {}
    for r in inserted:
        item_id = r["item_id"]
        agg = by_item.setdefault(item_id, {"qty": 0, "price": r["unit_price"], "supplier_id": r["supplier_id"]})
        agg["qty"] += r["quantity"]
        agg["price"] = r["unit_price"]
        agg["supplier_id"] = r["supplier_id"] or agg["supplier_id"]

    updated_items = []
    for item_id, agg in by_item.items():
        row = conn.execute(
            text(
                "UPDATE inventory_items "
                "SET quantity = quantity + :delta, unit_cost = :price, supplier_id = :supplier_id "
                "WHERE id = :item_id AND organization_id = :org_id "
                "RETURNING *"
            ),
            {
                "delta": agg["qty"],
                "price": agg["price"],
                "supplier_id": agg["supplier_id"],
                "item_id": item_id,
                "org_id": org_id,
            },
        ).mappings().first()
        if row:
            updated_items.append(dict(row))

    conn.commit()
    return {"purchase_records": inserted, "inventory_items": updated_items}


def mark_delivered(conn: Connection, record_id: str, org_id: str) -> dict | None:
    row = conn.execute(
        text(
            "UPDATE purchase_records SET delivered = true "
            "WHERE id = :id AND organization_id = :org_id RETURNING *"
        ),
        {"id": record_id, "org_id": org_id},
    ).mappings().first()
    conn.commit()
    return dict(row) if row else None
