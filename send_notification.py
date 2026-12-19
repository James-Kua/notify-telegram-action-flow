"""Send the workflow notification to Telegram, retrying transient errors."""

import json
import os
import sys
import time
import urllib.error
import urllib.request

from format_notification import format_notification

HEADERS = {
    "success": ("✅", "passed!"),
    "failure": ("❌", "failed!"),
    "cancelled": ("⚪", "was cancelled."),
}
RETRYABLE_HTTP = {429, 500, 502, 503, 504}


def build_message(env):
    parts = format_notification(env)
    status = env.get("JOB_STATUS", "").strip().lower()
    emoji, verb = HEADERS.get(status, ("⚠️", f"finished with unknown status '{status or 'not set'}'."))
    return f"{emoji} {parts['workflow']} {verb}\n\n{parts['body']}"


def post(token, payload, timeout=15):
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def send(token, payload, attempts=4, sleep=time.sleep, post=post):
    """Return None on success, or an error description after the last attempt."""
    error = None
    for attempt in range(1, attempts + 1):
        delay = 2 ** attempt
        try:
            post(token, payload)
            return None
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="replace")
            error = f"HTTP {exc.code}: {body}"
            if exc.code not in RETRYABLE_HTTP:
                return error
            try:
                delay = max(delay, json.loads(body)["parameters"]["retry_after"])
            except (ValueError, KeyError, TypeError):
                pass
        except (urllib.error.URLError, OSError) as exc:
            error = f"{type(exc).__name__}: {exc}"
        if attempt < attempts:
            print(f"::warning::Telegram send attempt {attempt}/{attempts} failed ({error}); retrying in {delay}s")
            sleep(delay)
    return error


def main(env):
    if env.get("JOB_STATUS", "").strip().lower() not in HEADERS:
        print("::warning::Pass `status: ${{ job.status }}` to notify-telegram-action-flow; "
              "the action cannot detect the job result by itself.")

    payload = {
        "chat_id": env["TELEGRAM_TO"],
        "text": build_message(env),
        "disable_web_page_preview": env.get("DISABLE_PREVIEW", "true").lower() == "true",
    }
    payload["parse_mode"] = "HTML" if env["MESSAGE_FORMAT"].lower() == "html" else "Markdown"

    error = send(env["TELEGRAM_TOKEN"], payload)
    if error and "can't parse entities" in error:
        print(f"::warning::Telegram rejected the formatting ({error}); resending as plain text")
        del payload["parse_mode"]
        error = send(env["TELEGRAM_TOKEN"], payload)

    if error:
        print(f"::error title=Telegram notification failed::{error}")
        return 1
    print("Telegram notification sent")
    return 0


if __name__ == "__main__":
    sys.exit(main(os.environ))
