
from bs4 import BeautifulSoup

from checks.outdated_content_checker import check_outdated_content

html = """
<html>
<head>
    <title>Sample Website</title>
    <meta name="date" content="2020-05-10">
</head>
<body>
    <h1>Old Website Article</h1>

    <time datetime="2020-05-10">
        Published in 2020
    </time>

    <p>Copyright 2020</p>
</body>
</html>
"""

soup = BeautifulSoup(html, "html.parser")

issues = check_outdated_content(soup)

print("\n===== OUTDATED CONTENT RESULTS =====")

if issues:

    for issue in issues:
        print("-", issue)

else:

    print("No outdated content indicators detected.")
