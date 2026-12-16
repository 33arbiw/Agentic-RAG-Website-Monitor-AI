
import hashlib
import requests
import subprocess
import sys
import time

from pathlib import Path
from functools import lru_cache
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


# --------------------------------------------------
# PLAYWRIGHT CHROMIUM SETUP
# --------------------------------------------------

@lru_cache(maxsize=1)
def ensure_chromium_installed():

    with sync_playwright() as p:
        chromium_path = Path(p.chromium.executable_path)

    if not chromium_path.is_file():

        print("Chromium not found. Installing...")

        subprocess.run(
            [
                sys.executable,
                "-m",
                "playwright",
                "install",
                "chromium"
            ],
            check=True
        )

    if not chromium_path.is_file():
        raise RuntimeError("Chromium installation failed.")

    print("Chromium is ready.")



def extract_page_html(page):

    """
    Extract the actual website HTML.
    Wait dynamically for Streamlit iframe content.
    """

    # Check the main page first.
    main_html = page.content()

    main_soup = BeautifulSoup(
        main_html,
        "html.parser"
    )

    main_text = main_soup.get_text(
        " ",
        strip=True
    )

    if len(main_text) > 200:
        return main_html, page.url

    print("Waiting for application content...")

    # Wait up to 12 seconds for the actual app iframe.
    deadline = time.perf_counter() + 12

    while time.perf_counter() < deadline:

        for frame in page.frames:

            try:

                if (
                    not frame.url
                    or frame == page.main_frame
                ):
                    continue

                body = frame.locator("body")

                if body.count() == 0:
                    continue

                frame_text = body.inner_text(
                    timeout=1000
                )

                if (
                    "Website Monitoring Control Centre" in frame_text
                    or "Website Monitor AI" in frame_text
                    or "Website Scanner" in frame_text
                ):

                    print(
                        "Streamlit application iframe detected."
                    )

                    return frame.content(), frame.url

            except Exception:
                continue

        page.wait_for_timeout(500)

    # Fall back to the main page if no application iframe appears.
    print("No suitable application iframe found.")

    return main_html, page.url


# --------------------------------------------------
# WEBSITE SCANNER
# --------------------------------------------------

def scan_website(url):

    url = url.strip()

    if not url.startswith(("https://", "http://")):
        url = "https://" + url

    try:

        print("\nStarting browser-based website scan...")

        start_time = time.perf_counter()

        ensure_chromium_installed()

        with sync_playwright() as p:

            browser = p.chromium.launch(
                headless=True
            )

            page = browser.new_page(
                user_agent="WebsiteMonitorAI/1.0"
            )

            try:

                response = page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                # Wait briefly for dynamic page content.
                try:
                    page.wait_for_load_state(
                        "networkidle",
                        timeout=3000
                    )
                except Exception:
                    pass

                # Extract actual application HTML.
                html_content, final_url = extract_page_html(page)

                status_code = (
                    response.status
                    if response is not None
                    else None
                )

                print("Browser-based scan successful.")

            finally:

                browser.close()

        # --------------------------------------------------
        # HTML ANALYSIS
        # --------------------------------------------------

        soup = BeautifulSoup(
            html_content,
            "html.parser"
        )

        html_hash = hashlib.sha256(
            html_content.encode("utf-8")
        ).hexdigest()

        title_tag = soup.find("title")

        title = (
            title_tag.get_text(strip=True)
            if title_tag
            else "Missing"
        )

        html_size_kb = round(
            len(html_content.encode("utf-8")) / 1024,
            2
        )

        total_time = round(
            time.perf_counter() - start_time,
            2
        )

        print(
            "Crawler completed in",
            total_time,
            "seconds."
        )

        return {
            "url": url,
            "final_url": final_url,
            "html_hash": html_hash,
            "status_code": status_code,
            "title": title,

            "links_count": len(
                soup.find_all("a", href=True)
            ),

            "images_count": len(
                soup.find_all("img")
            ),

            "headings_count": len(
                soup.find_all(["h1", "h2", "h3"])
            ),

            "is_likely_dynamic": False,
            "html_size_kb": html_size_kb,
            "soup": soup
        }

    except Exception as browser_error:

        print(
            "Browser scan failed:",
            browser_error
        )

        print("Trying requests fallback...")

        try:

            response = requests.get(
                url,
                timeout=15,
                headers={
                    "User-Agent": "WebsiteMonitorAI/1.0"
                }
            )

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            html_hash = hashlib.sha256(
                response.content
            ).hexdigest()

            title_tag = soup.find("title")

            title = (
                title_tag.get_text(strip=True)
                if title_tag
                else "Missing"
            )

            page_text = soup.get_text(
                " ",
                strip=True
            )

            is_likely_dynamic = (
                len(page_text) < 500
                and (
                    "streamlit" in response.text.lower()
                    or "_stcore" in response.text.lower()
                )
            )

            html_size_kb = round(
                len(response.content) / 1024,
                2
            )

            return {
                "url": url,
                "final_url": response.url,
                "html_hash": html_hash,
                "status_code": response.status_code,
                "title": title,

                "links_count": len(
                    soup.find_all("a", href=True)
                ),

                "images_count": len(
                    soup.find_all("img")
                ),

                "headings_count": len(
                    soup.find_all(["h1", "h2", "h3"])
                ),

                "is_likely_dynamic": is_likely_dynamic,
                "html_size_kb": html_size_kb,
                "soup": soup
            }

        except requests.RequestException as error:

            print("Website scan failed:", error)

            return None


# --------------------------------------------------
# DIRECT TEST
# --------------------------------------------------

if __name__ == "__main__":

    website_url = input(
        "Enter website URL: "
    ).strip()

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
            print("HTML Size:", data["html_size_kb"], "KB")

            print(
                "Likely JavaScript Rendered:",
                data["is_likely_dynamic"]
            )

            print("HTML Fingerprint:", data["html_hash"])

        else:

            print("Website scan failed.")

    else:

        print("Please enter a website URL.")
