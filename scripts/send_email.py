"""Send the todo-pipeline build notification email (CSC336 Assignment 3).

Called from the Jenkinsfile 'Email Notification' stage and from the
post-build block (on failure, when the stage was skipped).

Credentials come from the Jenkins credential ID 'gmail-smtp'
(username = Gmail address, password = Gmail app password), which
Jenkins injects as SMTP_USER / SMTP_PASS. The email is sent to the
same Gmail address, with the build number, status and Jenkins build
URL in the body and report.xml attached when it exists.

If 'gmail-smtp' has not been added in Jenkins, withCredentials fails
before this script runs and the Jenkinsfile logs a warning instead.
"""
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage


def main():
    user = os.environ.get("SMTP_USER", "")
    password = os.environ.get("SMTP_PASS", "")
    if not user or not password:
        print("SMTP_USER / SMTP_PASS are not set; gmail-smtp credential is missing.")
        return 1
    build_number = os.environ.get("BUILD_NUMBER", "?")
    build_url = os.environ.get("BUILD_URL", "")
    status = os.environ.get("NOTIFY_STATUS", os.environ.get("BUILD_STATUS", "UNKNOWN"))
    job_name = os.environ.get("JOB_NAME", "todo-pipeline")
    subject = f"{job_name} build #{build_number}: {status}"
    body = (
        f"CSC336 Assignment 3 - todo-pipeline\n"
        f"Build number: {build_number}\n"
        f"Status: {status}\n"
        f"Jenkins build URL: {build_url}\n"
    )
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = user
    msg.set_content(body)
    if os.path.exists("report.xml"):
        with open("report.xml", "rb") as handle:
            msg.add_attachment(
                handle.read(),
                maintype="application",
                subtype="xml",
                filename="report.xml",
            )
        print("Attached report.xml")
    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls(context=context)
        server.login(user, password)
        server.send_message(msg)
    print(f"Email notification sent to {user} for build #{build_number} ({status})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
