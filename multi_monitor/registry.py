
import ipaddress
import socket
from urllib.parse import urlparse

from multi_monitor.storage import get_connection


MAX_WEBSITES = 5


def validate_website_url(url):
    url = url.strip()

    if not url:
        return False, "Please enter a website URL."

    if "://" not in url:
        url = "https://" + url

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False, "Only HTTP and HTTPS URLs are allowed."

        if not parsed.hostname:
            return False, "Invalid website URL."

        if parsed.username or parsed.password:
            return False, "URLs containing login credentials are not allowed."

        hostname = parsed.hostname.lower()

        if hostname == "localhost" or hostname.endswith(".localhost"):
            return False, "Localhost URLs are not allowed."

        try:
            addresses = socket.getaddrinfo(
                hostname, None, type=socket.SOCK_STREAM
            )
        except socket.gaierror:
            return False, "Website address could not be resolved."

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False, "Private or non-public network addresses are not allowed."

        return True, url

    except ValueError:
        return False, "Invalid website URL."


def register_website(team_name, website_url, recurring_permission=False):
    team_name = team_name.strip()

    if not team_name:
        return False, "Please enter a team name."

    valid, result = validate_website_url(website_url)

    if not valid:
        return False, result

    with get_connection() as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM websites"
        ).fetchone()[0]

        if count >= MAX_WEBSITES:
            return False, "Maximum of five websites can be registered."

        try:
            connection.execute(
                """
                INSERT INTO websites (
                    team_name,
                    website_url,
                    recurring_permission
                )
                VALUES (?, ?, ?)
                """,
                (team_name, result, int(recurring_permission))
            )

            connection.commit()
            return True, "Website registered successfully."

        except Exception as error:
            return False, f"Registration failed: {error}"


def get_registered_websites():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM websites ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


def pause_website(website_id):
    with get_connection() as connection:
        connection.execute(
            "UPDATE websites SET active = 0 WHERE id = ?",
            (website_id,)
        )
        connection.commit()


def resume_website(website_id):
    with get_connection() as connection:
        connection.execute(
            "UPDATE websites SET active = 1 WHERE id = ?",
            (website_id,)
        )
        connection.commit()


def delete_website(website_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM websites WHERE id = ?",
            (website_id,)
        )
        connection.commit()
