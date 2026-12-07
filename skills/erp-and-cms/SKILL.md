---
name: erp-and-cms
description: "Use when building on, configuring, integrating or upgrading a business platform: Odoo (modules, ORM, views, reports, security, accounting, inventory, deployment, upgrades), Shopify apps and themes, WordPress and WooCommerce, Salesforce, HubSpot CRM or Moodle web services. Gives the rules the platform manuals share, then an index by platform and task that points to the manual to load."
kind: domain-reference
purpose: build-and-integrate
stack: erp-cms
license: "CC-BY-4.0"
source: curated-consolidation
---

# ERP and CMS platforms: shared rules, then the index

## Scope & Boundaries

Covers the per-platform manuals for ERP, e-commerce, CRM, CMS and LMS platforms in this library. This skill holds no platform detail of its own: it states the few rules the manuals agree on and routes to the manual for the platform and task at hand.

- In scope: custom code on the platform (modules, apps, themes, plugins, triggers), functional configuration of Odoo apps, integrations between these platforms and other systems, and running Odoo (deployment, performance, backup, upgrades).
- Out of scope: generic payment-provider integration (payments-and-billing domain), one-off admin tasks through an automation connector (saas-automation-connectors), and general web front-end or backend frameworks.
- Two WordPress manuals have a blocked licence. Read them for guidance; do not copy their text.
- Version-specific syntax and API names come from the manual you load, never from this file.

## Shared Rules

Each rule below was read in every manual named beside it. The manual stays the authority for package names, versions and exact calls.

| Rule | Stated in |
|---|---|
| Keep API keys, passwords and app secrets out of code and committed config; read them from environment variables or the platform's own secret store. | `odoo-rpc-api`, `odoo-docker-deployment`, `shopify-development`, `shopify-apps`, `hubspot-integration`, `salesforce-development` |
| Check the signature on every incoming webhook before acting on its payload. | `shopify-development`, `shopify-apps`, `hubspot-integration`, `odoo-shopify-integration` |
| Give integrations and module users the least access that works: a dedicated integration user or the smallest set of app scopes, never the admin account. | `odoo-rpc-api`, `odoo-security-rules`, `shopify-development` |
| Work on records in bulk: query once outside a loop and write in batches, instead of one query or API call per record. | `odoo-orm-expert`, `odoo-rpc-api`, `salesforce-development`, `hubspot-integration`, `shopify-development` |
| Plan for API rate limits: throttle on the client and back off exponentially when the platform rejects a call. | `odoo-rpc-api`, `shopify-development`, `shopify-apps`, `hubspot-integration` |
| Never upgrade or run tests against the live database: rehearse on a staging copy or a dedicated test database, and back up right before an upgrade. | `odoo-upgrade-advisor`, `odoo-migration-helper`, `odoo-automated-tests`, `odoo-backup-strategy` |
| Upgrade Odoo one major version at a time; do not skip versions. | `odoo-upgrade-advisor`, `odoo-migration-helper` |
| Correct posted business records through the platform's own reversal, cancellation, adjustment or archive flow rather than deleting or hand-editing them, so the audit trail survives. | `odoo-accounting-setup`, `odoo-purchase-workflow`, `odoo-hr-payroll-setup`, `odoo-inventory-optimizer` |

## Index

Find the platform, then the task. Load the first manual listed; the others in the cell cover neighbouring detail.

| Platform | Task | Manuals |
|---|---|---|
| Odoo | Build a custom module: manifest, models, inheritance | `odoo-module-developer` |
| Odoo | ORM queries, domains, computed fields | `odoo-orm-expert` |
| Odoo | Form, list, kanban and search views | `odoo-xml-views-builder` |
| Odoo | PDF reports, email and website templates (QWeb) | `odoo-qweb-templates` |
| Odoo | Access rights, record rules, groups, multi-company | `odoo-security-rules` |
| Odoo | Automated tests and CI | `odoo-automated-tests` |
| Odoo | External JSON-RPC / XML-RPC integration | `odoo-rpc-api` |
| Odoo | EDI with trading partners (X12, EDIFACT) | `odoo-edi-connector` |
| Odoo | Sync with Shopify | `odoo-shopify-integration` |
| Odoo | Sync with WooCommerce | `odoo-woocommerce-bridge` |
| Odoo | Accounting setup: chart of accounts, journals, taxes, reconciliation | `odoo-accounting-setup` |
| Odoo | Country localisation, e-invoicing, fiscal reports | `odoo-l10n-compliance` |
| Odoo | Sales pipeline, CRM, quotations, pricelists | `odoo-sales-crm-expert` |
| Odoo | eCommerce and website shop | `odoo-ecommerce-configurator` |
| Odoo | Purchase: RFQ to vendor bill, 3-way matching | `odoo-purchase-workflow` |
| Odoo | Inventory: valuation, reordering, routes, warehouses | `odoo-inventory-optimizer` |
| Odoo | Manufacturing: BoMs, work centres, MRP | `odoo-manufacturing-advisor` |
| Odoo | HR and payroll | `odoo-hr-payroll-setup` |
| Odoo | Projects, timesheets, invoicing time | `odoo-project-timesheet` |
| Odoo | Deploy with Docker, PostgreSQL and a reverse proxy | `odoo-docker-deployment` |
| Odoo | Diagnose slow queries, workers, memory | `odoo-performance-tuner` |
| Odoo | Backup and restore | `odoo-backup-strategy` |
| Odoo | Plan a version upgrade | `odoo-upgrade-advisor`, `odoo-backup-strategy` |
| Odoo | Port custom modules to a new version | `odoo-migration-helper` |
| Shopify | Build an app: embedded app, webhooks, billing, extensions | `shopify-apps`, `shopify-development` |
| Shopify | Themes (Liquid), Admin GraphQL API, Shopify CLI | `shopify-development` |
| WordPress | Whole-site workflow: themes, plugins, performance, security hardening | `wordpress` |
| WordPress | Theme development | `wordpress-theme-development` (licence blocked: read only, do not copy); `wordpress` |
| WordPress | Plugin development | `wordpress-plugin-development` (licence blocked: read only, do not copy); `wordpress` |
| WordPress | Convert an existing front end into a WordPress theme | `codebase-to-wordpress-converter` |
| WooCommerce | Store setup, payments, shipping, customisation | `wordpress-woocommerce-development` |
| Salesforce | Apex, Lightning Web Components, REST/Bulk APIs, Salesforce DX | `salesforce-development` |
| HubSpot | CRM integration: OAuth, objects, associations, batch, webhooks | `hubspot-integration` |
| Moodle | Custom external web service APIs | `moodle-external-api-development` |

## Credits & Licences

The manuals keep their own licences and credits in their own folders; the shared rules above are paraphrased from the manuals cited in each row.
