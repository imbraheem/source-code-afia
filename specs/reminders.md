# Spec: Sending reminders to users

## Goal
Fix SMS reminders for appointments. Reminders are not reaching users, and some are getting reminders when they have cancelled them.

## Context
- SMS reminder functions are found in clinics\reminders.py
- Phone numbers are normalised with normalise_phone and per country number

## Behaviour
- Users get reminded a day before each appointment based on a clinic's local time, examples:
(booked 8pm 2 days ago - appointment today 5pm -> reminded at 00:00 the day after)
(booked 5pm 1 day ago - appointment today 6pm -> reminded at 00:00 the same day)
(booked 7pm today - appointment in 2 hours -> no reminders)
- Only normalise non-normalised phone numbers based on country of clinic, examples:
(Iraqi number: 770 123 4567 -> +964 770 123 4567)
(Bangladeshi number: 014 123 4567 -> +880 014 123 4567)
(already prefixed/normalized number: +964 770 123 4567 -> no change -> +964 770 123 4567)
- Cancelled users do not get reminded.
- Dashboard only updates when an SMS reminder is confirmed sent with the SMS provider without error. Upon failure it retries a limited number of times, and if it completely fails, the ID gets reported to the call centre.

## Limits
- Do not add libraries.
- Do not change clinics/booking and the Appointment class.
- Ask me before changing any function that other files import.

## Acceptance Criteria
- [ ] Users in Cox Bazar, Duhok and Ninewa receive SMS reminder messages
- [ ] Users who have cancelled do not get a reminder
- [ ] Existing appointments do not change

## Checks
- `ruff check .` (lint)
- `python -m pytest -v` (tests)
- `bandit -r clinics -q` (common security mistakes)