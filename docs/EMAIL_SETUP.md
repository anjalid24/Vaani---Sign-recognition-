# Local SMTP setup

See [the current configuration table](../README.md#configuration). Optional SMTP credentials belong in an ignored `.env`, never Git. The transport uses STARTTLS and a timeout. Initial account passwords are not returned by API or logged.

Approval creates an account even if SMTP delivery fails, and reports `email_sent: false`. Account recovery/reset and initial password rotation are not implemented. Do not onboard real organizations until those operational workflows exist. Tests mock all email sends.
