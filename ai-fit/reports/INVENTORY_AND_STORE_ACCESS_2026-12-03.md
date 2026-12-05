# Inventory filters and customer access control

Implemented 3 December 2026.

## Inventory

Search matches garment name or SKU, case-insensitively. All, Tops, Bottoms and
Full outfits filters combine with the search. The result count, clear-filters
button and distinct empty states explain the displayed list. Edit and Remove
remain functional after filtering; editing preserves the current search/filter.
Filters affect only the display, not stock, product categories or stored data.

## In-store access

Sign in as retailer → In-store access → Customer access ON/OFF switch.

The switch is owner-only, CSRF-protected and persisted per store. Existing
stores default to on until the owner changes the setting. Turning access off:

- Hides this store's catalog from customers and shows a paused message.
- Rejects new customer size and try-on requests on the server, including API
  requests from already opened pages or direct store/product links.
- Blocks store QR generation/download and customer kiosk entry.
- Existing customer pages check the current status every eight seconds and
  clear their local previews when paused. Requests are blocked immediately on
  the server; the UI check is not the authorization boundary.
- Keeps the owner account able to manage inventory and use its own store.

Access on restores the same links/QR. It is not an individual-customer allowlist:
when on, customers with the store link can browse/use sizing and signed-in
customers can request generation. The switch controls this store, not unrelated
stores. A generation already accepted by the GPU may finish; this change does
not cancel active CUDA jobs or delete customers' existing private files.

The access flag and ordinary chart/baseline settings are saved using top-level
field updates, avoiding accidental access re-enablement from stale full-store
settings writes. SQLite updates use json_set; Firestore uses document.update.
Firestore behavior is implemented but was not integration-tested against a live
Firebase project in this task.

## Verification

- 71 Python app/sizing/analytics/access checks passed, including owner/CSRF
  checks, strict boolean validation, persisted off/on, closed-store customer
  rejection, no GPU call when blocked, owner management, other-store isolation,
  and atomic field replacement semantics.
- New browser test: name/SKU search, combined filters, all categories, editing
  after filtering, persistence across refresh, old-page pause, QR/kiosk/size
  request rejection, reopening the same link, mobile width 390 and zero JS errors.
- Existing all-module browser regression passed: upload/generate/save/share,
  chart editing, analytics, retail records and kiosk sign-out/sign-in. GPU
  inference in that regression is mocked; no model-quality claim is made.

Tests use disposable databases. Real inventory and access settings were not
changed by testing. Browser evidence is in tmp/evaluation/inventory-access.
