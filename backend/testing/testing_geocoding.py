#!/usr/bin/env python3
import asyncio
import httpx
import json

async def test_geocoding_api():
    """Test the geocoding functionality"""
    
    test_cases = [
        {
            "name": "Coordinates to coordinates",
            "start": [25.0330, 121.5654],
            "end": [25.0380, 121.5720]
        },
        {
            "name": "Place names to coordinates", 
            "start": "台北車站",
            "end": "台北101"
        },
        {
            "name": "Mixed: coordinate to place name",
            "start": [25.0330, 121.5654],
            "end": "信義區"
        },
        {
            "name": "English place names",
            "start": "Taipei Main Station",
            "end": "Ximending"
        }
    ]
    
    print("Testing Geocoding Functionality")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print(f"   Start: {test_case['start']}")
        print(f"   End: {test_case['end']}")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://localhost:8000/route", 
                    json=test_case,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✅ Success!")
                    print(f"      Distance: {data['shortest_route']['distance']:.3f} km")
                    print(f"      Shade Score: {data['shortest_route']['shade_score']:.3f}")
                    
                    # Show first and last coordinates to verify geocoding
                    path = data['shortest_route']['path']
                    if path:
                        print(f"      Route: [{path[0][0]:.4f}, {path[0][1]:.4f}] → [{path[-1][0]:.4f}, {path[-1][1]:.4f}]")
                        
                else:
                    print(f"   ❌ Error: {response.status_code}")
                    error_detail = response.json().get('detail', 'Unknown error')
                    print(f"      {error_detail}")
                    
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    print("\n" + "=" * 50)
    print("Geocoding test completed!")

if __name__ == "__main__":
    asyncio.run(test_geocoding_api())
