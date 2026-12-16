"""
passenger_availability_analyzer.py
====================================
Production-Quality Passenger Availability Analyzer
Smart Bus Ticket Reservation System — Pakistan

Architecture:
  - Pure deterministic logic. No AI/ML APIs.
  - Stateless: receives data, returns AnalysisResult.
  - Fully testable without a database.
  - Service layer supplies all input data.

Decision Levels:
  ALLOW   — booking is safe to proceed
  WARNING — proceed with caution, flag for review
  BLOCK   — booking must be rejected

Risk Score: 0–100 (higher = more risk)

Rules:
  R1  Same schedule duplicate          → BLOCK
  R2  Overlapping travel time          → BLOCK
  R3  Physically impossible travel     → BLOCK  (city distance + travel time)
  R4  Very tight connection window     → WARNING
  R5  Too many concurrent active bookings → WARNING
  R6  Repeated booking/cancellation pattern → WARNING
  R7  Cancelled bookings are ignored entirely
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
import logging

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class BookingStatus(str, Enum):
    ACTIVE = "active"
    CONFIRMED = "confirmed"
    PENDING = "pending"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class Decision(str, Enum):
    ALLOW = "ALLOW"
    WARNING = "WARNING"
    BLOCK = "BLOCK"


# ---------------------------------------------------------------------------
# Data Classes
# ---------------------------------------------------------------------------

@dataclass
class Booking:
    """
    Represents a single booking record supplied by the service layer.
    Cancelled bookings should still be passed in — the analyzer filters them (Rule 7).
    """
    booking_id: str
    schedule_id: str
    origin: str                  # city name, e.g. "Karachi"
    destination: str             # city name, e.g. "Lahore"
    departure_datetime: datetime
    arrival_datetime: datetime
    status: BookingStatus
    cancelled_at: Optional[datetime] = None  # populated if status == CANCELLED
    created_at: datetime = field(default_factory=datetime.utcnow)

    def is_active(self) -> bool:
        """Rule 7: cancelled bookings are ignored."""
        return self.status not in (BookingStatus.CANCELLED,)

    def duration_hours(self) -> float:
        delta = self.arrival_datetime - self.departure_datetime
        return delta.total_seconds() / 3600

    def overlaps_with(self, other: "Booking") -> bool:
        """True if travel windows intersect (inclusive boundary)."""
        return (
            self.departure_datetime < other.arrival_datetime
            and other.departure_datetime < self.arrival_datetime
        )

    def normalized_origin(self) -> str:
        return self.origin.strip().lower()

    def normalized_destination(self) -> str:
        return self.destination.strip().lower()


@dataclass
class AnalysisResult:
    """
    Returned by PassengerAvailabilityAnalyzer.analyze().
    Serialise with .to_dict() for JSON transport.
    """
    decision: Decision
    risk_score: int              # 0–100
    reason: str                  # primary human-readable reason
    warnings: list[str] = field(default_factory=list)
    blocking_rules: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "decision": self.decision.value,
            "risk_score": self.risk_score,
            "reason": self.reason,
            "warnings": self.warnings,
            "blocking_rules": self.blocking_rules,
            "metadata": self.metadata,
        }


# ---------------------------------------------------------------------------
# Pakistan City Distance & Travel-Time Configuration
# ---------------------------------------------------------------------------

# Minimum realistic travel time (hours) between city pairs by road/bus.
# Based on Pakistan inter-city bus travel realities (not flight time).
# Symmetric: (A, B) covers both directions.
# Cities are lowercase-normalised keys.
PAKISTAN_MIN_TRAVEL_HOURS: dict[frozenset, float] = {
    frozenset({"karachi", "lahore"}):       18.0,
    frozenset({"karachi", "islamabad"}):    22.0,
    frozenset({"karachi", "peshawar"}):     24.0,
    frozenset({"karachi", "quetta"}):       12.0,
    frozenset({"karachi", "gilgit"}):       20.0,
    frozenset({"karachi", "skardu"}):       22.0,
    frozenset({"karachi", "hunza"}):        22.0,
    frozenset({"karachi", "chitral"}):      26.0,
    frozenset({"karachi", "abbottabad"}):   20.0,
    frozenset({"karachi", "swat"}):         22.0,
    frozenset({"karachi", "sukkur"}):        6.0,
    frozenset({"karachi", "multan"}):       12.0,
    frozenset({"karachi", "faisalabad"}):   16.0,
    frozenset({"lahore", "islamabad"}):      5.0,
    frozenset({"lahore", "rawalpindi"}):     5.0,
    frozenset({"lahore", "faisalabad"}):     2.5,
    frozenset({"lahore", "multan"}):         5.0,
    frozenset({"lahore", "peshawar"}):       8.0,
    frozenset({"lahore", "gujranwala"}):     1.5,
    frozenset({"lahore", "sialkot"}):        1.5,
    frozenset({"islamabad", "rawalpindi"}):  0.5,
    frozenset({"islamabad", "peshawar"}):    3.5,
    frozenset({"islamabad", "abbottabad"}):  2.0,
    frozenset({"islamabad", "murree"}):      1.5,
    frozenset({"islamabad", "gilgit"}):     12.0,
    frozenset({"islamabad", "skardu"}):     16.0,
    frozenset({"islamabad", "muzaffarabad"}):3.5,
    frozenset({"rawalpindi", "gilgit"}):    12.0,
    frozenset({"rawalpindi", "skardu"}):    16.0,
    frozenset({"gilgit", "hunza"}):          2.5,
    frozenset({"gilgit", "skardu"}):         6.0,
    frozenset({"gilgit", "chitral"}):       10.0,
    frozenset({"skardu", "khaplu"}):         2.5,
    frozenset({"peshawar", "quetta"}):      16.0,
    frozenset({"peshawar", "chitral"}):      8.0,
    frozenset({"peshawar", "swat"}):         3.0,
    frozenset({"multan", "faisalabad"}):     4.0,
    frozenset({"multan", "bahawalpur"}):     2.5,
    frozenset({"quetta", "gwadar"}):        10.0,
    frozenset({"quetta", "turbat"}):        12.0,
    frozenset({"sukkur", "multan"}):         6.0,
    frozenset({"hyderabad", "sukkur"}):      4.0,
}

# Same-city aliases (all lowercase). Any two cities in the same group
# are treated as the same location (zero travel time).
SAME_CITY_ALIASES: list[frozenset] = [
    frozenset({"islamabad", "rawalpindi"}),
    frozenset({"islamabad", "rwp"}),
    frozenset({"rawalpindi", "rwp"}),
    frozenset({"lahore", "lhr"}),
    frozenset({"karachi", "khi"}),
]


def _are_same_city(city_a: str, city_b: str) -> bool:
    a, b = city_a.strip().lower(), city_b.strip().lower()
    if a == b:
        return True
    for group in SAME_CITY_ALIASES:
        if a in group and b in group:
            return True
    return False


def _min_travel_hours_between(city_a: str, city_b: str) -> Optional[float]:
    """
    Returns minimum known bus travel hours between two cities, or None if unknown.
    Returns 0.0 if they are the same city.
    """
    a, b = city_a.strip().lower(), city_b.strip().lower()
    if _are_same_city(a, b):
        return 0.0
    key = frozenset({a, b})
    return PAKISTAN_MIN_TRAVEL_HOURS.get(key, None)


# ---------------------------------------------------------------------------
# Configurable Thresholds
# ---------------------------------------------------------------------------

@dataclass
class AnalyzerConfig:
    """
    All tuneable thresholds in one place.
    Override defaults when constructing the analyzer.
    """
    # Rule 4: tight connection window (hours). Less than this → WARNING.
    tight_connection_hours: float = 2.0

    # Rule 4: very tight connection (hours). Less than this → stronger warning.
    very_tight_connection_hours: float = 1.0

    # Rule 5: max active bookings before WARNING fires.
    max_active_bookings: int = 3

    # Rule 6: cancellation pattern detection window (days).
    cancellation_window_days: int = 30

    # Rule 6: how many cancellations in the window trigger WARNING.
    cancellation_threshold: int = 3

    # Extra Rules configuration
    pending_expiry_hours: float = 24.0
    max_seats_per_day: int = 5
    max_modifications_3_days: int = 5

    # Risk score weights (must be tuned to sum ≤ 100 at maximum exposure).
    risk_weight_duplicate_schedule: int = 40   # R1
    risk_weight_time_overlap: int = 35         # R2
    risk_weight_impossible_travel: int = 40    # R3
    risk_weight_tight_connection: int = 15     # R4
    risk_weight_too_many_bookings: int = 10    # R5
    risk_weight_cancellation_pattern: int = 10 # R6

    # Unknown-city grace buffer (hours). If travel time between cities is
    # unknown, we still flag physical impossibility using this fallback.
    unknown_city_fallback_hours: float = 3.0


# ---------------------------------------------------------------------------
# Core Analyzer
# ---------------------------------------------------------------------------

class PassengerAvailabilityAnalyzer:
    """
    Deterministic, stateless analyzer.
    Instantiate once; call .analyze() per booking request.

    Usage:
        analyzer = PassengerAvailabilityAnalyzer()
        result = analyzer.analyze(
            cnic="12345-6789012-3",
            existing_bookings=[...],
            new_booking=new_booking_obj,
        )
        print(result.to_dict())
    """

    def __init__(self, config: Optional[AnalyzerConfig] = None):
        self.config = config or AnalyzerConfig()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(
        self,
        cnic: str,
        existing_bookings: list[Booking],
        new_booking: Booking,
        daily_seat_count: int = 0,
        new_seat_count: int = 1,
        recent_modifications: int = 0
    ) -> AnalysisResult:
        """
        Main entry point.

        Parameters
        ----------
        cnic              : Passenger CNIC (for logging / metadata only).
        existing_bookings : All bookings for this passenger (any status).
                            The analyzer applies Rule 7 internally.
        new_booking       : The booking being requested.

        Returns
        -------
        AnalysisResult with decision, risk_score, reason, warnings.
        """
        # Defensive validation
        self._validate_booking(new_booking)

        # Rule 7 & Pending Rule A: filter out cancelled and expired pending bookings
        active_bookings = []
        for b in existing_bookings:
            if not b.is_active():
                continue
            if b.status == BookingStatus.PENDING:
                age_hours = (datetime.utcnow() - b.created_at).total_seconds() / 3600
                if age_hours > self.config.pending_expiry_hours:
                    continue
            active_bookings.append(b)

        blocking_rules: list[str] = []
        warnings: list[str] = []
        risk_score: int = 0

        # ── Rule 1: Duplicate schedule ────────────────────────────────
        r1 = self._check_duplicate_schedule(new_booking, active_bookings)
        if r1:
            blocking_rules.append(r1)
            risk_score += self.config.risk_weight_duplicate_schedule

        # ── Rule 2: Overlapping travel time ───────────────────────────
        r2_hits = self._check_time_overlap(new_booking, active_bookings)
        for msg in r2_hits:
            blocking_rules.append(msg)
            risk_score += self.config.risk_weight_time_overlap

        # ── Rule 3: Physically impossible travel ──────────────────────
        r3_hits = self._check_physical_feasibility(new_booking, active_bookings)
        for msg in r3_hits:
            blocking_rules.append(msg)
            risk_score += self.config.risk_weight_impossible_travel

        # ── Rule 4: Tight connection ──────────────────────────────────
        r4_hits = self._check_tight_connection(new_booking, active_bookings)
        for msg in r4_hits:
            warnings.append(msg)
            risk_score += self.config.risk_weight_tight_connection

        # ── Rule 5: Too many active bookings ─────────────────────────
        r5 = self._check_booking_count(active_bookings)
        if r5:
            warnings.append(r5)
            risk_score += self.config.risk_weight_too_many_bookings

        # ── Rule 6: Cancellation pattern ─────────────────────────────
        r6 = self._check_cancellation_pattern(existing_bookings)
        if r6:
            warnings.append(r6)
            risk_score += self.config.risk_weight_cancellation_pattern
            
        # ── Rule B: Seat Hoarding ─────────────────────────────────────
        if daily_seat_count + new_seat_count > self.config.max_seats_per_day:
            warnings.append(f"Seat hoarding risk: passenger will exceed {self.config.max_seats_per_day} seats on this travel date.")
            risk_score += 20
            
        # ── Rule C: Excessive Modifications ───────────────────────────
        if recent_modifications > self.config.max_modifications_3_days:
            warnings.append(f"Excessive modifications: passenger modified bookings {recent_modifications} times in the last 3 days.")
            risk_score += 15

        # ── Clamp score ───────────────────────────────────────────────
        risk_score = min(100, risk_score)

        # ── Final decision ────────────────────────────────────────────
        if blocking_rules:
            decision = Decision.BLOCK
            reason = blocking_rules[0]
        elif warnings:
            decision = Decision.WARNING
            reason = warnings[0]
        else:
            decision = Decision.ALLOW
            reason = "All feasibility checks passed."

        return AnalysisResult(
            decision=decision,
            risk_score=risk_score,
            reason=reason,
            warnings=warnings,
            blocking_rules=blocking_rules,
            metadata={
                "cnic": cnic,
                "new_booking_id": new_booking.booking_id,
                "active_bookings_evaluated": len(active_bookings),
                "cancelled_bookings_ignored": len(existing_bookings) - len(active_bookings),
                "analysis_timestamp": datetime.utcnow().isoformat(),
            },
        )

    # ------------------------------------------------------------------
    # Rule Implementations
    # ------------------------------------------------------------------

    def _check_duplicate_schedule(
        self,
        new_booking: Booking,
        active_bookings: list[Booking],
    ) -> Optional[str]:
        """
        Rule 1: Passenger already has an active booking on the same schedule.
        """
        for b in active_bookings:
            if b.schedule_id == new_booking.schedule_id:
                return (
                    f"Duplicate booking detected: passenger already holds booking "
                    f"#{b.booking_id} on schedule {b.schedule_id} "
                    f"({b.origin} → {b.destination}, "
                    f"dep {_fmt_dt(b.departure_datetime)})."
                )
        return None

    def _check_time_overlap(
        self,
        new_booking: Booking,
        active_bookings: list[Booking],
    ) -> list[str]:
        """
        Rule 2: New booking's travel window overlaps an existing booking's window.
        """
        hits: list[str] = []
        for b in active_bookings:
            if b.schedule_id == new_booking.schedule_id:
                continue  # already caught by Rule 1
            if new_booking.overlaps_with(b):
                hits.append(
                    f"Time overlap with booking #{b.booking_id} "
                    f"({b.origin} → {b.destination}, "
                    f"dep {_fmt_dt(b.departure_datetime)} – "
                    f"arr {_fmt_dt(b.arrival_datetime)}). "
                    f"Passenger cannot board two buses simultaneously."
                )
        return hits

    def _check_physical_feasibility(
        self,
        new_booking: Booking,
        active_bookings: list[Booking],
    ) -> list[str]:
        """
        Rule 3: After an existing journey ends, can the passenger physically
        reach the new journey's departure city in time?

        Also checks the reverse: after the new journey ends, are any already-
        booked departures reachable?
        """
        hits: list[str] = []
        cfg = self.config

        for b in active_bookings:
            if b.schedule_id == new_booking.schedule_id:
                continue

            # ── Case A: existing booking ends BEFORE new booking departs
            if b.arrival_datetime <= new_booking.departure_datetime:
                gap_hours = (
                    new_booking.departure_datetime - b.arrival_datetime
                ).total_seconds() / 3600

                # Passenger arrives at b.destination, needs to be at new_booking.origin
                if not _are_same_city(b.destination, new_booking.origin):
                    min_hours = _min_travel_hours_between(
                        b.destination, new_booking.origin
                    )
                    if min_hours is None:
                        # Unknown city pair: apply fallback only if gap is tiny
                        if gap_hours <= cfg.unknown_city_fallback_hours:
                            hits.append(
                                f"Possible physical infeasibility after booking "
                                f"#{b.booking_id}: arrives {b.destination} at "
                                f"{_fmt_dt(b.arrival_datetime)}, but new journey "
                                f"departs {new_booking.origin} at "
                                f"{_fmt_dt(new_booking.departure_datetime)} "
                                f"({gap_hours:.1f}h gap). "
                                f"Travel time between these cities is unknown; "
                                f"gap is suspiciously short."
                            )
                    elif gap_hours < min_hours:
                        hits.append(
                            f"Physically impossible travel after booking "
                            f"#{b.booking_id}: arrives {b.destination} at "
                            f"{_fmt_dt(b.arrival_datetime)}, but new journey "
                            f"departs {new_booking.origin} at "
                            f"{_fmt_dt(new_booking.departure_datetime)}. "
                            f"Gap is {gap_hours:.1f}h; minimum bus travel "
                            f"{b.destination}→{new_booking.origin} is "
                            f"{min_hours:.1f}h."
                        )

            # ── Case B: new booking ends BEFORE existing booking departs
            elif new_booking.arrival_datetime <= b.departure_datetime:
                gap_hours = (
                    b.departure_datetime - new_booking.arrival_datetime
                ).total_seconds() / 3600

                if not _are_same_city(new_booking.destination, b.origin):
                    min_hours = _min_travel_hours_between(
                        new_booking.destination, b.origin
                    )
                    if min_hours is None:
                        if gap_hours <= cfg.unknown_city_fallback_hours:
                            hits.append(
                                f"Possible physical infeasibility: new journey "
                                f"arrives {new_booking.destination} at "
                                f"{_fmt_dt(new_booking.arrival_datetime)}, but "
                                f"existing booking #{b.booking_id} departs "
                                f"{b.origin} at {_fmt_dt(b.departure_datetime)} "
                                f"({gap_hours:.1f}h gap). "
                                f"Travel time between these cities is unknown; "
                                f"gap is suspiciously short."
                            )
                    elif gap_hours < min_hours:
                        hits.append(
                            f"Physically impossible travel before booking "
                            f"#{b.booking_id}: new journey arrives "
                            f"{new_booking.destination} at "
                            f"{_fmt_dt(new_booking.arrival_datetime)}, but "
                            f"existing journey departs {b.origin} at "
                            f"{_fmt_dt(b.departure_datetime)}. "
                            f"Gap is {gap_hours:.1f}h; minimum bus travel "
                            f"{new_booking.destination}→{b.origin} is "
                            f"{min_hours:.1f}h."
                        )

        return hits

    def _check_tight_connection(
        self,
        new_booking: Booking,
        active_bookings: list[Booking],
    ) -> list[str]:
        """
        Rule 4: Warn when connection gap exists but is uncomfortably short.
        Only fires when physical feasibility passes (gap ≥ min travel time).
        """
        warnings: list[str] = []
        cfg = self.config

        for b in active_bookings:
            if b.schedule_id == new_booking.schedule_id:
                continue

            # After existing booking ends → new booking departs
            if b.arrival_datetime <= new_booking.departure_datetime:
                gap_hours = (
                    new_booking.departure_datetime - b.arrival_datetime
                ).total_seconds() / 3600
                same_city = _are_same_city(b.destination, new_booking.origin)
                min_travel = _min_travel_hours_between(
                    b.destination, new_booking.origin
                ) or 0.0

                if gap_hours >= min_travel:  # feasible, but is it tight?
                    tight_threshold = min_travel + cfg.tight_connection_hours
                    if gap_hours < tight_threshold:
                        severity = "Very tight" if gap_hours < (
                            min_travel + cfg.very_tight_connection_hours
                        ) else "Tight"
                        city_note = (
                            "same terminal area" if same_city
                            else f"after travelling {b.destination}→{new_booking.origin}"
                        )
                        warnings.append(
                            f"{severity} connection: only {gap_hours:.1f}h between "
                            f"arrival of booking #{b.booking_id} ({b.destination}) "
                            f"and departure of new journey ({new_booking.origin}) — "
                            f"{city_note}. Delays may cause missed departure."
                        )

            # After new booking ends → existing booking departs
            elif new_booking.arrival_datetime <= b.departure_datetime:
                gap_hours = (
                    b.departure_datetime - new_booking.arrival_datetime
                ).total_seconds() / 3600
                same_city = _are_same_city(new_booking.destination, b.origin)
                min_travel = _min_travel_hours_between(
                    new_booking.destination, b.origin
                ) or 0.0

                if gap_hours >= min_travel:
                    tight_threshold = min_travel + cfg.tight_connection_hours
                    if gap_hours < tight_threshold:
                        severity = "Very tight" if gap_hours < (
                            min_travel + cfg.very_tight_connection_hours
                        ) else "Tight"
                        city_note = (
                            "same terminal area" if same_city
                            else f"after travelling {new_booking.destination}→{b.origin}"
                        )
                        warnings.append(
                            f"{severity} connection: only {gap_hours:.1f}h after "
                            f"new journey arrives ({new_booking.destination}) "
                            f"before existing booking #{b.booking_id} departs "
                            f"({b.origin}) — {city_note}. "
                            f"Delays may cause missed departure."
                        )

        return warnings

    def _check_booking_count(self, active_bookings: list[Booking]) -> Optional[str]:
        """
        Rule 5: Warn when passenger has too many concurrent active bookings.
        """
        count = len(active_bookings)
        if count >= self.config.max_active_bookings:
            return (
                f"Passenger has {count} active booking(s), which meets or exceeds "
                f"the threshold of {self.config.max_active_bookings}. "
                f"Review for possible seat-blocking behaviour."
            )
        return None

    def _check_cancellation_pattern(
        self, all_bookings: list[Booking]
    ) -> Optional[str]:
        """
        Rule 6: Detect repeated booking-then-cancellation pattern.
        Uses all_bookings (including cancelled) within the configured window.
        """
        cfg = self.config
        cutoff = datetime.utcnow() - timedelta(days=cfg.cancellation_window_days)
        recent_cancellations = [
            b for b in all_bookings
            if b.status == BookingStatus.CANCELLED
            and b.cancelled_at is not None
            and b.cancelled_at >= cutoff
        ]
        count = len(recent_cancellations)
        if count >= cfg.cancellation_threshold:
            return (
                f"Suspicious pattern: passenger has cancelled {count} booking(s) "
                f"in the last {cfg.cancellation_window_days} days "
                f"(threshold: {cfg.cancellation_threshold}). "
                f"Possible seat-blocking or speculative booking behaviour."
            )
        return None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_booking(booking: Booking) -> None:
        if booking.arrival_datetime <= booking.departure_datetime:
            raise ValueError(
                f"Booking {booking.booking_id}: arrival_datetime must be "
                f"after departure_datetime."
            )
        if not booking.origin or not booking.destination:
            raise ValueError(
                f"Booking {booking.booking_id}: origin and destination are required."
            )


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def _fmt_dt(dt: datetime) -> str:
    return dt.strftime("%d-%b-%Y %H:%M")


# ---------------------------------------------------------------------------
# System Integration Hook
# ---------------------------------------------------------------------------
def _parse_db_dt(d, t) -> datetime:
    if isinstance(d, str): d = datetime.strptime(d, "%Y-%m-%d").date()
    if isinstance(t, str):
        try: t = datetime.strptime(t, "%H:%M:%S").time()
        except ValueError: t = datetime.strptime(t, "%H:%M").time()
    return datetime.combine(d, t)

def run_passenger_analysis(userid: int, cnic: str, schedule: dict, new_seat_count: int) -> AnalysisResult:
    from database.booking_repository import get_analyzer_bookings, get_recent_modification_count, get_seats_booked_on_date

    raw_bookings = get_analyzer_bookings(cnic)
    recent_mods = get_recent_modification_count(userid, days=3)
    daily_seats = get_seats_booked_on_date(cnic, schedule.get("travel_date"))

    existing_bookings = []
    for row in raw_bookings:
        dep_dt = _parse_db_dt(row['travel_date'], row['departure_time'])
        arr_dt = _parse_db_dt(row['travel_date'], row['arrival_time'])
        if arr_dt <= dep_dt:
            arr_dt += timedelta(days=1)

        status_str = str(row['bookingstatus']).upper()
        if status_str == 'CANCELLED': st = BookingStatus.CANCELLED
        elif status_str == 'PENDING': st = BookingStatus.PENDING
        elif status_str == 'COMPLETED': st = BookingStatus.COMPLETED
        else: st = BookingStatus.CONFIRMED

        b = Booking(
            booking_id=str(row['booking_id']), schedule_id=str(row['schedule_id']),
            origin=row['source'], destination=row['destination'],
            departure_datetime=dep_dt, arrival_datetime=arr_dt,
            status=st, cancelled_at=row.get('cancellationdate'),
            created_at=row.get('bookingdate') or datetime.utcnow()
        )
        existing_bookings.append(b)

    dep_dt = _parse_db_dt(schedule['travel_date'], schedule['departure_time'])
    arr_dt = _parse_db_dt(schedule['travel_date'], schedule['arrival_time'])
    if arr_dt <= dep_dt: arr_dt += timedelta(days=1)

    new_b = Booking(
        booking_id="NEW", schedule_id=str(schedule['schedule_id']),
        origin=schedule['source'], destination=schedule['destination'],
        departure_datetime=dep_dt, arrival_datetime=arr_dt,
        status=BookingStatus.PENDING, created_at=datetime.utcnow()
    )

    analyzer = PassengerAvailabilityAnalyzer()
    result = analyzer.analyze(cnic, existing_bookings, new_b, daily_seats, new_seat_count, recent_mods)
    logger.warning(f"[ANALYZER] Decision: {result.decision.value} | CNIC: {cnic} | Score: {result.risk_score} | Reason: {result.reason}")
    return result

# ---------------------------------------------------------------------------
# Self-contained test suite (run directly: python passenger_availability_analyzer.py)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json

    def _dt(date_str: str, time_str: str) -> datetime:
        return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

    def run_test(label: str, existing: list[Booking], new_b: Booking):
        print(f"\n{'='*60}")
        print(f"TEST: {label}")
        print(f"{'='*60}")
        analyzer = PassengerAvailabilityAnalyzer()
        result = analyzer.analyze(
            cnic="42101-1234567-8",
            existing_bookings=existing,
            new_booking=new_b,
        )
        print(json.dumps(result.to_dict(), indent=2, default=str))

    # ── T1: Duplicate schedule ────────────────────────────────────────
    b_lhe_isb = Booking(
        booking_id="BK001", schedule_id="SCH-100",
        origin="Lahore", destination="Islamabad",
        departure_datetime=_dt("2025-06-15", "08:00"),
        arrival_datetime=_dt("2025-06-15", "13:30"),
        status=BookingStatus.ACTIVE,
    )
    new_dup = Booking(
        booking_id="BK_NEW", schedule_id="SCH-100",
        origin="Lahore", destination="Islamabad",
        departure_datetime=_dt("2025-06-15", "08:00"),
        arrival_datetime=_dt("2025-06-15", "13:30"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T1 – Duplicate schedule (BLOCK expected)", [b_lhe_isb], new_dup)

    # ── T2: Overlapping time (same day, different schedules) ──────────
    b_khi_lhe = Booking(
        booking_id="BK002", schedule_id="SCH-200",
        origin="Karachi", destination="Lahore",
        departure_datetime=_dt("2025-06-15", "07:00"),
        arrival_datetime=_dt("2025-06-16", "02:00"),
        status=BookingStatus.ACTIVE,
    )
    new_overlap = Booking(
        booking_id="BK_NEW2", schedule_id="SCH-300",
        origin="Lahore", destination="Islamabad",
        departure_datetime=_dt("2025-06-15", "14:00"),
        arrival_datetime=_dt("2025-06-15", "19:00"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T2 – Time overlap Karachi→Lahore / Lahore→Islamabad (BLOCK expected)",
             [b_khi_lhe], new_overlap)

    # ── T3: Physically impossible — journey ends in Karachi at 5PM,
    #        next booking departs from Skardu at 8PM same day.
    #        Min Karachi→Skardu bus = 16h. Gap = 3h. BLOCK expected.
    b_isb_khi = Booking(
        booking_id="BK003", schedule_id="SCH-400",
        origin="Islamabad", destination="Karachi",
        departure_datetime=_dt("2025-06-19", "21:00"),
        arrival_datetime=_dt("2025-06-20", "17:00"),  # arrives Karachi 5 PM
        status=BookingStatus.ACTIVE,
    )
    new_skardu = Booking(
        booking_id="BK_NEW3", schedule_id="SCH-500",
        origin="Skardu", destination="Gilgit",
        departure_datetime=_dt("2025-06-20", "20:00"),  # departs Skardu 8 PM
        arrival_datetime=_dt("2025-06-21", "02:00"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T3 – Karachi 5PM → Skardu 8PM same day (BLOCK expected)",
             [b_isb_khi], new_skardu)

    # ── T4: Tight connection (Lahore → Islamabad, then Islamabad → Peshawar) ──
    b_lhe_isb2 = Booking(
        booking_id="BK004", schedule_id="SCH-600",
        origin="Lahore", destination="Islamabad",
        departure_datetime=_dt("2025-07-01", "07:00"),
        arrival_datetime=_dt("2025-07-01", "12:30"),
        status=BookingStatus.ACTIVE,
    )
    new_isb_pesh = Booking(
        booking_id="BK_NEW4", schedule_id="SCH-700",
        origin="Islamabad", destination="Peshawar",
        departure_datetime=_dt("2025-07-01", "13:30"),  # 1h after arrival
        arrival_datetime=_dt("2025-07-01", "17:00"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T4 – Tight connection Islamabad (WARNING expected)",
             [b_lhe_isb2], new_isb_pesh)

    # ── T5: Too many active bookings ──────────────────────────────────
    existing_many = [
        Booking(f"BK00{i}", f"SCH-{800+i}", "Lahore", "Multan",
                _dt("2025-07-10", f"{8+i*2}:00"),
                _dt("2025-07-10", f"{13+i*2}:00"),
                BookingStatus.ACTIVE)
        for i in range(3)
    ]
    new_extra = Booking(
        booking_id="BK_NEW5", schedule_id="SCH-900",
        origin="Lahore", destination="Faisalabad",
        departure_datetime=_dt("2025-07-20", "09:00"),
        arrival_datetime=_dt("2025-07-20", "12:00"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T5 – Too many active bookings (WARNING expected)",
             existing_many, new_extra)

    # ── T6: Cancelled bookings ignored (ALLOW expected) ───────────────
    b_cancelled = Booking(
        booking_id="BK006", schedule_id="SCH-100",
        origin="Lahore", destination="Islamabad",
        departure_datetime=_dt("2025-06-15", "08:00"),
        arrival_datetime=_dt("2025-06-15", "13:30"),
        status=BookingStatus.CANCELLED,
        cancelled_at=_dt("2025-06-10", "10:00"),
    )
    run_test("T6 – Cancelled booking ignored (ALLOW expected)",
             [b_cancelled], new_dup)

    # ── T7: Gilgit → Hunza (short hop, ALLOW) ────────────────────────
    b_gil_hun = Booking(
        booking_id="BK007", schedule_id="SCH-1000",
        origin="Gilgit", destination="Hunza",
        departure_datetime=_dt("2025-08-01", "07:00"),
        arrival_datetime=_dt("2025-08-01", "10:00"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T7 – Clean Gilgit→Hunza booking (ALLOW expected)", [], b_gil_hun)

    # ── T8: Cancellation pattern warning ─────────────────────────────
    recent_cancellations = [
        Booking(f"BK_C{i}", f"SCH-{1100+i}", "Karachi", "Hyderabad",
                _dt("2025-05-01", "08:00"),
                _dt("2025-05-01", "11:00"),
                BookingStatus.CANCELLED,
                cancelled_at=datetime.utcnow() - timedelta(days=5+i))
        for i in range(4)
    ]
    new_normal = Booking(
        booking_id="BK_NEW8", schedule_id="SCH-1200",
        origin="Karachi", destination="Hyderabad",
        departure_datetime=_dt("2025-07-25", "09:00"),
        arrival_datetime=_dt("2025-07-25", "11:30"),
        status=BookingStatus.ACTIVE,
    )
    run_test("T8 – Repeated cancellation pattern (WARNING expected)",
             recent_cancellations, new_normal)

    print(f"\n{'='*60}")
    print("All tests completed.")