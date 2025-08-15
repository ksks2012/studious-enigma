#!/usr/bin/env python3
import asyncio
import httpx
import json

async def test_shade_route_api():
    """Test the corrected shade route API"""
    
    # Test coordinates in Taipei
    test_request = {
        "start": [25.0330, 121.5654],  # Near Taipei Main Station
        "end": [25.0350, 121.5680]     # A short distance away
    }
    
    # Start the server first
    print("Testing shade route API...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8000/route", 
                json=test_request,
                timeout=30.0
            )
            
            if response.status_code == 200:
                data = response.json()
                print("API Response:")
                print(f"Shortest route distance: {data['shortest_route']['distance']:.3f} km")
                print(f"Shortest route shade score: {data['shortest_route']['shade_score']:.3f}")
                print(f"Shade route distance: {data['shade_route']['distance']:.3f} km")
                print(f"Shade route shade score: {data['shade_route']['shade_score']:.3f}")
                
                # Check if shade route actually has better shade coverage
                shade_improvement = data['shade_route']['shade_score'] - data['shortest_route']['shade_score']
                print(f"Shade improvement: {shade_improvement:.3f}")
                
                if shade_improvement > 0:
                    print("✅ Shade-optimized route has better shade coverage!")
                elif abs(shade_improvement) < 0.001:
                    print("ℹ️  Both routes have similar shade coverage")
                else:
                    print("⚠️  Shortest route has better shade coverage (unexpected)")
            else:
                print(f"API Error: {response.status_code}")
                print(f"Response: {response.text}")
                
    except httpx.ConnectError:
        print("❌ Could not connect to API server at localhost:8000")
        print("Please start the server with: uvicorn main:app --reload")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_shade_route_api())
