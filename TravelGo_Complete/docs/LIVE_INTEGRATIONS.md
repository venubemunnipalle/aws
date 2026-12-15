# Live integrations — implementation boundary and next contracts

TravelGo's local demo has a provider boundary: `app/services/catalog.py` supplies deterministic sample data. Replace this module with server-side adapters only after obtaining a supplier agreement and credentials. Do not expose API secrets in JavaScript or the browser.

## Provider adapter responsibilities

Each service adapter should implement: `search(criteria)`, `get_offer(offer_id)`, `revalidate(offer_id)`, `create_hold(offer_id, traveller_details)`, `confirm(hold_id, payment_reference)`, `get_booking(provider_booking_id)`, and `cancel(provider_booking_id)`. Add provider-specific request/response validation, timeouts, retries with backoff, idempotency, request IDs, structured logs and webhook signature verification.

## Flights

Use an authorised flight distribution provider (for example, an airline/GDS/NDC partner that has approved your business). Search must return real-time fare offers, fare rules, baggage, segment details, passenger requirements and expiry. Revalidate the selected offer before payment; ticket only after payment is confirmed. Seat maps are provider-specific and may be paid/blocked separately.

## Buses

Integrate a licensed bus inventory/aggregator API. Preserve operator IDs, boarding/drop points, cancellation policy, seat layout and live seat availability. A seat should be held with the provider before accepting payment; release expired holds.

## Trains

Use only an authorised railway booking/inventory integration. Do not scrape public railway websites or automate consumer logins. Provider responses define train, quota, class, berth preferences, passenger validation, PNR and cancellation/refund rules. A locally rendered berth diagram is not an availability guarantee.

## Hotels

Use a contracted hotel supplier/aggregator. Map property, room, meal plan, occupancy, taxes, cancellation policy, check-in/out and inventory identifiers. Revalidate rate and room availability before confirmation.

## Payments

Choose a payment gateway available to your registered business and region. Create orders server-side, verify signed webhooks, use idempotency, never store card details, and mark a booking confirmed only after the gateway/provider confirmation chain succeeds. The current UI's `Confirm Demo Booking` is not a payment integration.

## Notifications

The backend optionally publishes a simple SNS notification if `SNS_TOPIC_ARN` and an EC2 IAM role are configured. Add email/SMS templates, opt-in/opt-out, delivery status and retry/dead-letter handling before production.

## Suggested integration order

1. Decide legal business model and supplier partners.
2. Implement one service adapter and contract tests.
3. Add offer revalidation and provider seat/room holds.
4. Integrate payment gateway with signed webhook verification.
5. Add confirmation, cancellation, refund and reconciliation workflows.
6. Repeat for the remaining services, then enable production traffic.
