def check_accessibility(soup):

    issues = []

    # 1. Check images for alt text
    for image in soup.find_all("img"):

        if image.get("alt") is None:
            issues.append(
                "Image is missing alt attribute"
            )

    # 2. Check buttons for accessible names
    for button in soup.find_all("button"):

        button_text = button.get_text(strip=True)

        if (
            not button_text
            and not button.get("aria-label")
            and not button.get("aria-labelledby")
        ):
            issues.append(
                "Button is missing an accessible name"
            )

    # 3. Check form fields for labels
    for field in soup.find_all(
        ["input", "select", "textarea"]
    ):

        if field.name == "input" and field.get("type") == "hidden":
            continue

        field_id = field.get("id")

        has_label = (
            field_id
            and soup.find("label", attrs={"for": field_id})
        )

        if (
            not has_label
            and not field.get("aria-label")
            and not field.get("aria-labelledby")
        ):
            issues.append(
                "Form field is missing an accessible label"
            )

    # 4. Check webpage language
    html_tag = soup.find("html")

    if html_tag and not html_tag.get("lang"):
        issues.append(
            "Webpage language is not declared"
        )

    return issues