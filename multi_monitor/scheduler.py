
from datetime import datetime, timezone, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from multi_monitor.storage import get_connection
from agent.monitor_agent import run_monitoring_agent


scheduler = BackgroundScheduler(timezone="UTC")


def scan_authorized_websites():
    """Scan active websites only when their scheduled interval is due."""

    with get_connection() as connection:
        websites = connection.execute(
            """
            SELECT * FROM websites
            WHERE active = 1
              AND recurring_permission = 1
            """
        ).fetchall()

    now = datetime.now(timezone.utc)

    for website in websites:
        website = dict(website)

        last_scan = website["last_scan_at"]
        interval = website["scan_interval_hours"]

        if last_scan:
            try:
                last_scan_time = datetime.fromisoformat(last_scan)

                if last_scan_time.tzinfo is None:
                    last_scan_time = last_scan_time.replace(
                        tzinfo=timezone.utc
                    )

                if now < last_scan_time + timedelta(hours=interval):
                    continue

            except ValueError:
                print("Invalid previous scan time. Skipping website.")
                continue

        try:
            results = run_monitoring_agent(
                website["website_url"],
                scan_mode="full"
            )

            if results is None:
                status = "Failed"
                issue_count = 0
                summary = "Website scan returned no results."
            else:
                status = "Success"
                issue_count = len(results.get("all_issues", []))
                summary = f"Scan completed. Issues found: {issue_count}"

            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO scan_history
                    (website_id, status, issue_count, summary)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        website["id"],
                        status,
                        issue_count,
                        summary
                    )
                )

                connection.execute(
                    """
                    UPDATE websites
                    SET last_scan_at = ?
                    WHERE id = ?
                    """,
                    (now.isoformat(), website["id"])
                )

                connection.commit()

        except Exception as error:
            print(
                f"Monitoring failed for {website['website_url']}: {error}"
            )


def start_scheduler():
    """Start the background scheduler once."""

    if scheduler.running:
        return

    scheduler.add_job(
        scan_authorized_websites,
        trigger="interval",
        minutes=5,
        id="multi_website_monitor",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()
    print("Multi-Website Scheduler started.")
