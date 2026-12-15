import requests
from bs4 import BeautifulSoup
from checks.seo_checker import check_html

url = "https://example.com"

response = requests.get(url, timeout=15)
soup = BeautifulSoup(response.text, "html.parser")

issues = check_html(soup)

print("SEO CHECK RESULTS")

if issues:
    for issue in issues:
        print("-", issue)
else:
    print("No issues found by these checks.")