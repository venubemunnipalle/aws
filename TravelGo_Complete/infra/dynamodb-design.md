# DynamoDB design proposal

The runnable app currently uses SQLite. This document is a proposed AWS data model, not an activated DynamoDB repository.

## Users table
- Partition key: `PK` = `USER#<user_id>`
- Sort key: `SK` = `PROFILE` or `CREDENTIALS`
- Store profile fields and password hash only (prefer a managed identity provider for production).

## Bookings table
- Partition key: `PK` = `USER#<user_id>`
- Sort key: `SK` = `BOOKING#<created_at>#<booking_id>`
- Attributes: booking_id, booking_code, service, provider, provider_booking_id, status, amount, currency, travel_date, details, created_at, updated_at, idempotency_key.
- GSI1PK = `BOOKING#<booking_id>` and GSI1SK = `USER#<user_id>` for a controlled booking lookup. Always verify ownership in application logic.
- GSI2PK = `STATUS#<status>` and GSI2SK = `<created_at>` only if operational status queries are needed.

## Notifications table
- PK = `USER#<user_id>`
- SK = `NOTIFICATION#<created_at>#<notification_id>`
- Attributes: title, message, read, channel, provider_message_id.

Use conditional writes for idempotent booking state changes. Use TTL only for temporary holds, not confirmed booking history. Enable point-in-time recovery, encryption at rest, least-privilege IAM and CloudWatch alarms.
