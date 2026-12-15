
import json
import os


HISTORY_FILE = "website_fingerprints.json"


def check_html_change(url, current_hash):

    history = {}

    # Load previously saved fingerprints
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as file:
                history = json.load(file)

        except (json.JSONDecodeError, OSError):
            history = {}

    previous_hash = history.get(url)

    # Save the current fingerprint
    history[url] = current_hash

    with open(HISTORY_FILE, "w") as file:
        json.dump(history, file, indent=4)

    # First scan
    if previous_hash is None:
        return {
            "changed": None,
            "message": "First scan completed. Baseline fingerprint saved."
        }

    # Compare fingerprints
    if previous_hash == current_hash:
        return {
            "changed": False,
            "message": "No HTML changes detected."
        }

    return {
        "changed": True,
        "message": "HTML content has changed since the previous scan."
    }
