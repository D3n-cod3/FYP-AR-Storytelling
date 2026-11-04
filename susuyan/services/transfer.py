"""Copy every table from one database to another (used to move from SQLite to Supabase).

The target must already have the tables (create_all / tools/supabase/schema.sql) and be empty.
users.class_id and classes.teacher_id point at each other, so users are copied without their
class first and the class links are filled in once the classes exist.
"""
from sqlalchemy import func, select, text

from ..extensions import db


def copy_database(source_engine, target_engine):
    """Copy all rows; returns {table name: rows copied}."""
    tables = db.metadata.sorted_tables  # parent tables before the tables that point at them
    db.metadata.create_all(target_engine)
    counts = {}
    # engine.begin() is one transaction: if anything fails, nothing is half-copied.
    with source_engine.connect() as src, target_engine.begin() as dst:
        # Safety check first: never copy on top of existing data.
        for table in tables:
            if dst.execute(select(func.count()).select_from(table)).scalar():
                raise ValueError(f"Target table '{table.name}' is not empty; refusing to overwrite data.")

        users = db.metadata.tables["users"]
        class_links = []
        for table in tables:
            rows = [dict(r._mapping) for r in src.execute(select(table))]
            if table is users:
                # Remember each pupil's class, then leave it empty for now (the class isn't copied yet).
                class_links = [(r["id"], r["class_id"]) for r in rows if r["class_id"] is not None]
                for r in rows:
                    r["class_id"] = None
            if rows:
                dst.execute(table.insert(), rows)
            counts[table.name] = len(rows)
        # Now every class exists, so put each pupil back in their class.
        for user_id, class_id in class_links:
            dst.execute(users.update().where(users.c.id == user_id).values(class_id=class_id))

        if target_engine.dialect.name == "postgresql":
            # move each id counter past the copied ids so new rows don't clash
            for table in tables:
                if "id" in table.c and table.c.id.primary_key:
                    dst.execute(text(
                        f"SELECT setval(pg_get_serial_sequence('{table.name}', 'id'), "
                        f"COALESCE((SELECT MAX(id) FROM {table.name}), 0) + 1, false)"))
    return counts
