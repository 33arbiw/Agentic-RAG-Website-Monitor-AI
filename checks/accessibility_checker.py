
def check_accessibility(soup):

    issues = []

    # --------------------------------------------------
    # HELPER: CHECK WHETHER AN ELEMENT HAS AN ACCESSIBLE NAME
    # --------------------------------------------------

    def has_accessible_name(element):

        # 1. Check aria-label
        aria_label = element.get("aria-label")

        if aria_label and aria_label.strip():
            return True

        # 2. Check aria-labelledby
        aria_labelledby = element.get("aria-labelledby")

        if aria_labelledby:

            referenced_ids = aria_labelledby.split()

            for ref_id in referenced_ids:

                referenced_element = soup.find(id=ref_id)

                if (
                    referenced_element
                    and referenced_element.get_text(strip=True)
                ):
                    return True

        # 3. Check title attribute
        title = element.get("title")

        if title and title.strip():
            return True

        # 4. Check associated label using for and id
        element_id = element.get("id")

        if element_id:

            label = soup.find(
                "label",
                attrs={"for": element_id}
            )

            if label and label.get_text(strip=True):
                return True

        # 5. Check whether the element is inside a label
        parent_label = element.find_parent("label")

        if (
            parent_label
            and parent_label.get_text(strip=True)
        ):
            return True

        return False

    # --------------------------------------------------
    # 1. CHECK IMAGES FOR ALT TEXT
    # --------------------------------------------------

    for image in soup.find_all("img"):

        if image.get("alt") is None:

            issues.append(
                "Image is missing alt attribute"
            )

    # --------------------------------------------------
    # 2. CHECK BUTTONS FOR ACCESSIBLE NAMES
    # --------------------------------------------------

    for button in soup.find_all("button"):

        button_text = button.get_text(strip=True)

        image_with_alt = any(
            img.get("alt", "").strip()
            for img in button.find_all("img")
        )

        if (
            not button_text
            and not image_with_alt
            and not has_accessible_name(button)
        ):

            issues.append(
                "Button is missing an accessible name"
            )

    # --------------------------------------------------
    # 3. CHECK FORM FIELDS FOR ACCESSIBLE LABELS
    # --------------------------------------------------

    for field in soup.find_all(
        ["input", "select", "textarea"]
    ):

        field_type = (
            field.get("type", "").lower()
            if field.name == "input"
            else ""
        )

        # Ignore hidden fields
        if field_type == "hidden":
            continue

        # Buttons and similar inputs use their value or alt
        if field_type in ["submit", "button", "reset"]:

            if (
                field.get("value")
                and field.get("value").strip()
            ):
                continue

        if field_type == "image":

            if (
                field.get("alt")
                and field.get("alt").strip()
            ):
                continue

        # Check for accessible name
        if not has_accessible_name(field):

            issues.append(
                "Form field is missing an accessible label"
            )

    # --------------------------------------------------
    # 4. CHECK WEBPAGE LANGUAGE
    # --------------------------------------------------

    html_tag = soup.find("html")

    if html_tag:

        language = html_tag.get("lang")

        if not language or not language.strip():

            issues.append(
                "Webpage language is not declared"
            )

    return issues
