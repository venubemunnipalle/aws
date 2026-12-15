# TravelGo — Complete Full-Stack Project

This is a **locally runnable, end-to-end TravelGo implementation** covering the 16-screen reference journey: landing, login, registration, dashboard, flight search, flight seat selection, flight results, bus search, interactive 3D bus seats, train search, interactive 3D train berths, hotel search/listings, hotel details and 3D room preview, checkout, booking success, and My Bookings. Profile, saved items, notifications, settings, support and about pages are also included.

The visual system follows the supplied reference PDF: deep navy/scenic blue, white rounded booking panels, bright blue pill actions, split-screen authentication, navy dashboard sidebar, four service cards and dark 3D selection panels. The reference PDF is included as `reference-design.pdf`.

## 1. Run on Windows (beginner steps)

1. Install Python 3.10 or newer.
2. Extract this ZIP to a folder such as `C:\TravelGo_Complete`.
3. Open that folder in VS Code. Choose **Terminal → New Terminal**.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   ```
5. Activate it:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.
6. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
7. Copy `.env.example` to `.env`. Change `FLASK_SECRET_KEY` to a long random value.
8. Start TravelGo:
   ```powershell
   python run.py
   ```
9. Open **http://127.0.0.1:5000** in your browser.

macOS/Linux: use `python3 -m venv .venv`, `source .venv/bin/activate`, then the same pip and run commands.

## 2. Implemented features

- Responsive public landing page and four service tabs.
- Account registration/login, password hashing, session handling and logout.
- Dashboard, profile editing, password change, saved-item API/UI, notifications, support and settings.
- Search/result flows for flights, buses, trains and hotels with filters.
- Interactive Three.js 3D seat/berth scene for flights, buses and trains; accessible clickable seat controls are also provided.
- Hotel details, selectable room types and a Three.js room preview.
- Guest/traveller details, fare summary, taxes, payment-method choice and booking confirmation.
- Booking history tabs and cancellation. Cancellation is scoped to the signed-in owner (not just a booking ID).
- SQLite persistence for local development.
- Optional SNS notification publish hook when configured.
- API health/session endpoints and structured demo inventory.

## 3. Important live-service boundary

The app is complete as a **functional local demonstration**, but it does not pretend to be connected to airline, bus, railway, hotel, payment or email providers. Search results are clearly labelled **DEMO DATA**. The payment action creates a demo booking and does not charge money. The seat/berth selection is an interactive local visual, not a supplier's live seat hold.

To make real bookings, the project needs approved commercial/API access and credentials from each supplier. India railway inventory/booking access is restricted and must use an authorised channel. Do not scrape sites or automate purchases. Provider-specific contracts, pricing, seat-map formats, ticketing, cancellation rules and settlement differ. The project has a provider integration guide in `docs/LIVE_INTEGRATIONS.md`; credentials must be stored server-side in environment variables or AWS Secrets Manager.

## 4. AWS architecture files

- `infra/dynamodb-design.md` — suggested DynamoDB keys and access patterns.
- `infra/travelgo-sns-policy.json` — least-privilege SNS publish policy example; replace the ARN.
- `infra/travelgo.service` — systemd service template for EC2.
- `infra/nginx.conf` — reverse proxy template.

The current app uses SQLite for local runs. AWS deployment is not activated merely by setting an AWS region. Before production, implement and test a DynamoDB repository, configure an EC2 instance role, SNS topic/subscriptions, HTTPS, a production WSGI server, backups, monitoring and secrets management. Never commit AWS keys.

## 5. Tests

Run the included backend tests:
```bash
python -m unittest discover -s tests -v
```

## 6. Project structure

```text
TravelGo_Complete/
  app/
    routes.py
    db.py
    services/catalog.py
    templates/index.html
    static/css/style.css
    static/js/app.js
  docs/LIVE_INTEGRATIONS.md
  infra/
  tests/
  instance/
  requirements.txt
  .env.example
  run.py
  reference-design.pdf
```

## 7. Production checklist

Before public launch: add CSRF protection, rate limiting, email verification and password reset delivery, audit logging, secure headers, database migrations, automated tests, provider webhooks, idempotency keys, booking reconciliation, real payment gateway with signature verification, cancellation/refund workflows, accessibility review, image licensing/local asset hosting, privacy policy and terms. Have the deployment and payment flow reviewed by qualified engineers.
