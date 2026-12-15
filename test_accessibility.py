print("ACCESSIBILITY TEST STARTED")

from bs4 import BeautifulSoup
from checks.accessibility_checker import check_accessibility

html = """
<html>
<head><title>Test</title></head>
<body>
    <img src="photo.jpg">
    <button></button>
    <input type="text">
</body>
</html>
"""

soup = BeautifulSoup(html, "html.parser")

print("Checking website...")

issues = check_accessibility(soup)

print("\nACCESSIBILITY RESULTS:")

for issue in issues:
    print("-", issue)

print("\nTEST COMPLETED")