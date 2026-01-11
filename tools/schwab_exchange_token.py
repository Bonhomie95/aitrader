import requests

url = "https://api.schwabapi.com/v1/oauth/token"

payload = {
    "grant_type": "authorization_code",
    "code": "C0.b2F1dGgyLmNkYy5zY2h3YWIuY29t.ACQbNMho4hYE0uy8tOo2w922YqZBujp381ax50DHO-M@",
    "client_id": "d2Od60HQAKAFPmBIaiDP9IFWJX9KmThIntJr3ZKmLOrW0mYW",
    "client_secret": "ZvkVBkAAS61pYgpeMVYnGhvbmY7hMm7bBxtlwH7CjSvPY4wy9yX8rGRbM3hsAQvG",
    "redirect_uri": "https://58564bfe97e7.ngrok-free.app/callback",  # must EXACTLY match Schwab portal
}

r = requests.post(url, data=payload, timeout=10)
r.raise_for_status()

tokens = r.json()
print(tokens)
