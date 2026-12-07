---
name: payments-and-billing
description: "Integrate Stripe, PayPal and other payment providers: checkout, saved payment methods, subscriptions, invoices, refunds, disputes, webhooks, dunning, proration, tax and API version upgrades. Use when building, reviewing or upgrading payment or billing code, handling payment webhooks, or securing API keys and card data. Do not use for bank-account data (Plaid), crypto payments, pricing strategy, or one-off Stripe or Square admin tasks through an automation connector (see REFERENCES.md)."
kind: domain-merged
purpose: build-and-integrate
stack: saas-connectors
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 6
---

# Payments and Billing

One way to take money safely: let the provider hold card data, pick the provider's highest-level API that fits the flow, treat webhooks as the source of truth, make every payment operation idempotent, and test in sandbox before going live. Merged from six skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Building a checkout, a saved-card flow, subscriptions, invoices, refunds or marketplace payouts.
- Writing or reviewing a payment webhook handler.
- Designing recurring billing: plans, cycles, proration, dunning, usage billing, tax.
- Upgrading a Stripe API version or SDK.
- Securing payment API keys, webhook endpoints and card data handling.

**Do not use when:**
- The task is linking bank accounts or reading bank data: use `plaid-fintech` (REFERENCES.md).
- The task is a regional rail with its own skill, such as Pakistani wallets: use `pakistan-payments-stack`.
- The task is an admin action in Stripe or Square through an MCP connector: use `stripe-automation` or `square-automation`.
- The task is pricing, packaging or revenue modelling (business-strategy-and-analysis domain), or crypto payments (web3-and-crypto domain).

## Core Principles & Behavioural Rules

1. **Never touch raw card data.** Collect it with the provider's hosted page or embedded elements (Stripe Checkout or Payment Element, PayPal SDK). Never store, log or transmit card numbers.
2. **The server decides.** Confirm payment status server-side from the provider's API or a verified webhook; never trust the client redirect or a webhook payload alone.
3. **Verify every webhook.** Check the signature with the official SDK against the raw request body, before any parsing middleware changes it. Reject unverified events.
4. **Idempotent everywhere.** Send idempotency keys on create and charge calls; store processed event IDs and skip repeats, since providers retry and do not guarantee single delivery or order.
5. **Acknowledge fast, work later.** Return a 2xx as soon as the event is verified and recorded; do expensive work asynchronously so timeouts do not cause retries.
6. **Least-privilege keys.** Use restricted keys scoped to the resources the code needs; keep keys in environment variables or a secret store, separate test and live credentials, and make test credentials fail in production.
7. **Amounts in the smallest currency unit, currency always explicit.**
8. **Pin the API version** in client initialisation, and handle unfamiliar event types without failing.
9. **Link records with metadata** (order ID, user ID) so every provider object maps back to your database.
10. **Sandbox first.** Never charge real customers from test environments; test failures, disputes, refunds and authentication challenges, not only success.

## Standard Workflow

**Phase 1: Choose the surface.** Pick the flow and the API before writing code:
- one-time payment: Checkout Sessions (hosted, or embedded with the Payment Element);
- save a method for later: Setup Intents;
- subscriptions: the provider's Billing APIs with Checkout Sessions;
- marketplace or platform: Stripe Connect (read the Connect reference before choosing account types);
- tax: the provider's tax product where available.
Read the matching file in the reference layer before answering an integration question or writing code.
*Exit:* the flow, the API and the reference file read are named.

**Phase 2: Configure securely.** Create restricted keys with only the needed permissions, load them from the environment, set the pinned API version, and register the webhook endpoint with its signing secret. Let the provider choose eligible payment methods dynamically from its dashboard settings rather than hard-coding them.
*Exit:* no secret in source, test and live separated, the version pinned in code.

**Phase 3: Build the flow.** Create the payment or subscription server-side with metadata and an idempotency key. Handle the incomplete and requires-action states that strong customer authentication (3D Secure) produces. For PayPal, create and capture orders server-side through the official SDK, with sandbox and live URLs taken from configuration.
*Exit:* the happy path and the authentication-challenge path both complete in sandbox.

**Phase 4: Handle events.** In the webhook endpoint: verify the signature on the raw body, record the event ID (skip if seen), return 2xx, then process asynchronously. Cover at least payment succeeded and failed, subscription updated and deleted, invoice paid and payment failed, refunds and disputes. Re-fetch the object from the provider before granting access or shipping.
*Exit:* replaying the same event twice produces one effect, and an unsigned request is rejected.

**Phase 5: Billing lifecycle.** Define plans, prices and intervals; map subscription states (trial, active, past due, cancelled) to what the customer can access; set proration rules for upgrades and downgrades; configure dunning (retry schedule, reminder emails, the access change when retries end); generate and send invoices; record usage for metered plans. Reconcile provider records against your ledger.
*Exit:* each subscription state has a defined access rule, and a reconciliation run shows no unexplained differences.

