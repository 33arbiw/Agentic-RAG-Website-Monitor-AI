
from checks.html_change_checker import check_html_change


# Test 1: Same fingerprints
previous_hash = "abc123"
current_hash = "abc123"

result = check_html_change(previous_hash, current_hash)

print("\n===== TEST 1: SAME HTML =====")
print("Changed:", result["changed"])
print("Result:", result["message"])


# Test 2: Different fingerprints
previous_hash = "abc123"
current_hash = "xyz789"

result = check_html_change(previous_hash, current_hash)

print("\n===== TEST 2: CHANGED HTML =====")
print("Changed:", result["changed"])
print("Result:", result["message"])
