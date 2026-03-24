import requests
import time

API_URL = "http://localhost:8000/api"

print("Adding found items...")
items = [
    {
        "item_type": "found",
        "title": "Apple Watch",
        "category": "Electronics",
        "color": "Black",
        "location_keyword": "Library Floor 1",
        "contact_info": "library_finder@school.edu",
        "description": "Found a black Apple Watch Series 8 with a scratched screen near the water fountain."
    },
    {
        "item_type": "found",
        "title": "Generic Smartwatch",
        "category": "Electronics",
        "color": "Black",
        "location_keyword": "Gym",
        "contact_info": "gym_staff@school.edu",
        "description": "Found a generic black fitness tracker."
    },
    {
        "item_type": "found",
        "title": "Water Bottle",
        "category": "Accessories",
        "color": "Blue",
        "location_keyword": "Library Floor 1",
        "contact_info": "student54@school.edu",
        "description": "A blue hydroflask."
    }
]

for item in items:
    try:
        res = requests.post(f"{API_URL}/items/", json=item)
        print("Added found item:", res.json().get('title', res.text))
    except Exception as e:
        print("Error adding item:", e)

print("Reporting Lost Item...")
lost_item = {
    "item_type": "lost",
    "title": "My Apple Watch Series 8",
    "category": "Electronics",
    "color": "Black",
    "location_keyword": "Main Library",
    "contact_info": "me@school.edu",
    "description": "I lost my black Apple Watch. It has a visible scratch on the front screen."
}
res = requests.post(f"{API_URL}/items/", json=lost_item)
lost_id = res.json()['id']
print(f"Added lost item with ID {lost_id}")

print("Fetching Matches...")
res = requests.get(f"{API_URL}/matches/{lost_id}")
matches = res.json()
print("Matches found:", len(matches))
for m in matches:
    print(f"Match: {m['item']['title']} - Confidence: {m['confidence_score']}%")
    print(f"Contact Info: {m['item']['contact_info']}")
    print(f"Reasons: {m['match_reasons']}")
    print("---")
