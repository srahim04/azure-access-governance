
from storage import get_table_service, get_blob_service

table_service = get_table_service()
blob_service = get_blob_service()

print("\nAZURE TABLE STORAGE")
print("-------------------")

for table in table_service.list_tables():
    print(f"Table: {table.name}")

print("\nAZURE BLOB STORAGE")
print("------------------")

for container in blob_service.list_containers():
    print(f"Container: {container.name}")

print("\nStorage verification complete.")
