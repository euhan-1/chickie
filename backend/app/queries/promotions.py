from sqlalchemy import Connection, text


def activate_promotion(conn: Connection, promotion_id: str, org_id: str) -> dict | None:
    row = conn.execute(
        text(
            "UPDATE promotions SET status = 'Active' "
            "WHERE id = :id AND organization_id = :org_id RETURNING *"
        ),
        {"id": promotion_id, "org_id": org_id},
    ).mappings().first()
    conn.commit()
    return dict(row) if row else None
