# Patient-safe appointment reminders

This Python service sends a short appointment reminder and checks a sending domain before delivery. Infrai keeps the integration to one `INFRAI_API_KEY` and plain REST calls, so the operational path stays visible to a compliance-minded backend team.

## Run the decision locally

The business input is an `Appointment` with patient email, patient name, clinician, start time, and timezone. `appointment_notification` returns a text-only message with the schedule and no clinical details.

```bash
python3 -m pytest -q
```

The test expects the recipient and schedule in the message and confirms that a diagnosis is absent.

## Send after domain verification

Set `INFRAI_API_KEY` and, for the runnable example, `DEMO_PATIENT_EMAIL`. Set `SENDING_DOMAIN` to inspect its SPF/DKIM/DMARC verification state. Then run:

```bash
python3 run_demo.py
```

`domain_ready` reads `verification.status` from `GET /v1/email/domain/get/{domain}`. A ready appointment uses `infrai.email.send` semantics through `POST /v1/email/send`; the response envelope is decoded before `message_id` is read. The example intentionally uses the service's default sender while the domain is being onboarded.

## Files

`src/healthtech_mail.py` contains the typed input, decision function, small HTTP client, and domain check. `run_demo.py` is the executable path. The focused pytest covers the patient-safety decision rather than only the transport helper.

## License

MIT

## Before you deploy: Healthtech Appointment Mail Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Healthtech Appointment Mail Python.

**Account & key**

**Healthtech Appointment Mail Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Healthtech Appointment Mail Python: Email deliverability (required for real sending)**
- **Healthtech Appointment Mail Python:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Healthtech Appointment Mail Python:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Healthtech Appointment Mail Python:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
