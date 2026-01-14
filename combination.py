import json

# Combine results from separate JSON files
results = []
for file_name in ['output1.json', 'output2.json', 'output3.json']:
    with open(file_name, 'r') as f:
        results.extend(json.load(f))

# Save combined results
with open('final_output.json', 'w') as f:
    json.dump(results, f, indent=4)

