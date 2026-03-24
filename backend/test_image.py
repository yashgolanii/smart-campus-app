import requests
import os
import json

API_URL = "http://localhost:8000/api"
image_path = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\blue_bottle_lost_1774379757235.png"

# Check if image exists
if not os.path.exists(image_path):
    print("Image not found. Run without testing images.")
    exit(1)

# 1. Report Found
print("Reporting Found Object with Image...")
found_data = {
    "item_type": "found",
    "title": "Blue Hydroflask",
    "description": "Found a blue hydroflask sitting alone on a table.",
    "category": "Accessories",
    "color": "Blue",
    "location_keyword": "Library Floor 1",
    "contact_info": "admin@school.edu"
}
with open(image_path, "rb") as f:
    files = {"image": ("test_bottle.png", f, "image/png")}
    res = requests.post(f"{API_URL}/items/", data=found_data, files=files)
    print("Found response:", res.status_code)

# 2. Report Lost
print("\nReporting Lost Object with Image...")
lost_data = {
    "item_type": "lost",
    "title": "My blue metal water bottle",
    "description": "I lost my blue hydroflask. Here is a picture of me holding it outside.",
    "category": "Accessories",
    "color": "Blue",
    "location_keyword": "Main Library",
    "contact_info": "loser@school.edu"
}
with open(image_path, "rb") as f:
    files = {"image": ("test_bottle.png", f, "image/png")}
    res = requests.post(f"{API_URL}/items/", data=lost_data, files=files)
    lost_id = res.json()["id"]
    print("Lost response:", res.status_code)

# 3. Match
print("\nChecking Matches with Cumulative Threshold > 50%...")
res = requests.get(f"{API_URL}/matches/{lost_id}")
for m in res.json():
    print(f"Match: {m['item']['title']} - Total Confidence: {m['confidence_score']}%")
    print(f"Reasons: {m['match_reasons']}")
