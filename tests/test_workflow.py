from src.healthtech_mail import Appointment, appointment_notification


def test_reminder_contains_schedule_but_no_clinical_details():
    appointment = Appointment("p@example.com", "Jordan", "Dr. Chen", "2026-09-08 09:30", "Asia/Shanghai")
    message = appointment_notification(appointment)
    assert message["to"] == "p@example.com"
    assert "text" not in message
    assert "2026-09-08 09:30" in message["body"]
    assert "diagnosis" not in message["body"].lower()
