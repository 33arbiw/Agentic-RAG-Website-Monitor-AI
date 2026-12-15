import requests
from urllib.parse import urljoin, urlparse


def check_broken_links(soup, website_url):

    broken_links = []
    checked_urls = set()

    links = soup.find_all("a", href=True)

    # Maximum links checked per scan
    max_links = 20

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }

    for link in links[:max_links]:

        href = link.get("href", "").strip()

        # Skip empty links
        if not href:
            continue

        # Skip unsupported links
        if href.startswith((
            "mailto:",
            "tel:",
            "javascript:",
            "data:",
            "#"
        )):
            continue

        # Convert relative URL into full URL
        full_url = urljoin(website_url, href)

        parsed_url = urlparse(full_url)

        # Only check HTTP and HTTPS URLs
        if parsed_url.scheme not in ("http", "https"):
            continue

        # Prevent checking the same URL more than once
        if full_url in checked_urls:
            continue

        checked_urls.add(full_url)

        try:

            response = requests.get(
                full_url,
                timeout=(5, 10),
                allow_redirects=True,
                stream=True,
                headers=headers
            )

            status = response.status_code

            final_url = response.url

            response.close()

            # Confirmed HTTP error
            if status == 404 or status == 410:

                broken_links.append({
                    "url": full_url,
                    "status": status,
                    "type": "Broken Link"
                })

            # Server errors
            elif status >= 500:

                broken_links.append({
                    "url": full_url,
                    "status": status,
                    "type": "Server Error"
                })

            # Access blocked
            elif status == 403 or status == 401:

                broken_links.append({
                    "url": full_url,
                    "status": status,
                    "type": "Access Restricted"
                })

            # Other client errors
            elif status >= 400:

                broken_links.append({
                    "url": full_url,
                    "status": status,
                    "type": "HTTP Error"
                })

            # Redirected URL that ends in an error
            elif final_url and status < 400:

                pass

        except requests.exceptions.Timeout:

            broken_links.append({
                "url": full_url,
                "status": "Timeout",
                "type": "Connection Timeout"
            })

        except requests.exceptions.ConnectionError:

            broken_links.append({
                "url": full_url,
                "status": "Connection Error",
                "type": "Connection Error"
            })

        except requests.exceptions.RequestException:

            broken_links.append({
                "url": full_url,
                "status": "Request Failed",
                "type": "Request Error"
            })

    return broken_links