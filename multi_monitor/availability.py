
import requests


def check_website_availability(url):
    """
    Check whether a registered website is reachable.
    Downloads response headers without downloading the full page.
    """

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        response = requests.get(
            url,
            timeout=(5, 10),
            allow_redirects=True,
            stream=True,
            headers={
                "User-Agent": "WebsiteMonitorAI/1.0"
            }
        )

        status_code = response.status_code
        final_url = response.url
        response.close()

        if 200 <= status_code < 400:
            status = "Online"
            message = "Website is responding."

        elif 400 <= status_code < 500:
            status = "Reachable - HTTP Error"
            message = f"Website responded with HTTP {status_code}."

        else:
            status = "Server Error"
            message = f"Website server returned HTTP {status_code}."

        return {
            "status": status,
            "status_code": status_code,
            "final_url": final_url,
            "message": message
        }

    except requests.RequestException as error:
        return {
            "status": "Offline",
            "status_code": None,
            "final_url": url,
            "message": str(error)
        }
