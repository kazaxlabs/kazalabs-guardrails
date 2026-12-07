---
name: saas-automation-connectors
description: "Use when an agent must act inside a SaaS app (CRM, email, chat, project tracker, docs, files, calendar, support desk, dev tools, analytics, social media) through a connector such as Rube MCP (Composio), a standalone OAuth integration or the app API, or when scraping the web, driving a browser, or building Zapier, Make or n8n workflows. Gives the rules the per-app recipes share, then an index by category and app that points to the recipe to load."
kind: domain-reference
purpose: build-and-integrate
stack: saas-connectors
license: "CC-BY-4.0"
source: curated-consolidation
---

# SaaS automation connectors: shared rules, then the index

## Scope & Boundaries

Covers the per-app automation recipes in this library: one manual per app or tool, most of them driving the app through the Rube MCP (Composio) connector, plus scraping, browser-automation, web-search and workflow-platform manuals. This skill holds no tool names or parameters of its own: it states the few rules the recipes agree on and routes to the recipe for the app at hand.

- In scope: doing work in a third-party app on the user's behalf (reading, creating, updating, sending), scraping and crawling, and building no-code or durable workflows.
- Out of scope: building a product's own integration with Stripe or another payment provider (payments-and-billing), developing on ERP, CMS or CRM platforms such as Odoo, Shopify apps or Salesforce code (erp-and-cms), and Azure SDK code (azure-sdks).
- Tool slugs, parameter names and limits change; take them from the recipe and from the connector's live tool search, never from this file.

## Shared Rules

Each rule below was read in every manual named beside it. The manual stays the authority for package names, versions and exact calls.

| Rule | Stated in |
|---|---|
| Set up before the first call: confirm the connector answers, check that the app connection is ACTIVE (finish the sign-in link it returns if not), and search the connector's tools for their current schemas instead of relying on remembered tool names or parameters. | `slack-automation`, `github-automation`, `jira-automation`, `notion-automation`, `calendly-automation`, `mailchimp-automation`, `sendgrid-automation` |
| Resolve human-readable names to the app's own IDs or internal field names (channel, user, owner, property, page) before reading or writing. | `slack-automation`, `hubspot-automation`, `github-automation`, `notion-automation`, `jira-automation` |
| List endpoints return pages: keep following the cursor, offset or page number until the app says there is no more, and never treat the first page as the whole result. | `slack-automation`, `hubspot-automation`, `github-automation`, `jira-automation`, `notion-automation` |
| On HTTP 429, wait as long as the Retry-After header asks before calling again. | `slack-automation`, `sendgrid-automation`, `clickup-automation`, `confluence-automation`, `one-drive-automation`, `discord-automation`, `linkedin-automation`, `airtable-automation` |
| Ask the user before any action that cannot be undone or reaches other people: merging, deleting, cancelling, sending a campaign, publishing, granting access. | `github-automation`, `calendly-automation`, `mailchimp-automation`, `sendgrid-automation`, `one-drive-automation`, `webflow-automation` |
| Look for an existing record before creating one, or use an upsert call, so that repeated runs do not create duplicates. | `hubspot-automation`, `mailchimp-automation`, `basecamp-automation`, `todoist-automation`, `confluence-automation`, `dropbox-automation` |
| Keep API keys and tokens in environment variables, never in source code. | `twilio-communications`, `exa-search`, `firecrawl-scraper`, `tavily-web` |
| When scraping, respect robots.txt and the site's terms, and keep the request rate low enough not to overload the site. | `apify-actor-development`, `web-scraper` |

## Index

Find the category, then the app. Manuals marked * have no cleared licence: read them, never copy their text. Manuals whose name ends in -automation drive the app through the Rube MCP (Composio) connector, except the ones labelled standalone OAuth and the browser, Skyvern and workflow pattern manuals; every other manual calls its own API, CLI or MCP server.

