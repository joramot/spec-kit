from sqlalchemy.orm import DeclarativeBase
from sqlalchemy_continuum import make_versioned
from sqlalchemy_continuum.plugins import TransactionMetaPlugin

# Initialize versioning before any model definitions.
# TransactionMetaPlugin stores user_id, user_email, ip_address on each transaction.
make_versioned(user_cls=None, plugins=[TransactionMetaPlugin()])


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass
