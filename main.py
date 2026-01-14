import requests
import logging
import json
from concurrent.futures import ThreadPoolExecutor

# Configure logging
logging.basicConfig(
    filename='pagespeed.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Load URLs from the text file
urls = []
with open('urls_list.txt', 'r') as file:
    file_output = file.readlines()
    urls = [line.strip() for line in file_output]

# Google PageSpeed API details
API_KEY = 'AIzaSyDc8TznxlERAyLo_Z7qNMSFmjJbrdECKeQ'
API_ENDPOINT = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed'

# JSON output file
json_file_path = "output.json"
results = []


def get_pagespeed_data(url, strategy):
    """
    Fetch PageSpeed data for a URL using the specified strategy (mobile/desktop).
    """
    params = {
        'url': url,
        'key': API_KEY,
        'strategy': strategy
    }
    response = requests.get(API_ENDPOINT, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        logging.error(
            f'Error fetching data for {url} with strategy {strategy}: {response.status_code}')
        return None


def clean_text(text):
    """
    Remove non-breaking spaces and other unwanted characters from the text.
    """
    if isinstance(text, str):
        return text.replace('\u00a0', ' ').strip()
    return text


def collect_metrics(data, platform, url, entry):
    """
    Collect key metrics from the PageSpeed API response.
    """
    if data:
        lighthouse_result = data.get('lighthouseResult', {})
        categories = lighthouse_result.get('categories', {})
        performance = categories.get('performance', {})
        score = performance.get('score', 0) * 100
        audits = lighthouse_result.get('audits', {})
        fcp = clean_text(audits.get('first-contentful-paint',
                         {}).get('displayValue', 'N/A'))
        lcp = clean_text(audits.get('largest-contentful-paint',
                         {}).get('displayValue', 'N/A'))
        cls = clean_text(audits.get('cumulative-layout-shift',
                         {}).get('displayValue', 'N/A'))
        tbt = clean_text(audits.get('total-blocking-time',
                         {}).get('displayValue', 'N/A'))

        entry["metrics"][platform] = {
            "performance_score": score,
            "first_contentful_paint": fcp,
            "largest_contentful_paint": lcp,
            "cumulative_layout_shift": float(cls) if cls != 'N/A' else cls,
            "total_blocking_time": tbt
        }
    else:
        entry["errors"][platform] = "No data available"


def analyze_url(url):
    """
    Analyze a single URL and collect data for mobile and desktop.
    """
    print(f"Analyzing URL: {url}")
    entry = {
        "url": url,
        "metrics": {
            "mobile": {},
            "desktop": {}
        },
        "errors": {
            "mobile": None,
            "desktop": None
        }
    }

    # Fetch PageSpeed data
    mobile_data = get_pagespeed_data(url, 'mobile')
    desktop_data = get_pagespeed_data(url, 'desktop')

    # Collect metrics
    collect_metrics(mobile_data, 'mobile', url, entry)
    collect_metrics(desktop_data, 'desktop', url, entry)

    # Append results
    results.append(entry)
    print(f"Completed analysis for URL: {url}")


if __name__ == "__main__":
    total_urls = len(urls)
    print(f"Starting analysis for {total_urls} URLs with 2 threads...")

    # Use ThreadPoolExecutor for multithreading
    with ThreadPoolExecutor(max_workers=8) as executor:
        executor.map(analyze_url, urls)

    # Write results to JSON file
    with open(json_file_path, 'w') as json_file:
        json.dump(results, json_file, indent=4)

    print(f"Processing completed. Detailed metrics saved in {json_file_path}")
