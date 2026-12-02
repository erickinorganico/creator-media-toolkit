---
name: social-publishing
description: "Prepare and verify creator video publishing or scheduling. Use for account, asset, and timezone checks, duplicate prevention, and reconciling a post after submission."
---

# Social publishing and scheduling

## Workflow

1. Collect the approved file version or hash, destination account, caption, local time and offset, plus existing draft or post IDs.
2. Check the destination queue for duplicates and verify platform cropping and captions. Submit only within creator authorization.
3. Record the platform receipt and scheduled time. Reconcile an uncertain response by ID before taking another action.

Build a receipt with the platform, account, asset version, local time and offset, post ID, and status. If an upload or schedule action times out, inspect the existing draft or post record before issuing another write.

Use the approved asset hash, account, visibility, and exact time as the send identity. Record the timezone as a named zone and as a UTC offset for the intended date. Preserve the platform's status and post identifier in the receipt. If the platform did not return an identifier, inspect drafts, scheduled items, or recent posts before a retry.

### Example receipt

Use fields for content version, destination account, publication time and timezone, post ID, visible state, and verification time. An approved file can be safe to deliver while scheduling remains blocked by the destination's account or visibility setting.
