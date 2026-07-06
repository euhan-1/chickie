from fastapi import HTTPException
from sqlalchemy import Connection, text


def assert_owned(conn: Connection, table: str, row_id: str, org_id: str) -> None:
    """Raise 404 unless `table.id = row_id` belongs to `org_id`.

    404 (not 403) so a foreign org's row id doesn't reveal that it exists.
    `table` is only ever passed as a fixed string literal from our own code
    (never user input), so building the identifier into the SQL text is safe.
    """
    row = conn.execute(
        text(f"SELECT 1 FROM {table} WHERE id = :id AND organization_id = :org_id"),
        {"id": row_id, "org_id": org_id},
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail=f"{table}:{row_id} not found")
