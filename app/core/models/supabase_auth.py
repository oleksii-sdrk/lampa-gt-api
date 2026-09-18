from sqlalchemy import Column, Table
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.core.models.base import Base

# A minimal stand-in for Supabase's auth.users table.
#
# Supabase's own docs recommend FK-referencing auth.users(id) directly
# from your own tables, and say you don't need to map auth.users as a
# model "unless your backend directly queries that schema" -- true for
# raw SQL/Alembic DDL (op.create_table emits the FK as a plain string,
# no table object needed), but NOT true for the SQLAlchemy ORM: Session
# .add()/.commit() on a mapped class computes a dependency-sorted flush
# plan via Mapper._sorted_tables, which resolves every FK's target
# table object -- even for a single-table insert. Without this stub,
# any session.commit() involving UserProfile raises
# NoReferencedTableError, not just `alembic revision --autogenerate`.
#
# Alembic must never create, alter, or drop this table -- see
# include_object in alembic/env.py, which excludes the "auth" schema.
auth_users = Table(
    "users",
    Base.metadata,
    Column("id", PG_UUID(as_uuid=True), primary_key=True),
    schema="auth",
)
