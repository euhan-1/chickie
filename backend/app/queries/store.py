from sqlalchemy import Connection, text


def get_store_bundle(conn: Connection, org_id: str) -> dict:
    suppliers = conn.execute(
        text("SELECT * FROM suppliers WHERE organization_id = :org_id ORDER BY name"),
        {"org_id": org_id},
    ).mappings().all()

    inventory_items = conn.execute(
        text("SELECT * FROM inventory_items WHERE organization_id = :org_id ORDER BY name"),
        {"org_id": org_id},
    ).mappings().all()

    purchase_records = conn.execute(
        text("SELECT * FROM purchase_records WHERE organization_id = :org_id ORDER BY date DESC"),
        {"org_id": org_id},
    ).mappings().all()

    customers = conn.execute(
        text("SELECT * FROM customers WHERE organization_id = :org_id ORDER BY name"),
        {"org_id": org_id},
    ).mappings().all()

    customer_orders = conn.execute(
        text("SELECT * FROM customer_orders WHERE organization_id = :org_id ORDER BY date DESC"),
        {"org_id": org_id},
    ).mappings().all()

    feedback_records = conn.execute(
        text("SELECT * FROM feedback_records WHERE organization_id = :org_id ORDER BY date DESC"),
        {"org_id": org_id},
    ).mappings().all()

    promotions = conn.execute(
        text("SELECT * FROM promotions WHERE organization_id = :org_id"),
        {"org_id": org_id},
    ).mappings().all()

    return {
        "suppliers": [dict(r) for r in suppliers],
        "inventory_items": [dict(r) for r in inventory_items],
        "purchase_records": [dict(r) for r in purchase_records],
        "customers": [dict(r) for r in customers],
        "customer_orders": [dict(r) for r in customer_orders],
        "feedback_records": [dict(r) for r in feedback_records],
        "promotions": [dict(r) for r in promotions],
    }
