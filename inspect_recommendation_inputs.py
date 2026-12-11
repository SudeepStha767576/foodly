
import pandas as pd
import re

# Display all meal records
meals = pd.read_csv("dataset/meals.csv")

print("\nALL AVAILABLE MEALS")
print("=" * 60)
print(meals.to_string(index=False))

# Inspect profile form fields
with open("templates/profile.html", "r", encoding="utf-8") as file:
    html = file.read()

print("\nPROFILE FORM OPTIONS")
print("=" * 60)

for match in re.finditer(r'<select\b[^>]*name=["\']([^"\']+)["\'][^>]*>(.*?)</select>', html, re.S):
    field_name = match.group(1)
    options = re.findall(
        r'<option\b[^>]*value=["\']([^"\']*)["\']',
        match.group(2)
    )

    print(f"\n{field_name}:")
    print(options)

print("\nINSPECTION FINISHED")
