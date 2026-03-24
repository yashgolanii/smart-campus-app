import requests
import os

API_URL = "http://localhost:8000/api"

def create_item(data, filepath=None):
    if filepath and os.path.exists(filepath):
        with open(filepath, "rb") as f:
            files = {"image": (os.path.basename(filepath), f, "image/png")}
            res = requests.post(f"{API_URL}/items/", data=data, files=files)
            print("Status:", res.status_code, "| Item:", data.get("title"))
            return res.json().get("id") if res.status_code == 200 else None
    else:
        res = requests.post(f"{API_URL}/items/", data=data)
        print("Status:", res.status_code, "| Item:", data.get("title"))
        return res.json().get("id") if res.status_code == 200 else None

img_wallet_found = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\wallet_found_1774380894668.png"
img_wallet_lost = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\wallet_lost_1774380911127.png"
img_macbook_found = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\macbook_found_1774380925195.png"
img_macbook_lost = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\macbook_lost_1774380954035.png"
img_keys_found = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\keys_found_1774380971861.png"
img_blue_bottle_lost = r"C:\Users\yashg\.gemini\antigravity\brain\6f5eaa34-4e42-4e00-9d59-3550707449df\blue_bottle_lost_1774379757235.png"

items_with_images = [
    (
        {
            "item_type": "found",
            "title": "Black Leather Wallet",
            "description": "Found a black leather wallet near the cafeteria entrance. Genuine leather, bi-fold.",
            "category": "Accessories",
            "color": "Black",
            "location_keyword": "Cafeteria",
            "contact_info": "security@campus.edu"
        }, img_wallet_found
    ),
    (
        {
            "item_type": "found",
            "title": "Apple MacBook Pro",
            "description": "Silver 14-inch MacBook Pro found in Library Study Room B. Has a small scratch on the bottom.",
            "category": "Electronics",
            "color": "Silver",
            "location_keyword": "Library Study Room B",
            "contact_info": "library_desk@campus.edu"
        }, img_macbook_found
    ),
    (
        {
            "item_type": "found",
            "title": "Dorm Keys",
            "description": "Set of 3 keys on a red lanyard found on a gym treadmill.",
            "category": "Accessories",
            "color": "Red",
            "location_keyword": "Gym Locker Room",
            "contact_info": "gym_admin@campus.edu"
        }, img_keys_found
    )
]

lost_items = [
    (
        {
            "item_type": "lost",
            "title": "My Wallet",
            "description": "I lost my black leather wallet somewhere near the cafeteria. Here is a picture of me holding it.",
            "category": "Accessories",
            "color": "Black",
            "location_keyword": "Cafeteria",
            "contact_info": "student1@campus.edu"
        }, img_wallet_lost
    ),
    (
        {
            "item_type": "lost",
            "title": "MacBook Pro M2",
            "description": "Left my silver Macbook Pro in the library yesterday studying.",
            "category": "Electronics",
            "color": "Silver",
            "location_keyword": "Library",
            "contact_info": "student2@campus.edu"
        }, img_macbook_lost
    ),
    (
        {
            "item_type": "lost",
            "title": "Hydroflask",
            "description": "Lost my blue water bottle somewhere outside.",
            "category": "Accessories",
            "color": "Blue",
            "location_keyword": "Campus",
            "contact_info": "student3@campus.edu"
        }, img_blue_bottle_lost
    )
]

print("Seeding Database...")
for data, img in items_with_images + lost_items:
    create_item(data, img)

print("\nDone! Database is highly populated with realistic generated imagery!")
