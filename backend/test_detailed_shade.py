#!/usr/bin/env python3
import asyncio
import httpx
import json

async def test_shade_calculation_detail():
    """Test the corrected shade calculation with detailed output"""
    
    # Test multiple coordinate pairs to get different routes
    test_cases = [
        {
            "name": "Short route near Main Station",
            "start": [25.0330, 121.5654],
            "end": [25.0350, 121.5680]
        },
        {
            "name": "Route through park area",
            "start": [25.0320, 121.5650], 
            "end": [25.0380, 121.5720]
        },
        {
            "name": "Longer route",
            "start": [25.0300, 121.5600],
            "end": [25.0400, 121.5750]
        }
    ]
    
    print("Testing Shade Coverage Calculation")
    print("=" * 50)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}")
        print(f"   From: {test_case['start']}")
        print(f"   To: {test_case['end']}")
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://localhost:8000/route", 
                    json=test_case,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Extract results
                    shortest = data['shortest_route']
                    shade = data['shade_route']
                    
                    print(f"   📏 Shortest Route:")
                    print(f"      Distance: {shortest['distance']:.3f} km")
                    print(f"      Shade Score: {shortest['shade_score']:.3f}")
                    print(f"      Path Points: {len(shortest['path'])}")
                    
                    print(f"   🌳 Shade-Optimized Route:")
                    print(f"      Distance: {shade['distance']:.3f} km")
                    print(f"      Shade Score: {shade['shade_score']:.3f}")
                    print(f"      Path Points: {len(shade['path'])}")
                    
                    # Calculate improvements
                    shade_improvement = shade['shade_score'] - shortest['shade_score']
                    distance_increase = shade['distance'] - shortest['distance']
                    
                    print(f"   📊 Comparison:")
                    print(f"      Shade Improvement: {shade_improvement:+.3f}")
                    print(f"      Distance Change: {distance_increase:+.3f} km")
                    
                    if shade_improvement > 0.01:
                        print(f"      ✅ Better shade coverage!")
                    elif abs(shade_improvement) <= 0.01:
                        print(f"      ℹ️  Similar shade coverage")
                    else:
                        print(f"      ⚠️  Worse shade coverage")
                        
                else:
                    print(f"   ❌ API Error: {response.status_code}")
                    print(f"   Response: {response.text}")
                    
        except Exception as e:
            print(f"   ❌ Test failed: {e}")
    
    print("\n" + "=" * 50)
    print("Testing completed!")

if __name__ == "__main__":
    asyncio.run(test_shade_calculation_detail())
