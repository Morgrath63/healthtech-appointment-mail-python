"""Typed appointment notifications for a healthtech service."""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Mapping[str, Any], status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    base_url = "https://api.infrai.cc"

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def _request(self, method: str, path: str, body: Mapping[str, Any] | None = None) -> Mapping[str, Any]:
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(4):
            request = Request(
                f"{self.base_url}{path}",
                data=payload,
                method=method,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            )
            try:
                with urlopen(request, timeout=20) as response:
                    status, raw = response.status, response.read()
            except HTTPError as error:
                status, raw = error.code, error.read()
            except URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error
            envelope = json.loads(raw.decode())
            if status == 429 and attempt < 3:
                retry_after = 2**attempt
                time.sleep(retry_after)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "REQUEST_FAILED"}
                raise InfraiError(str(error.get("code", "REQUEST_FAILED")), error, status)
            if status >= 500:
                raise RuntimeError(f"server response: {status}")
            return envelope
        raise RuntimeError("request retry limit reached")

    def send_email(self, body: Mapping[str, Any], request_id: str) -> Mapping[str, Any]:
        # Call-site idiom: infrai.email.send(payload) maps to this endpoint.
        return self._request("POST", "/v1/email/send", body)

    def get_domain(self, domain: str) -> Mapping[str, Any]:
        return self._request("GET", f"/v1/email/domain/get/{domain}")


@dataclass(frozen=True)
class Appointment:
    patient_email: str
    patient_name: str
    clinician_name: str
    starts_at: str
    timezone: str


def appointment_notification(appointment: Appointment) -> dict[str, str]:
    """Return a minimum-necessary reminder, excluding clinical information."""
    return {
        "to": appointment.patient_email,
        "subject": "Appointment reminder",
        "body": (
            f"Hello {appointment.patient_name}, your appointment with "
            f"{appointment.clinician_name} starts {appointment.starts_at} ({appointment.timezone})."
        ),
    }


def send_appointment_reminder(client: InfraiClient, appointment: Appointment) -> str:
    result = client.send_email(appointment_notification(appointment), request_id=appointment.patient_email)
    return str(result["data"]["message_id"])


def domain_ready(client: InfraiClient, domain: str) -> bool:
    result = client.get_domain(domain)
    verification = result.get("data", {}).get("verification", {})
    return verification.get("status") == "verified"
