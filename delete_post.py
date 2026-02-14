"""Delete a LinkedIn post by URN."""
import requests
import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("LINKEDIN_ACCESS_TOKEN")

headers = {
    "Authorization": f"Bearer {token}",
    "X-Restli-Protocol-Version": "2.0.0",
    "LinkedIn-Version": "202502",
}

post_urn = "urn:li:ugcPost:7428193819801673729"
encoded = requests.utils.quote(post_urn, safe="")
url = f"https://api.linkedin.com/rest/posts/{encoded}"

print(f"Deleting: {post_urn}")
resp = requests.delete(url, headers=headers)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text[:300] if resp.text else 'empty (success)'}")
