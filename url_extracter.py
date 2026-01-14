import requests
import xml.etree.ElementTree as ET


def get_sitemap_xml(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        if 'xml' in response.headers.get('Content-Type', ''):
            print("Sitemap fetched successfully.")
            return response.text
        else:
            print("The URL does not contain an XML sitemap.")
            return None
    except requests.RequestException as e:
        print(f"An error occurred while fetching the sitemap: {e}")
        return None


def extract_sitemap_urls(sitemap_content):
    """
    Extract URLs pointing to other sitemaps from the sitemap.xml content.
    :param sitemap_content: XML content of the sitemap as a string
    :return: List of sitemap URLs
    """
    sitemap_urls = []
    try:
        root = ET.fromstring(sitemap_content)
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        for sitemap in root.findall('.//ns:sitemap', namespaces=namespace):
            loc = sitemap.find('ns:loc', namespaces=namespace)
            if loc is not None:
                sitemap_urls.append(loc.text)
    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")
    return sitemap_urls


def extract_page_and_image_details(sitemap_content):
    """
    Extract page URLs and image details from the sitemap content.
    :param sitemap_content: XML content of the sitemap as a string
    :return: List of page URLs and their associated image details
    """
    pages = []
    try:
        # Parse XML content
        root = ET.fromstring(sitemap_content)
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9',
                     'image': 'http://www.google.com/schemas/sitemap-image/1.1'}

        # Iterate over each <url> element
        for url in root.findall('.//ns:url', namespaces=namespace):

            # Extract page URL
            loc = url.find('ns:loc', namespaces=namespace)
            if loc is not None:
                pages.append(loc.text)

    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")
    return pages


# Example usage
if __name__ == "__main__":
    sitemap_url = "https://mithaicana.com/sitemap.xml"
    sitemap_main = get_sitemap_xml(sitemap_url)
    sitemap_content = extract_sitemap_urls(sitemap_main)

    urls = []
    for x in sitemap_content:
        final_sitemap = get_sitemap_xml(x)
        catagory_url = extract_page_and_image_details(final_sitemap)
        for i in catagory_url:
            urls.append(i)

    with open('urls_list.txt', 'w') as file:
        for url in urls:
            file.write(url+'\n')
