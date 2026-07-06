from sqlalchemy import Connection, text

PROFILE_COLUMNS = (
    "id, organization_id, name, email, role, avatar_url, bio, phone, theme, accent_color, provider"
)


def get_profile(conn: Connection, user_id: str) -> dict | None:
    row = conn.execute(
        text(f"SELECT {PROFILE_COLUMNS} FROM profiles WHERE id = :uid"),
        {"uid": user_id},
    ).mappings().first()
    return dict(row) if row else None


def update_profile(conn: Connection, user_id: str, org_id: str, patch: dict) -> dict | None:
    if not patch:
        return get_profile(conn, user_id)

    set_clause = ", ".join(f"{col} = :{col}" for col in patch)
    row = conn.execute(
        text(
            f"UPDATE profiles SET {set_clause} "
            f"WHERE id = :uid AND organization_id = :org_id "
            f"RETURNING {PROFILE_COLUMNS}"
        ),
        {**patch, "uid": user_id, "org_id": org_id},
    ).mappings().first()
    conn.commit()
    return dict(row) if row else None
