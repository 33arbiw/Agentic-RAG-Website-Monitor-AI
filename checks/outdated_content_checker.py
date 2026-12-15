
from datetime import datetime
import re


def check_outdated_content(soup, years_limit=3):

    issues = []
    current_year = datetime.now().year

    # Check only publication and modification metadata
    date_meta_names = [
        "article:published_time",
        "article:modified_time",
        "date",
        "datePublished",
        "dateModified",
        "last-modified"
    ]

    for tag in soup.find_all("meta"):

        meta_name = (
            tag.get("property")
            or tag.get("name")
            or tag.get("http-equiv")
            or ""
        ).lower()

        if meta_name in [name.lower() for name in date_meta_names]:

            date_value = tag.get("content", "")

            match = re.search(r"\b(19|20)\d{2}\b", date_value)

            if match:
                year = int(match.group())

                if current_year - year >= years_limit:
                    issues.append(
                        f"Potentially outdated publication date: {date_value}"
                    )

    # Check copyright year separately
    text = soup.get_text(" ", strip=True)

    copyright_years = re.findall(
        r"(?:©|Copyright)\s*(\d{4})",
        text,
        re.IGNORECASE
    )

    for year_text in copyright_years:

        year = int(year_text)

        if current_year - year >= years_limit:
            issues.append(
                f"Copyright year may need review: {year}"
            )

    return list(dict.fromkeys(issues))
