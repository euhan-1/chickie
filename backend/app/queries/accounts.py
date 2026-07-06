import logging
import uuid

from sqlalchemy import Connection, text

from app.queries.profiles import PROFILE_COLUMNS, get_profile

logger = logging.getLogger(__name__)


def create_account(
    conn: Connection,
    user_id: str,
    email: str | None,
    org_name: str,
    user_name: str,
    role: str,
    seed_demo: bool,
) -> dict:
    existing = get_profile(conn, user_id)
    if existing is not None:
        return {"profile": existing, "seed_warning": None}

    org_row = conn.execute(
        text("INSERT INTO organizations (id, name) VALUES (:id, :name) RETURNING id"),
        {"id": str(uuid.uuid4()), "name": org_name},
    ).mappings().first()
    org_id = str(org_row["id"])

    profile_row = conn.execute(
        text(
            f"INSERT INTO profiles (id, organization_id, name, email, role) "
            f"VALUES (:id, :org_id, :name, :email, :role) "
            f"RETURNING {PROFILE_COLUMNS}"
        ),
        {"id": user_id, "org_id": org_id, "name": user_name, "email": email or "", "role": role},
    ).mappings().first()

    seed_warning = None
    if seed_demo:
        try:
            # A failed function call aborts the whole Postgres transaction, which
            # would also discard the org/profile insert above on commit — a
            # SAVEPOINT lets the seed attempt fail on its own without taking the
            # rest of account creation down with it.
            with conn.begin_nested():
                conn.execute(text("SELECT seed_demo_data(:org_id)"), {"org_id": org_id})
        except Exception:
            # seed_demo_data may rely on a Postgres session GUC (current_org_id())
            # that PostgREST normally sets from the JWT and this direct connection
            # doesn't populate. Account creation still succeeds either way —
            # pending confirmation from the Phase 0 DB spike.
            logger.exception("seed_demo_data(%s) failed", org_id)
            seed_warning = "Demo data could not be seeded automatically."

    conn.commit()
    return {"profile": dict(profile_row), "seed_warning": seed_warning}
