from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from clinics.booking import BookingStore, book, cancel
from clinics.reminders import normalise_phone, send_reminders

BAGHDAD = ZoneInfo("Asia/Baghdad")


class FakeSms:
    """Records messages instead of sending them."""

    def __init__(self, fail=False):
        self.sent = []
        self.fail = fail

    def send(self, to, text):
        if self.fail:
            raise ConnectionError("SMS provider is down")
        self.sent.append((to, text))


def test_normalise_iraqi_number():
    assert normalise_phone("0750 123 4567") == "+9647501234567"


def test_keeps_international_number():
    assert normalise_phone("+964 770 765 4321") == "+9647707654321"


def test_sends_reminder_for_tomorrow():
    store = BookingStore()
    tomorrow = datetime(2026, 11, 17, 9, 0, tzinfo=BAGHDAD)
    book(store, "DUH-1", tomorrow, "Layla Hassan", "0750 123 4567")
    now = datetime(2026, 11, 16, 10, 0, tzinfo=BAGHDAD)

    sms = FakeSms()
    assert send_reminders(store.appointments.values(), sms, now) == 1
    assert sms.sent[0][0] == "+9647501234567"


# --- Tests for specs/reminders.md ---

NOW = datetime(2026, 11, 16, 10, 0, tzinfo=BAGHDAD)
TOMORROW_9AM = datetime(2026, 11, 17, 9, 0, tzinfo=BAGHDAD)
TOMORROW_920AM = datetime(2026, 11, 17, 9, 20, tzinfo=BAGHDAD)


class FlakySms(FakeSms):
    """Fails a set number of times, then works. Counts every attempt."""

    def __init__(self, failures):
        super().__init__()
        self.failures = failures
        self.attempts = 0

    def send(self, to, text):
        self.attempts += 1
        if self.attempts <= self.failures:
            raise ConnectionError("SMS provider is down")
        super().send(to, text)


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("770 123 4567", "+9647701234567"),
        ("٠٧٧٠ ١٢٣ ٤٥٦٧", "+9647701234567"),  # Arabic digits
        ("۰۷۷۰ ۱۲۳ ۴۵۶۷", "+9647701234567"),  # Kurdish keyboard digits
        ("01712 345 678", "+8801712345678"),
        ("1712 345 678", "+8801712345678"),
        ("০১৭১২ ৩৪৫ ৬৭৮", "+8801712345678"),  # Bengali digits
        ("+964 770 123 4567", "+9647701234567"),
        ("+880 1712 345 678", "+8801712345678"),
        ("00880 1712 345 678", "+8801712345678"),
    ],
)
def test_normalises_numbers_from_both_countries(typed, expected):
    assert normalise_phone(typed) == expected


@pytest.mark.parametrize("typed", ["", "not a number", "0770 123", "0550 123 4567"])
def test_unrecognised_number_is_not_guessed(typed):
    with pytest.raises(ValueError):
        normalise_phone(typed)


def test_cancelled_patient_gets_no_reminder():
    store = BookingStore()
    appt = book(store, "DUH-1", TOMORROW_9AM, "Layla Hassan", "0750 123 4567")
    cancel(store, appt.appointment_id)

    sms = FakeSms()
    assert send_reminders(store.appointments.values(), sms, NOW) == 0
    assert sms.sent == []


def test_sms_that_works_on_the_third_attempt_is_counted_once():
    store = BookingStore()
    appt = book(store, "DUH-1", TOMORROW_9AM, "Layla Hassan", "0750 123 4567")

    sms = FlakySms(failures=2)
    assert send_reminders(store.appointments.values(), sms, NOW) == 1
    assert len(sms.sent) == 1
    assert appt.reminder_sent


def test_sms_that_always_fails_is_reported_and_not_counted(caplog):
    store = BookingStore()
    appt = book(store, "DUH-1", TOMORROW_9AM, "Layla Hassan", "0750 123 4567")

    sms = FlakySms(failures=100)
    assert send_reminders(store.appointments.values(), sms, NOW) == 0
    assert sms.attempts == 3
    assert not appt.reminder_sent

    errors = [rec.getMessage() for rec in caplog.records if rec.levelname == "ERROR"]
    assert len(errors) == 1
    assert appt.appointment_id in errors[0]
    assert "7501234567" not in caplog.text  # never log the phone number


def test_next_patient_is_reminded_after_three_failed_attempts():
    store = BookingStore()
    book(store, "DUH-1", TOMORROW_9AM, "Layla Hassan", "0750 123 4567")
    book(store, "DUH-1", TOMORROW_920AM, "Omar Ali", "0770 765 4321")

    sms = FlakySms(failures=3)
    assert send_reminders(store.appointments.values(), sms, NOW) == 1
    assert [to for to, _ in sms.sent] == ["+9647707654321"]


def test_unrecognised_number_is_reported_and_next_patient_is_reminded(caplog):
    store = BookingStore()
    bad = book(store, "DUH-1", TOMORROW_9AM, "Layla Hassan", "0770 123")
    book(store, "DUH-1", TOMORROW_920AM, "Omar Ali", "0770 765 4321")

    sms = FakeSms()
    assert send_reminders(store.appointments.values(), sms, NOW) == 1
    assert [to for to, _ in sms.sent] == ["+9647707654321"]
    assert not bad.reminder_sent

    errors = [rec.getMessage() for rec in caplog.records if rec.levelname == "ERROR"]
    assert len(errors) == 1
    assert bad.appointment_id in errors[0]


# ---------------------------------------------------------------
# YOUR TESTS: add your three unusual inputs below.
# Example ideas: a phone number from Bangladesh, an SMS provider
# that is down, or an appointment that was cancelled.
# Run with:  python -m pytest tests/test_reminders.py -v
# ---------------------------------------------------------------
