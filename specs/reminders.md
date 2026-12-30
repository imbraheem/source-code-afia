# Spec: Sending reminders to users

## Goal
Fix SMS reminders for appointments. Reminders are not reaching users, and some are getting reminders when they have cancelled them.

## Context
- SMS reminder functions are found in clinics\reminders.py
- Phone numbers are normalised with normalise_phone, which finds the country from the first digits of the number

## Behaviour
- Only normalise non-normalised phone numbers based on the first digits of the number, where its 07xx or 7xx for Iraqi and 01x or just 1x for Bangladeshi, examples:
(Iraqi number: 770 123 4567 -> +964 770 123 4567)
(Iraqi number in Arabic digits: ٠٧٧٠ ١٢٣ ٤٥٦٧ -> +964 770 123 4567)
(Bangladeshi number: 01712 345 678 -> +880 1712 345 678)
(already prefixed/normalized number: +964 770 123 4567 -> no change -> +964 770 123 4567)
- Both countries have 10 digits after the first 0 is dropped. The spaces above are only for reading: the SMS provider gets the number without them (+9647701234567).
- A number that is not recognised is not guessed. No SMS is sent and the ID is reported to the call centre.

- Cancelled users do not get reminded.
- Dashboard only updates when an SMS reminder is confirmed sent with the SMS provider without error. Upon failure it tries again, up to 3 attempts in total, and if it completely fails, the ID gets reported to the call centre (as an error in the log).

## Limits
- Do not add libraries.
- Only change clinics/reminders.py and tests/test_reminders.py.
- Do not change when reminders are sent (appointments in the next 24 hours).
- Ask me before changing any function that other files import.

## Acceptance Criteria
- [ ] Users in Cox Bazar, Duhok and Ninewa have their phone numbers normalised correctly, leading to the SMS being able to be sent properly
- [ ] Every phone example above has a passing test
- [ ] Users who have cancelled do not get a reminder
- [ ] The sent count goes up only when an SMS succeeds
- [ ] After 3 failed attempts, or for an unrecognised number, the ID is reported, and the next patient still gets their reminder
- [ ] Existing appointments do not change

## Checks
- `ruff check .` (lint)
- `python -m pytest -v` (tests)
- `bandit -r clinics -q` (common security mistakes)