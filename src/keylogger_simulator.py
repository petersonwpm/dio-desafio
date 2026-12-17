"""A transparent key-event *simulation*; it does not hook the OS keyboard.

The operator types synthetic sample text into this terminal. Optional SMTP
reporting is restricted to loopback so messages stay inside a local Mailpit.
"""
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
import smtplib

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "workspace" / "simulated-key-events.txt"


def record_sample() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    print("SIMULATION ONLY — type synthetic text; do not enter passwords or real data.")
    print("Submit an empty line to finish. Type 'quit' to stop without recording that word.")
    lines = []
    while True:
        value = input("sample> ")
        if value == "quit":
            break
        if value == "":
            break
        lines.append(value)
    timestamp = datetime.now(timezone.utc).isoformat()
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(f"\n--- simulated session {timestamp} ---\n")
        for line in lines:
            handle.write(line + "\n")
    print(f"Recorded {len(lines)} synthetic line(s) in {LOG_FILE}")


def send_to_mailpit() -> None:
    if not LOG_FILE.is_file():
        raise SystemExit("No simulation log found. Run record first.")
    message = EmailMessage()
    message["Subject"] = "AppSec Lab — simulated key-event report"
    message["From"] = "lab-simulator@localhost"
    message["To"] = "analyst@localhost"
    message.set_content(
        "Training-only report. The attachment contains operator-entered synthetic text, "
        "not system-wide keyboard capture.\n"
    )
    message.add_attachment(LOG_FILE.read_bytes(), maintype="text", subtype="plain", filename=LOG_FILE.name)
    # Deliberately fixed to loopback: no external SMTP host can be configured.
    with smtplib.SMTP("127.0.0.1", 1025, timeout=5) as smtp:
        smtp.send_message(message)
    print("Report delivered to local SMTP sink at 127.0.0.1:1025 (Mailpit default SMTP port).")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Transparent key-event simulation")
    parser.add_argument("action", choices=("record", "send"))
    action = parser.parse_args().action
    (record_sample if action == "record" else send_to_mailpit)()
