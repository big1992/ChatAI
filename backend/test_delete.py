import requests
import asyncio
import os
import sys

# Backend URL
API_URL = "http://localhost:3001/api"

def test_delete_chat():
    print("🧪 Testing Delete Chat Functionality\n")
    
    # 1. Create dummy conversations
    print("1. Creating dummy conversations...")
    try:
        # Chat 1
        res1 = requests.post(f"{API_URL}/chat", json={"message": "Hello 1"})
        chat1_id = res1.json()["data"]["conversationId"]
        print(f"   Created Chat 1: {chat1_id}")
        
        # Chat 2
        res2 = requests.post(f"{API_URL}/chat", json={"message": "Hello 2"})
        chat2_id = res2.json()["data"]["conversationId"]
        print(f"   Created Chat 2: {chat2_id}")
        
    except Exception as e:
        print(f"   ❌ Failed to create chats: {e}")
        return

    # 2. Delete single chat
    print(f"\n2. Deleting Chat 1 ({chat1_id})...")
    res = requests.delete(f"{API_URL}/chat/{chat1_id}")
    if res.status_code == 200:
        print("   ✅ Delete successful")
    else:
        print(f"   ❌ Delete failed: {res.text}")
        
    # Verify deletion by trying to get (simulated by deleting again which should fail or list check)
    # We'll check if file exists (backend side check logic simpler here)
    res_check = requests.delete(f"{API_URL}/chat/{chat1_id}")
    if res_check.status_code == 404:
        print("   ✅ Verified: Chat not found (404)")
    else:
        print(f"   ❌ Warning: Chat still exists or delete returned {res_check.status_code}")

    # 3. Clear all chats
    print("\n3. Clearing all conversations...")
    res_clear = requests.delete(f"{API_URL}/chat")
    if res_clear.status_code == 200:
        print(f"   ✅ Clear successful: {res_clear.json()['message']}")
    else:
        print(f"   ❌ Clear failed: {res_clear.text}")
        
    # Verify Chat 2 is gone
    res_check2 = requests.delete(f"{API_URL}/chat/{chat2_id}")
    if res_check2.status_code == 404:
        print("   ✅ Verified: Chat 2 gone")
    else:
        print("   ❌ Warning: Chat 2 still exists")

    print("\n✅ Test Complete")

if __name__ == "__main__":
    test_delete_chat()
