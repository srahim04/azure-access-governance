
import json
from collections import Counter

from storage import get_request_table, get_audit_container


table = get_request_table()
container = get_audit_container()

entities = list(table.list_entities())
blobs = list(container.list_blobs())

print("\nAZURE STORAGE VERIFICATION")
print("--------------------------")

print(f"Access requests stored: {len(entities)}")
print(f"Audit records stored: {len(blobs)}")

status_counts = Counter(
    entity["Status"] for entity in entities
)

print("\nStored decision breakdown:")

for status, count in status_counts.items():
    print(f"{status}: {count}")

request_ids = {
    entity["RequestID"] for entity in entities
}

assert len(entities) == 100
assert len(request_ids) == 100

blob_names = {blob.name for blob in blobs}

for entity in entities:
    assert entity["AuditLog"] in blob_names

    audit_data = json.loads(
        container.get_blob_client(
            entity["AuditLog"]
        ).download_blob().readall()
    )

    assert audit_data["RequestID"] == entity["RequestID"]
    assert audit_data["NewStatus"] == entity["Status"]

print("\n[SUCCESS] All 100 requests verified.")
print("[SUCCESS] All linked audit records verified.")

if blobs:
    print("\nSAMPLE AUDIT RECORD")
    print("-------------------")

    sample = container.get_blob_client(
        blobs[0].name
    ).download_blob().readall()

    print(json.dumps(json.loads(sample), indent=2))
