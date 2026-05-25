import httpx
import time

BASE = "http://127.0.0.1:8000"
client = httpx.Client(timeout=600.0)

print("=== Step 1: Generating... ===")
response = client.post(
    f"{BASE}/generate",
    json={"raw_input": "Build a login page with SSO and fast performance."}
)
task_id = response.json()["task_id"]
print(f"Task ID: {task_id}")
print("Waiting for phi3... (5-10 mins on CPU)\n")

# Poll every 30 seconds, 40 attempts = 20 minutes max
for i in range(40):
    time.sleep(30)
    res = client.get(f"{BASE}/status/{task_id}")
    data = res.json()
    status = data["status"]
    print(f"Attempt {i+1}: {status}")

    if status == "awaiting_human":
        print("\n✅ Document ready!")
        print("\nDraft preview:")
        print(data["draft"][:400])
        break
    elif status == "error":
        print("Error:", data["error"])
        exit()

# Approve
print("\n=== Approving... ===")
approve = client.post(
    f"{BASE}/approve/{task_id}",
    json={"approved": True, "comment": "Looks good"}
)
print("Result:", approve.json()["status"])

# Save
final = client.get(f"{BASE}/status/{task_id}")
doc = final.json().get("final_document", "")
if doc:
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(doc)
    print("\n✅ Saved to output.txt!")
    print(doc[:300])
else:
    print("Check output:", final.json())

client.close()