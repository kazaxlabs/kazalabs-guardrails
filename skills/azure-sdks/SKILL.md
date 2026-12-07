---
name: azure-sdks
description: "Use when writing or reviewing code that calls an Azure or Microsoft 365 service SDK (Python, TypeScript, C#/.NET, Java or Rust): storage, Cosmos DB, Service Bus, Event Hubs, Key Vault, identity, monitoring, Azure AI and Foundry agents, or ARM management libraries. Gives the rules the SDK manuals share, then an index by service and language that points to the one manual to load for package names and calls."
kind: domain-reference
purpose: build-and-integrate
stack: cloud-azure
license: "CC-BY-4.0"
source: curated-consolidation
---

# Azure SDKs: shared rules, then the index

## Scope & Boundaries

Covers the per-service Azure SDK manuals in this library, plus Microsoft 365 Agents, Foundry agent samples and Azure Functions patterns. This skill holds no API detail of its own: it states the few rules the manuals agree on and routes to the manual for the service and language at hand.

- In scope: data-plane client libraries (storage, databases, messaging, identity, secrets, monitoring, AI services) and management-plane libraries (`mgmt-` and `resource-manager-` manuals).
- Out of scope: provisioning infrastructure with Bicep, Terraform or the portal, and cloud architecture choices; those belong to the cloud-infrastructure domain. Model and prompt design belongs to the AI domains.
- Package names, versions, environment variable names and method signatures come from the manual you load, never from this file.

## Shared Rules

Each rule below was read in every manual named beside it. The manual stays the authority for package names, versions and exact calls.

| Rule | Stated in |
|---|---|
| Authenticate with a Microsoft Entra ID token credential (DefaultAzureCredential, or in Rust the developer-tools credential) rather than account keys, API keys or connection strings. | `azure-storage-blob-py`, `azure-cosmos-ts`, `azure-servicebus-ts`, `azure-ai-openai-dotnet`, `azure-cosmos-rust` |
| In production on Azure, prefer managed identity; developer sign-in (such as the Azure CLI) is for local runs. The .NET identity manual goes further and names a specific credential in production instead of the default chain. | `azure-identity-py`, `azure-identity-ts`, `azure-identity-java`, `azure-identity-dotnet`, `azure-identity-rust` |
| Never write credentials into code; supply them through environment variables or managed identity. | `azure-identity-py`, `azure-identity-ts`, `azure-identity-java` |
| Create a service client once and reuse it across requests and threads; the clients are thread-safe and are not meant to be built per call. | `azure-servicebus-dotnet`, `azure-servicebus-ts`, `azure-eventhub-dotnet`, `azure-eventhub-rust`, `azure-cosmos-java`, `azure-cosmos-rust`, `azure-ai-document-intelligence-dotnet`, `azure-ai-openai-dotnet` |
| Share one credential instance across all the clients that need it. | `azure-identity-dotnet`, `azure-identity-rust` |
| Release clients and credentials when finished: a context manager in Python, await using or dispose in .NET, an explicit close or dispose in TypeScript. | `azure-storage-blob-py`, `azure-eventhub-py`, `azure-identity-py`, `azure-servicebus-dotnet`, `azure-eventhub-dotnet`, `azure-cosmos-ts`, `azure-servicebus-ts` |
| Send many messages, events or documents through the batch APIs, which keep each request within the service size limit, rather than one call per item. | `azure-eventhub-py`, `azure-eventhub-dotnet`, `azure-servicebus-dotnet`, `azure-servicebus-ts`, `azure-search-documents-ts` |
| Expect throttling (HTTP 429): back off before retrying and honour the retry-after value the error carries. The manuals differ on how much the SDK already retries for you, so check the service manual before adding a retry loop. | `azure-cosmos-ts`, `azure-cosmos-java`, `azure-ai-openai-dotnet`, `azure-communication-sms-java` |

## Index

Find the service, then the language column; load that manual by name, or by its path in REFERENCES.md. An empty cell means no manual for that pair: use the closest language manual for concepts only, not for package names.

