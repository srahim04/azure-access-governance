
import os
from dotenv import load_dotenv
from azure.data.tables import TableServiceClient
from azure.storage.blob import BlobServiceClient

load_dotenv()

CONNECTION_STRING = os.getenv(
    "AZURE_STORAGE_CONNECTION_STRING",
    "UseDevelopmentStorage=true"
)

TABLE_NAME = "AccessRequests"
CONTAINER_NAME = "audit-logs"


def get_table_service():
    return TableServiceClient.from_connection_string(
        CONNECTION_STRING
    )


def get_blob_service():
    return BlobServiceClient.from_connection_string(
        CONNECTION_STRING
    )


def initialize_storage():
    table_service = get_table_service()
    blob_service = get_blob_service()

    table_service.create_table_if_not_exists(
        table_name=TABLE_NAME
    )

    container_client = blob_service.get_container_client(
        CONTAINER_NAME
    )

    if not container_client.exists():
        container_client.create_container()

    print("[SUCCESS] Azure Table Storage connected.")
    print(f"[SUCCESS] Table ready: {TABLE_NAME}")
    print("[SUCCESS] Azure Blob Storage connected.")
    print(f"[SUCCESS] Container ready: {CONTAINER_NAME}")


def get_request_table():
    return get_table_service().get_table_client(
        TABLE_NAME
    )


def get_audit_container():
    return get_blob_service().get_container_client(
        CONTAINER_NAME
    )


if __name__ == "__main__":
    initialize_storage()
