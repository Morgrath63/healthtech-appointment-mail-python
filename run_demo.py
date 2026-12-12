import os

from src.healthtech_mail import Appointment, InfraiClient, domain_ready, send_appointment_reminder


def main() -> None:
    client = InfraiClient()
    domain = os.environ.get("SENDING_DOMAIN")
    if domain and not domain_ready(client, domain):
        raise SystemExit("sending domain is not verified")
    appointment = Appointment(
        patient_email=os.environ["DEMO_PATIENT_EMAIL"],
        patient_name="Jordan",
        clinician_name="Dr. Chen",
        starts_at="2026-09-08 09:30",
        timezone="Asia/Shanghai",
    )
    print("message_id:", send_appointment_reminder(client, appointment))


if __name__ == "__main__":
    main()
