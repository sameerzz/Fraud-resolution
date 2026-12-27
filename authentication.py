from contextlib import closing

from database import Database
from sessions import create_session


def authenticate_customer(customer_id, db_path):
    with closing(Database(db_path)) as db:
        if not db.customer_exists(customer_id):
            return None

    return create_session(customer_id)
