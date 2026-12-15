import requests
from bs4 import BeautifulSoup

from checks.broken_link_checker import check_broken_links

url = "https://example.com"

response = requests.get(url, timeout=15)

soup = BeautifulSoup(response.text, "html.parser")

results = check_broken_links(soup, url)

print("\n===== BROKEN LINK CHECK RESULTS =====")

if results:

    for item in results:

        print("URL:", item["url"])
        print("Status:", item["status"])
        print("--------------------------")

else:

    print("No broken links detected.")