| Category | What it automates | App: manual |
|---|---|---|
| CRM & sales | contacts, companies, leads, deals, pipelines, SOQL | HubSpot: `hubspot-automation`; Salesforce: `salesforce-automation`; Pipedrive: `pipedrive-automation`; Close: `close-automation`; Zoho CRM: `zoho-crm-automation` |
| Email marketing | subscribers, lists, tags, campaigns, broadcasts | Mailchimp: `mailchimp-automation`; ActiveCampaign: `activecampaign-automation`; Brevo: `brevo-automation`; Kit (ConvertKit): `convertkit-automation`; Klaviyo: `klaviyo-automation` |
| Email sending & inboxes | transactional sends, templates, mailboxes, agent inboxes | SendGrid: `sendgrid-automation`; Postmark: `postmark-automation`; Gmail (standalone OAuth): `gmail-automation`; Outlook mail: `outlook-automation`; AgentMail: `agentmail` |
| Team chat & messaging | messages, channels, threads, bots, business messaging | Slack: `slack-automation`; Microsoft Teams: `microsoft-teams-automation`; Discord: `discord-automation`; Telegram via connector: `telegram-automation`; Telegram Bot API, code: `telegram`; WhatsApp Business: `whatsapp-automation` |
| Phone, SMS & voice | SMS, calls, IVR, verification, phone agents | Twilio, code: `twilio-communications`; AgentPhone: `agentphone` |
| Social media | posts, media, comments, insights, search | X/Twitter: `twitter-automation`; X/Twitter search and export: `x-twitter-scraper`; X post to JSON: `adhx`; LinkedIn: `linkedin-automation`; Instagram: `instagram-automation`; TikTok: `tiktok-automation`; YouTube: `youtube-automation`; Reddit: `reddit-automation` |
| Project & task management | tasks, issues, projects, sprints, boards | Jira: `jira-automation`; Linear: `linear-automation`; Linear: `linear-claude-skill`*; Asana: `asana-automation`; ClickUp: `clickup-automation`; Monday.com: `monday-automation`; Trello: `trello-automation`; Basecamp: `basecamp-automation`; Todoist: `todoist-automation`; Wrike: `wrike-automation` |
| Docs, wikis & databases | pages, databases, tables, rows, slides | Notion: `notion-automation`; Confluence: `confluence-automation`; Coda: `coda-automation`; Airtable: `airtable-automation`; Google Docs (standalone OAuth): `google-docs-automation`; Google Sheets (standalone OAuth): `google-sheets-automation`; Google Sheets via connector: `googlesheets-automation`; Google Slides (standalone OAuth): `google-slides-automation`; Miro: `miro-automation` |
| Files & storage | upload, download, search, share, folders | Google Drive (standalone OAuth): `google-drive-automation`; Dropbox: `dropbox-automation`; Box: `box-automation`; OneDrive: `one-drive-automation` |
| Calendars & meetings | events, bookings, availability, meetings, recordings | Google Calendar (standalone OAuth): `google-calendar-automation`; Outlook Calendar: `outlook-calendar-automation`; Calendly: `calendly-automation`; Cal.com: `cal-com-automation`; Zoom: `zoom-automation` |
| Support & ITSM | tickets, conversations, contacts, canned replies | Zendesk: `zendesk-automation`; Freshdesk: `freshdesk-automation`; Freshservice: `freshservice-automation`; HelpDesk: `helpdesk-automation`; Intercom: `intercom-automation` |
| Dev tools, CI & hosting | repos, pull requests, pipelines, deployments, databases | GitHub: `github-automation`; GitLab: `gitlab-automation`; Bitbucket: `bitbucket-automation`; CircleCI: `circleci-automation`; Vercel: `vercel-automation`; Render: `render-automation`; Supabase: `supabase-automation` |
| Monitoring & incidents | metrics, logs, monitors, issues, incidents, on-call | Datadog: `datadog-automation`; Sentry: `sentry-automation`; PagerDuty: `pagerduty-automation` |
| Product analytics | events, users, cohorts, funnels, reports, feature flags | Google Analytics: `google-analytics-automation`; Amplitude: `amplitude-automation`; Mixpanel: `mixpanel-automation`; PostHog: `posthog-automation`; Segment: `segment-automation` |
| Design, sites & images | designs, exports, components, CMS collections, stock photos | Canva: `canva-automation`; Figma: `figma-automation`; Webflow: `webflow-automation`; Unsplash: `unsplash-integration` |
| Commerce, HR & e-signature | products, orders, employees, envelopes, product search | Shopify: `shopify-automation`; BambooHR: `bamboohr-automation`; DocuSign: `docusign-automation`; BuyWhere: `buywhere-product-catalog`* |
| Scraping with Apify | ready-made Actors for a goal, or building your own Actor | any platform, picks the Actor: `apify-ultimate-scraper`; leads: `apify-lead-generation`; e-commerce products and prices: `apify-ecommerce`; competitors: `apify-competitor-intelligence`; brand reputation: `apify-brand-reputation-monitoring`; audience: `apify-audience-analysis`; content performance: `apify-content-analytics`; influencers: `apify-influencer-discovery`; trends: `apify-trend-analysis`; build an Actor: `apify-actor-development`; turn existing code into an Actor: `apify-actorization` |
| Scraping & browser automation | crawl pages, extract data, drive a browser | Firecrawl: `firecrawl-scraper`; multi-strategy scraper: `web-scraper`; Playwright/Puppeteer patterns: `browser-automation`; browser-use agent: `browser-use-agent`; Skyvern: `skyvern-browser-automation`* |
| Web search & research | semantic search, extraction, news | Exa: `exa-search`; Tavily: `tavily-web`; Helium: `helium-mcp`* |
| Workflow platforms | build workflows in a no-code or durable-execution platform | Zapier and Make patterns: `zapier-make-patterns`; Make via connector: `make-automation`; n8n, Temporal, Inngest patterns: `workflow-automation`; n8n workflow patterns: `n8n-workflow-patterns`*; n8n node configuration: `n8n-node-configuration`*; n8n expressions: `n8n-expression-syntax`*; n8n Code node, JavaScript: `n8n-code-javascript`*; n8n Code node, Python: `n8n-code-python`*; n8n validation errors: `n8n-validation-expert`*; n8n MCP tools: `n8n-mcp-tools-expert`* |

## Credits & Licences

The manuals keep their own licences and credits in their own folders; the shared rules above are paraphrased from the manuals cited in each row.
