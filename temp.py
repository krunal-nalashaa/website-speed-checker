import sys
import json
import requests
import logging

from concurrent.futures import ThreadPoolExecutor

# Configure logging
logging.basicConfig(
    filename='pagespeed.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def clean_text(text):
    """
    Remove non-breaking spaces and other unwanted characters from the text.
    """
    if isinstance(text, str):
        return text.replace('\u00a0', ' ').strip()
    return text

def get_pagespeed_data(url, strategy):
    """
    Fetch PageSpeed data for a URL using the specified strategy (mobile/desktop).
    """
    API_KEY = 'AIzaSyDc8TznxlERAyLo_Z7qNMSFmjJbrdECKeQ'
    API_ENDPOINT = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed'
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
        fcp = clean_text(audits.get('first-contentful-paint', {}).get('displayValue', 'N/A'))
        lcp = clean_text(audits.get('largest-contentful-paint', {}).get('displayValue', 'N/A'))
        cls = clean_text(audits.get('cumulative-layout-shift', {}).get('displayValue', 'N/A'))
        tbt = clean_text(audits.get('total-blocking-time', {}).get('displayValue', 'N/A'))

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
    logging.info(f"Analyzing URL: {url}")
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

    logging.info(f"Completed analysis for URL: {url}")
    return entry


if __name__ == "__main__":
    # Accept input and output file paths as command-line arguments
    if len(sys.argv) != 3:
        print("Usage: python script.py <input_file> <output_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # Load URLs from the input file
    with open(input_file, 'r') as file:
        urls = [line.strip() for line in file.readlines()]

    # Results list
    results = []

    # Analyze URLs using a thread pool
    logging.info(f"Starting analysis for {len(urls)} URLs...")
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(analyze_url, urls))

    # Write results to the output file
    with open(output_file, 'w') as json_file:
        json.dump(results, json_file, indent=4)

    logging.info(f"Processing completed. Results saved in {output_file}")