**Phase 6: Go live and maintain.** Walk the provider's go-live checklist, switch to live keys, and monitor payment errors and webhook failures. For upgrades: read the changelog between the current and target versions, update the SDK, test against the new version with a per-request version header, update webhook handlers for changed event shapes, then move the pinned version.
*Exit:* the checklist is complete, and for an upgrade the integration tests pass against the target version before it is pinned.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Customer manages their own plan or card | The provider's customer portal | Avoid rebuilding self-service screens |
| Card declined on renewal | Dunning: retries plus reminder emails, then a defined access change | Keep the customer informed at each step |
| Refund or dispute | Issue through the API, record the reason, listen for the refund and dispute events | Gather evidence for disputes promptly |
| Webhooks arrive out of order | Re-fetch the current object state instead of trusting event order | Idempotency by event ID still applies |
| Plan change mid-cycle | The provider's proration; preview the invoice before confirming | State the rule to the customer |
| European customers | Expect authentication challenges; handle requires-action states | Test with the provider's authentication test cards |
| Legacy PayPal IPN in place | Verify each IPN with PayPal, deduplicate by transaction ID | Check PayPal's current docs before building new notification handling |
| Storing provider object IDs | Allow long, case-sensitive identifiers | Do not assume a fixed ID length |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Listing payment methods in API calls | `stripe-integration`: examples pass `payment_method_types=['card']` | `stripe-best-practices`: never pass `payment_method_types`, except `['card_present']` for Terminal; use payment method configurations or exclusions instead | Omit `payment_method_types` outside Terminal | Dynamic payment methods are managed from the dashboard; the hard-coded list in the older examples blocks that |
| Which key to use | `stripe-integration`: examples use a secret key (`sk_test_...`) | `stripe-best-practices`: default to a restricted key (`rk_`) | Restricted key scoped to the needed resources; a full secret key only where a restricted key cannot do the job, and never in source | Least privilege limits the damage from a leaked key |
| Custom payment form | `stripe-integration`: build custom UI on Payment Intents | `stripe-best-practices`: Checkout Sessions with the Payment Element | Default to Checkout Sessions (hosted or with the Payment Element); call Payment Intents directly only when Checkout Sessions cannot model the flow | The higher-level API carries more of the compliance and payment-method logic |
| API version | `stripe-best-practices`: always use the latest version and SDK, naming a specific version string | `upgrade-stripe`: pin a version and upgrade in tested stages | New integrations start on the current version read from Stripe's changelog at build time; existing ones upgrade in tested stages; always pin | A named "latest" goes stale; pinning keeps behaviour stable between deliberate upgrades |
| Build or buy billing | `billing-automation`: implement billing cycles, dunning, proration and tax calculation in your own engine | `stripe-best-practices`: use the provider's Billing APIs and tax product | Use the provider's billing and tax features when a provider is in use; build only what it cannot model; have tax obligations confirmed by a qualified adviser | Custom billing duplicates edge cases the provider already handles |
| PayPal notifications | `paypal-integration`: verify and process IPN messages | `payment-integration`: verify webhook signatures with the official SDK | Verify whichever channel is used; for new builds, check PayPal's current documentation for the recommended mechanism | Which PayPal channel is current was not established in this session |

Removed while merging: `payment-integration`'s fixed "respond within 200ms" figure and its unsourced list of "real-world" failures (kept as principles 4 and 5 without the figure); `stripe-best-practices`' and `upgrade-stripe`'s named "latest" API version, which is time-sensitive and was not checked against Stripe this session; pointers in `stripe-integration`, `paypal-integration` and `payment-integration` to `references/`, `assets/` and `resources/` files that do not exist in their folders.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Stripe one-time payments, saved methods, Payment Element | `skills/4. Development/Payments/stripe-best-practices/references/payments.md` | manual |
| Stripe subscriptions and billing | `skills/4. Development/Payments/stripe-best-practices/references/billing.md` | manual |
| Stripe Connect platforms and marketplaces | `skills/4. Development/Payments/stripe-best-practices/references/connect.md` | manual |
| Stripe Tax and registrations | `skills/4. Development/Payments/stripe-best-practices/references/tax.md` | manual |
| Stripe financial accounts | `skills/4. Development/Payments/stripe-best-practices/references/treasury.md` | manual |
| Key management, webhook security, OAuth, Connect liability | `skills/4. Development/Payments/stripe-best-practices/references/security.md` | manual |
| Billing engine patterns: cycles, states, dunning, proration, usage | `skills/9. Workflow/Git/billing-automation/resources/implementation-playbook.md` | manual |
| Stripe version upgrade checklist | `skills/4. Development/Payments/upgrade-stripe/SKILL.md` | manual |
| PayPal order, IPN, subscription and refund code | `skills/5. General/Other/paypal-integration/SKILL.md` | manual |
| Bank account linking and data with Plaid | `skills/7. Security/Protection/plaid-fintech/SKILL.md` | manual (reference skill) |

Every other skill assigned to this domain is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `stripe-best-practices` | `skills/4. Development/Payments/stripe-best-practices` | (none) | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `stripe-integration` | `skills/7. Security/Compliance/stripe-integration` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `payment-integration` | `skills/7. Security/Compliance/payment-integration` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `billing-automation` | `skills/9. Workflow/Git/billing-automation` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `paypal-integration` | `skills/5. General/Other/paypal-integration` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `upgrade-stripe` | `skills/4. Development/Payments/upgrade-stripe` | (none) | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
