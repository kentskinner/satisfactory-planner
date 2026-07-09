import json

with open("docs_1.2_utf-8.json", encoding="utf-8") as f:
    data = json.load(f)

print("--- space elevator part descriptors ---")
for record in data:
    for c in record["Classes"]:
        cn = c.get("ClassName", "")
        if "SpaceElevatorPart" in cn and cn.startswith("Desc_"):
            print(cn, "|", c.get("mDisplayName"))

print()
print("--- space elevator building (phase costs?) ---")
for record in data:
    if "SpaceElevator" in record["NativeClass"]:
        for c in record["Classes"]:
            for k, v in c.items():
                if "SpaceElevatorPart" in str(v) or "Phase" in k:
                    print(k, "=", str(v)[:500])

print()
print("--- schematics mentioning part 10/11/12 ---")
for record in data:
    if "FGSchematic" in record["NativeClass"]:
        for c in record["Classes"]:
            s = json.dumps(c)
            if any(p in s for p in ["SpaceElevatorPart_10", "SpaceElevatorPart_11",
                                    "SpaceElevatorPart_12"]):
                print(c.get("ClassName"), "|", c.get("mDisplayName"), "|",
                      c.get("mType"))
