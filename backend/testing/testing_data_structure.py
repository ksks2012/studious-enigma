#!/usr/bin/env python3
import json
import sys
import os

# Test shade scores structure
try:
    with open("./var/shade_scores.json", "r") as f:
        shade_data = json.load(f)
        keys = list(shade_data.keys())
        print(f"Shade scores sample keys: {keys[:10]}")
        print(f"Total shade scores: {len(shade_data)}")
        print(f"Sample values: {[shade_data[k] for k in keys[:5]]}")
except Exception as e:
    print(f"Error loading shade scores: {e}")

# Test OSRM node format
print("\nTesting OSRM node format comparison:")
sample_nodes = [623478698, 5261969326, 1239053244, 4961035312, 631990109]
print(f"Sample OSRM nodes: {sample_nodes}")
print(f"As strings: {[str(node) for node in sample_nodes]}")

# Check if any OSRM nodes match shade score keys
try:
    with open("./var/shade_scores.json", "r") as f:
        shade_data = json.load(f)
        shade_keys = set(shade_data.keys())
        
        matches = 0
        for node in sample_nodes:
            if str(node) in shade_keys:
                matches += 1
                print(f"Match found: {node} -> {shade_data[str(node)]}")
        
        print(f"Total matches: {matches}/{len(sample_nodes)}")
except Exception as e:
    print(f"Error checking matches: {e}")