| Area | Service | Python | TypeScript | C#/.NET | Java | Rust |
|---|---|---|---|---|---|---|
| Identity & secrets | identity | `azure-identity-py` | `azure-identity-ts` | `azure-identity-dotnet` | `azure-identity-java` | `azure-identity-rust` |
| Identity & secrets | keyvault | `azure-keyvault-py` |  |  |  |  |
| Identity & secrets | keyvault-certificates |  |  |  |  | `azure-keyvault-certificates-rust` |
| Identity & secrets | keyvault-keys |  | `azure-keyvault-keys-ts` |  |  | `azure-keyvault-keys-rust` |
| Identity & secrets | keyvault-secrets |  | `azure-keyvault-secrets-ts` |  |  | `azure-keyvault-secrets-rust` |
| Identity & secrets | security-keyvault-keys |  |  | `azure-security-keyvault-keys-dotnet` | `azure-security-keyvault-keys-java` |  |
| Identity & secrets | security-keyvault-secrets |  |  |  | `azure-security-keyvault-secrets-java` |  |
| Identity & secrets | webjobs-ext: Entra authentication events |  |  | `microsoft-azure-webjobs-extensions-authentication-events-dotnet` |  |  |
| AI & agents | agent-framework: Foundry persistent agents | `agent-framework-azure-ai-py` |  |  |  |  |
| AI & agents | agents-v2: Foundry hosted container agents | `agents-v2-py` |  |  |  |  |
| AI & agents | agents: Microsoft 365 Agents | `m365-agents-py` | `m365-agents-ts` | `m365-agents-dotnet` |  |  |
| AI & agents | ai-agents-persistent |  |  | `azure-ai-agents-persistent-dotnet` | `azure-ai-agents-persistent-java` |  |
| AI & agents | ai-anomalydetector |  |  |  | `azure-ai-anomalydetector-java` |  |
| AI & agents | ai-contentsafety | `azure-ai-contentsafety-py` | `azure-ai-contentsafety-ts` |  | `azure-ai-contentsafety-java` |  |
| AI & agents | ai-contentunderstanding | `azure-ai-contentunderstanding-py` |  |  |  |  |
| AI & agents | ai-document-intelligence |  | `azure-ai-document-intelligence-ts` | `azure-ai-document-intelligence-dotnet` |  |  |
| AI & agents | ai-formrecognizer |  |  |  | `azure-ai-formrecognizer-java` |  |
| AI & agents | ai-ml | `azure-ai-ml-py` |  |  |  |  |
| AI & agents | ai-openai |  |  | `azure-ai-openai-dotnet` |  |  |
| AI & agents | ai-projects | `azure-ai-projects-py` | `azure-ai-projects-ts` | `azure-ai-projects-dotnet` | `azure-ai-projects-java` |  |
| AI & agents | ai-textanalytics | `azure-ai-textanalytics-py` |  |  |  |  |
| AI & agents | ai-transcription | `azure-ai-transcription-py` |  |  |  |  |
| AI & agents | ai-translation |  | `azure-ai-translation-ts` |  |  |  |
| AI & agents | ai-translation-document | `azure-ai-translation-document-py` |  |  |  |  |
| AI & agents | ai-translation-text | `azure-ai-translation-text-py` |  |  |  |  |
| AI & agents | ai-vision-imageanalysis | `azure-ai-vision-imageanalysis-py` |  |  | `azure-ai-vision-imageanalysis-java` |  |
| AI & agents | ai-voicelive | `azure-ai-voicelive-py` | `azure-ai-voicelive-ts` | `azure-ai-voicelive-dotnet` | `azure-ai-voicelive-java` |  |
| AI & agents | search-documents | `azure-search-documents-py` | `azure-search-documents-ts` | `azure-search-documents-dotnet` |  |  |
| AI & agents | speech-to-text-rest | `azure-speech-to-text-rest-py` |  |  |  |  |
| Data & storage | cosmos | `azure-cosmos-py` | `azure-cosmos-ts` |  | `azure-cosmos-java` | `azure-cosmos-rust` |
| Data & storage | cosmos-db | `azure-cosmos-db-py` |  |  |  |  |
| Data & storage | data-tables | `azure-data-tables-py` |  |  | `azure-data-tables-java` |  |
| Data & storage | postgres |  | `azure-postgres-ts` |  |  |  |
| Data & storage | storage-blob | `azure-storage-blob-py` | `azure-storage-blob-ts` |  | `azure-storage-blob-java` | `azure-storage-blob-rust` |
| Data & storage | storage-file-datalake | `azure-storage-file-datalake-py` |  |  |  |  |
| Data & storage | storage-file-share | `azure-storage-file-share-py` | `azure-storage-file-share-ts` |  |  |  |
| Data & storage | storage-queue | `azure-storage-queue-py` | `azure-storage-queue-ts` |  |  |  |
| Messaging & events | communication-callautomation |  |  |  | `azure-communication-callautomation-java` |  |
| Messaging & events | communication-callingserver |  |  |  | `azure-communication-callingserver-java` |  |
| Messaging & events | communication-chat |  |  |  | `azure-communication-chat-java` |  |
| Messaging & events | communication-common |  |  |  | `azure-communication-common-java` |  |
| Messaging & events | communication-sms |  |  |  | `azure-communication-sms-java` |  |
| Messaging & events | eventgrid | `azure-eventgrid-py` |  | `azure-eventgrid-dotnet` | `azure-eventgrid-java` |  |
| Messaging & events | eventhub | `azure-eventhub-py` | `azure-eventhub-ts` | `azure-eventhub-dotnet` | `azure-eventhub-java` | `azure-eventhub-rust` |
| Messaging & events | messaging-webpubsub |  |  |  | `azure-messaging-webpubsub-java` |  |
| Messaging & events | messaging-webpubsubservice | `azure-messaging-webpubsubservice-py` |  |  |  |  |
| Messaging & events | servicebus | `azure-servicebus-py` | `azure-servicebus-ts` | `azure-servicebus-dotnet` |  |  |
| Messaging & events | web-pubsub |  | `azure-web-pubsub-ts` |  |  |  |
| Config & monitoring | appconfiguration | `azure-appconfiguration-py` | `azure-appconfiguration-ts` |  | `azure-appconfiguration-java` |  |
| Config & monitoring | monitor-ingestion | `azure-monitor-ingestion-py` |  |  | `azure-monitor-ingestion-java` |  |
| Config & monitoring | monitor-opentelemetry | `azure-monitor-opentelemetry-py` | `azure-monitor-opentelemetry-ts` |  |  |  |
| Config & monitoring | monitor-opentelemetry-exporter | `azure-monitor-opentelemetry-exporter-py` |  |  | `azure-monitor-opentelemetry-exporter-java` |  |
| Config & monitoring | monitor-query | `azure-monitor-query-py` |  |  | `azure-monitor-query-java` |  |
| Compute & tooling | compute-batch |  |  |  | `azure-compute-batch-java` |  |
| Compute & tooling | containerregistry | `azure-containerregistry-py` |  |  |  |  |
| Compute & tooling | maps-search |  |  | `azure-maps-search-dotnet` |  |  |
| Compute & tooling | microsoft-playwright-testing |  | `azure-microsoft-playwright-testing-ts` |  |  |  |
| Management plane (ARM) | mgmt-apicenter | `azure-mgmt-apicenter-py` |  | `azure-mgmt-apicenter-dotnet` |  |  |
| Management plane (ARM) | mgmt-apimanagement | `azure-mgmt-apimanagement-py` |  | `azure-mgmt-apimanagement-dotnet` |  |  |
| Management plane (ARM) | mgmt-applicationinsights |  |  | `azure-mgmt-applicationinsights-dotnet` |  |  |
| Management plane (ARM) | mgmt-arizeaiobservabilityeval |  |  | `azure-mgmt-arizeaiobservabilityeval-dotnet` |  |  |
| Management plane (ARM) | mgmt-botservice | `azure-mgmt-botservice-py` |  | `azure-mgmt-botservice-dotnet` |  |  |
| Management plane (ARM) | mgmt-fabric | `azure-mgmt-fabric-py` |  | `azure-mgmt-fabric-dotnet` |  |  |
| Management plane (ARM) | mgmt-mongodbatlas |  |  | `azure-mgmt-mongodbatlas-dotnet` |  |  |
| Management plane (ARM) | mgmt-weightsandbiases |  |  | `azure-mgmt-weightsandbiases-dotnet` |  |  |
| Management plane (ARM) | resource-manager-cosmosdb |  |  | `azure-resource-manager-cosmosdb-dotnet` |  |  |
| Management plane (ARM) | resource-manager-durabletask |  |  | `azure-resource-manager-durabletask-dotnet` |  |  |
| Management plane (ARM) | resource-manager-mysql |  |  | `azure-resource-manager-mysql-dotnet` |  |  |
| Management plane (ARM) | resource-manager-playwright |  |  | `azure-resource-manager-playwright-dotnet` |  |  |
| Management plane (ARM) | resource-manager-postgresql |  |  | `azure-resource-manager-postgresql-dotnet` |  |  |
| Management plane (ARM) | resource-manager-redis |  |  | `azure-resource-manager-redis-dotnet` |  |  |
| Management plane (ARM) | resource-manager-sql |  |  | `azure-resource-manager-sql-dotnet` |  |  |
| Compute & tooling | functions (any language; patterns, not one SDK) | `azure-functions` | | | | |

## Credits & Licences

The manuals keep their own licences and credits in their own folders; the shared rules above are paraphrased from the manuals cited in each row.
