#!/usr/bin/env python3
import asyncio
import httpx
import time

async def test_nominatim_direct():
    """Test Nominatim API directly"""
    
    locations = [
        "台北車站",
        "Taipei Main Station", 
        "Ximending",
        "台北101"
    ]
    
    for location in locations:
        print(f"\nTesting: {location}")
        
        async with httpx.AsyncClient() as client:
            nominatim_url = "https://nominatim.openstreetmap.org/search"
            params = {
                "q": f"{location}, Taipei, Taiwan",
                "format": "json",
                "limit": 1,
                "bounded": 1,
                "viewbox": "121.3,25.3,121.8,24.8",  # Taipei bounding box
                "accept-language": "zh,en"  # Prefer Chinese, fallback to English
            }
            headers = {
                "User-Agent": "Shadower-Route-App/1.0"
            }
            
            # Respect Nominatim rate limit (1 req/s)
            time.sleep(1)

            try:
                response = await client.get(nominatim_url, params=params, headers=headers)
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        lat = float(data[0]["lat"])
                        lon = float(data[0]["lon"])
                        print(f"Success: [{lat}, {lon}]")
                        print(f"Display name: {data[0].get('display_name', '')}")
                    else:
                        print("No results found")
                else:
                    print(f"Error response: {response.text}")
                    
            except Exception as e:
                print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_nominatim_direct())
