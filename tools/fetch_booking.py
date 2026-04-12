"""
Fetch a full booking record from Supabase by booking_id.
Joins customers, booking_files, technicians (name/email/phone/calendar), and
booking_site_contacts (additional contacts beyond the primary flat columns).
Returns: dict with booking (+ nested data). The primary site contact stays on
the flat bookings.site_contact_* columns for backward compat with every
existing email template.
"""

from supabase import create_client
from config import settings


def run(payload: dict) -> dict:
    booking_id = payload.get("booking_id") or payload.get("record", {}).get("id")
    if not booking_id:
        raise ValueError("fetch_booking: booking_id is required in payload")

    client = create_client(settings.supabase_url, settings.supabase_service_key)

    result = (
        client.table("bookings")
        .select(
            "*, "
            "customers(*), "
            "booking_files(*), "
            "technicians(name, email, phone, google_calendar_id), "
            "booking_site_contacts(id, first_name, last_name, phone, email, sort_order)"
        )
        .eq("id", booking_id)
        .single()
        .execute()
    )

    if not result.data:
        raise RuntimeError(f"fetch_booking: booking {booking_id} not found")

    booking = result.data

    # Normalize the junction array onto a stable key for downstream tools.
    # Supabase returns the related rows under the relation name; sort by sort_order.
    raw_contacts = booking.pop("booking_site_contacts", None) or []
    booking["site_contacts"] = sorted(
        raw_contacts, key=lambda c: (c.get("sort_order") or 0, c.get("created_at") or "")
    )

    return {"booking": booking}


if __name__ == "__main__":
    import sys, json
    from dotenv import load_dotenv
    load_dotenv()
    payload = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    print(json.dumps(run(payload), indent=2, default=str))
