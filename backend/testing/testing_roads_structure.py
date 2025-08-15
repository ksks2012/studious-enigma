#!/usr/bin/env python3
import json

# Check roads geojson structure
try:
    with open("./var/taipei_roads.geojson", "r") as f:
        data = json.load(f)
        if "features" in data and len(data["features"]) > 0:
            feature = data["features"][0]
            props = feature.get("properties", {})
            print("Road properties keys:", list(props.keys()))
            print("Sample road properties:", dict(list(props.items())[:5]))
            if "@id" in props:
                print("Road @id format:", props["@id"])
            if "id" in props:
                print("Road id format:", props["id"])
except Exception as e:
    print(f"Error loading roads: {e}")
