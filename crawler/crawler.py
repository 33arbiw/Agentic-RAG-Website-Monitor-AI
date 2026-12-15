
import requests
import hashlib
from bs4 import BeautifulSoup


def scan_website(url):
    url = url.strip()

    if not url.startswith(("https://", "http://")):
        url = "https://" + url

    try:
        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "WebsiteMonitorAI/1.0"}
        )

        soup = BeautifulSoup(response.text, "html.parser")

        # Generate HTML fingerprint
        html_hash = hashlib.sha256(response.content).hexdigest()

        # Extract website title
        title_tag = soup.find("title")
        title = (
            title_tag.get_text(strip=True)
            if title_tag
            else "Missing"
        )

        # Return website scan results
        return {
            "url": url,
            "final_url": response.url,
            "html_hash": html_hash,
            "status_code": response.status_code,
            "title": title,
            "links_count": len(soup.find_all("a", href=True)),
            "images_count": len(soup.find_all("img")),
            "headings_count": len(soup.find_all(["h1", "h2", "h3"])),
            "soup": soup
        }

    except requests.RequestException as error:
        print("Website scan failed:", error)
        return None


if __name__ == "__main__":
    website_url = input("Enter website URL: ").strip()

    if website_url:
        data = scan_website(website_url)

        if data:
            print("\n===== WEBSITE SCAN RESULTS =====")
            print("Website:", data["url"])
            print("Final URL:", data["final_url"])
            print("HTTP Status:", data["status_code"])
            print("Page Title:", data["title"])
            print("Links Found:", data["links_count"])
            print("Images Found:", data["images_count"])
            print("Headings Found:", data["headings_count"])
            print("HTML Fingerprint:", data["html_hash"])

    else:
        print("Please enter a website URL.")
