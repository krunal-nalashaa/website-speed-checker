import json
import pandas as pd

# Load the JSON file
with open('output.json', 'r') as file:
    data = json.load(file)

expected_performance = 50

# Collect URLs with missing metrics or performance scores below 80
results = []

for entry in data:
    url = entry['url']
    errors = entry.get('errors', {})
    metrics = entry.get('metrics', {})

    for device, device_metrics in metrics.items():
        if not device_metrics:  # Missing metrics
            results.append({"url": url, "device": device,
                           "issue": "Missing metrics"})
        else:
            performance_score = device_metrics.get('performance_score')
            if performance_score is not None and performance_score < expected_performance:
                results.append({
                    "url": url,
                    "device": device,
                    "issue": f"below {expected_performance}: {performance_score}"
                })

# Convert results to a DataFrame and save to JSON
df_results = pd.DataFrame(results)
df_results.to_json('performance_analysis_results.json',
                   orient='records', indent=4)
