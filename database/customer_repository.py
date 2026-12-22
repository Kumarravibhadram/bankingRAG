from database.db_connection import get_client


def get_customer_collection(client=None):
    client = client or get_client()
    return client.get_or_create_collection(name="customer_collection")
