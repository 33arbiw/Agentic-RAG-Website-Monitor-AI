
def check_html(soup, is_likely_dynamic=False):
    issues = []

    # Detect whether the initial HTML may be incomplete
    if is_likely_dynamic:
        return issues

    # 1. Check the page title
    title = soup.find("title")

    if not title or not title.get_text(strip=True):
        issues.append("Missing page title")

    # 2. Check the meta description
    description = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    if (
        not description
        or not description.get("content", "").strip()
    ):
        issues.append("Missing meta description")

    # 3. Check the H1 heading
    h1 = soup.find("h1")

    if not h1 or not h1.get_text(strip=True):
        issues.append("Missing H1 heading")

    # 4. Check images for alt text
    images = soup.find_all("img")

    for image in images:
        if not image.get("alt", "").strip():
            issues.append("Image missing alt text")

    return issues
