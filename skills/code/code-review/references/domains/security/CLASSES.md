# Security — check classes

**Applies when:** Recon seeds Security ledger units, and when a reviewer or verifier names a class. The ids are stable: a ledger unit and a record refer to a class only by its id. Each class points to the Cloudflare section that defines it; read that section, not this table, for the checks.

## Core classes — always available

| id | name | defined in |
|---|---|---|
| `security.injection` | Injection | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Injection** |
| `security.access-control` | Access control | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Access control** |
| `security.resource-file` | Resource and file handling | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Resource and file handling** |
| `security.crypto-secrets` | Cryptography and secrets | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Cryptography and secrets** |
| `security.business-logic` | Business logic | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Business logic** |
| `security.feature-abuse` | Feature abuse and data leakage | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Feature abuse and data leakage** |
| `security.chained-boundaries` | Chained vulnerabilities and trust boundaries | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Chained vulnerabilities and trust boundaries** |
| `security.wildcard` | Wildcard | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Wildcard** |
| `security.obvious` | Obvious things | [ATTACK-CLASSES.md](ATTACK-CLASSES.md) → **Obvious things** |

## Companion classes — only when Recon selects the companion

A companion is selected by the trust boundary the change touches (see [DOMAIN.md](DOMAIN.md) → When it applies), never by a language or library name. Units for a companion class exist only when its companion is listed in `run.json` → `companions.security`.

| id | name | defined in |
|---|---|---|
| `security.ai-context-retrieval-and-memory` | Context, retrieval, and memory | [AI-AND-LLM.md](AI-AND-LLM.md) → Context, retrieval, and memory |
| `security.ai-tool-and-action` | Tool and action | [AI-AND-LLM.md](AI-AND-LLM.md) → Tool and action |
| `security.ai-mcp-and-sub-agent` | MCP and sub-agent | [AI-AND-LLM.md](AI-AND-LLM.md) → MCP and sub-agent |
| `security.ai-output-and-disclosure` | Output and disclosure | [AI-AND-LLM.md](AI-AND-LLM.md) → Output and disclosure |
| `security.client-dom-and-object-state` | DOM and object-state | [CLIENT-SIDE.md](CLIENT-SIDE.md) → DOM and object-state |
| `security.client-cross-origin-messaging-and-network` | Cross-origin messaging and network | [CLIENT-SIDE.md](CLIENT-SIDE.md) → Cross-origin messaging and network |
| `security.client-service-worker-and-browser-storage` | Service-worker and browser-storage | [CLIENT-SIDE.md](CLIENT-SIDE.md) → Service-worker and browser-storage |
| `security.client-cross-site-information` | Cross-site information | [CLIENT-SIDE.md](CLIENT-SIDE.md) → Cross-site information |
| `security.client-ui-redress-and-navigation` | UI-redress and navigation | [CLIENT-SIDE.md](CLIENT-SIDE.md) → UI-redress and navigation |
| `security.cloud-workload-identity-and-iam` | Workload identity and IAM | [CLOUD-AND-DEPLOYMENT.md](CLOUD-AND-DEPLOYMENT.md) → Workload identity and IAM |
| `security.cloud-ingress-network-and-control-plane` | Ingress, network, and control-plane | [CLOUD-AND-DEPLOYMENT.md](CLOUD-AND-DEPLOYMENT.md) → Ingress, network, and control-plane |
| `security.cloud-container-and-orchestration` | Container and orchestration | [CLOUD-AND-DEPLOYMENT.md](CLOUD-AND-DEPLOYMENT.md) → Container and orchestration |
| `security.cloud-configuration-and-secret-lifecycle` | Configuration and secret lifecycle | [CLOUD-AND-DEPLOYMENT.md](CLOUD-AND-DEPLOYMENT.md) → Configuration and secret lifecycle |
| `security.cloud-managed-storage-events-and-edge` | Managed storage, events, and edge | [CLOUD-AND-DEPLOYMENT.md](CLOUD-AND-DEPLOYMENT.md) → Managed storage, events, and edge |
| `security.data-tenant-and-object-isolation` | Tenant and object-isolation | [DATA-ISOLATION-AND-LIFECYCLE.md](DATA-ISOLATION-AND-LIFECYCLE.md) → Tenant and object-isolation |
| `security.data-derived-data-and-disclosure` | Derived-data and disclosure | [DATA-ISOLATION-AND-LIFECYCLE.md](DATA-ISOLATION-AND-LIFECYCLE.md) → Derived-data and disclosure |
| `security.data-export-backup-restore-and-migration` | Export, backup, restore, and migration | [DATA-ISOLATION-AND-LIFECYCLE.md](DATA-ISOLATION-AND-LIFECYCLE.md) → Export, backup, restore, and migration |
| `security.data-deletion-revocation-and-lifecycle` | Deletion, revocation, and lifecycle | [DATA-ISOLATION-AND-LIFECYCLE.md](DATA-ISOLATION-AND-LIFECYCLE.md) → Deletion, revocation, and lifecycle |
| `security.local-deep-link-callback-and-navigation` | Deep-link, callback, and navigation | [DESKTOP-MOBILE-AND-LOCAL-IPC.md](DESKTOP-MOBILE-AND-LOCAL-IPC.md) → Deep-link, callback, and navigation |
| `security.local-webview-and-native-bridge` | Webview and native-bridge | [DESKTOP-MOBILE-AND-LOCAL-IPC.md](DESKTOP-MOBILE-AND-LOCAL-IPC.md) → Webview and native-bridge |
| `security.local-local-ipc-and-exported-component` | Local IPC and exported-component | [DESKTOP-MOBILE-AND-LOCAL-IPC.md](DESKTOP-MOBILE-AND-LOCAL-IPC.md) → Local IPC and exported-component |
| `security.local-privileged-helper-and-local-file` | Privileged-helper and local-file | [DESKTOP-MOBILE-AND-LOCAL-IPC.md](DESKTOP-MOBILE-AND-LOCAL-IPC.md) → Privileged-helper and local-file |
| `security.local-application-state-and-device-lifecycle` | Application-state and device-lifecycle | [DESKTOP-MOBILE-AND-LOCAL-IPC.md](DESKTOP-MOBILE-AND-LOCAL-IPC.md) → Application-state and device-lifecycle |
| `security.memory-bounds-integer-and-representation` | Bounds, integer, and representation | [MEMORY-SAFETY-AND-BINARY.md](MEMORY-SAFETY-AND-BINARY.md) → Bounds, integer, and representation |
| `security.memory-lifetime-type-and-concurrency` | Lifetime, type, and concurrency | [MEMORY-SAFETY-AND-BINARY.md](MEMORY-SAFETY-AND-BINARY.md) → Lifetime, type, and concurrency |
| `security.memory-ffi-and-abi` | FFI and ABI | [MEMORY-SAFETY-AND-BINARY.md](MEMORY-SAFETY-AND-BINARY.md) → FFI and ABI |
| `security.memory-binary-loading-and-runtime` | Binary loading and runtime | [MEMORY-SAFETY-AND-BINARY.md](MEMORY-SAFETY-AND-BINARY.md) → Binary loading and runtime |
| `security.memory-kernel-and-privileged-interface` | Kernel and privileged-interface | [MEMORY-SAFETY-AND-BINARY.md](MEMORY-SAFETY-AND-BINARY.md) → Kernel and privileged-interface |
| `security.protocol-framing-schema-and-interpretation` | Framing, schema, and interpretation | [PROTOCOLS-RPC-AND-MESSAGING.md](PROTOCOLS-RPC-AND-MESSAGING.md) → Framing, schema, and interpretation |
| `security.protocol-rpc-identity-and-authorization` | RPC identity and authorization | [PROTOCOLS-RPC-AND-MESSAGING.md](PROTOCOLS-RPC-AND-MESSAGING.md) → RPC identity and authorization |
| `security.protocol-broker-and-queue-isolation` | Broker and queue isolation | [PROTOCOLS-RPC-AND-MESSAGING.md](PROTOCOLS-RPC-AND-MESSAGING.md) → Broker and queue isolation |
| `security.protocol-replay-ordering-and-transaction` | Replay, ordering, and transaction | [PROTOCOLS-RPC-AND-MESSAGING.md](PROTOCOLS-RPC-AND-MESSAGING.md) → Replay, ordering, and transaction |
| `security.resource-computational-amplification` | Computational amplification | [RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](RESOURCE-EXHAUSTION-AND-AVAILABILITY.md) → Computational amplification |
| `security.resource-resource-accumulation` | Resource accumulation | [RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](RESOURCE-EXHAUSTION-AND-AVAILABILITY.md) → Resource accumulation |
| `security.resource-quota-and-scheduling` | Quota and scheduling | [RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](RESOURCE-EXHAUSTION-AND-AVAILABILITY.md) → Quota and scheduling |
| `security.resource-failure-and-recovery` | Failure and recovery | [RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](RESOURCE-EXHAUSTION-AND-AVAILABILITY.md) → Failure and recovery |
| `security.supply-dependency-and-build-input` | Dependency and build-input | [SUPPLY-CHAIN-AND-RELEASE.md](SUPPLY-CHAIN-AND-RELEASE.md) → Dependency and build-input |
| `security.supply-ci-and-automation` | CI and automation | [SUPPLY-CHAIN-AND-RELEASE.md](SUPPLY-CHAIN-AND-RELEASE.md) → CI and automation |
| `security.supply-release-and-update` | Release and update | [SUPPLY-CHAIN-AND-RELEASE.md](SUPPLY-CHAIN-AND-RELEASE.md) → Release and update |
| `security.web-http-framing-and-cache` | HTTP framing and cache | [WEB-PROTOCOL-AND-AUTH.md](WEB-PROTOCOL-AND-AUTH.md) → HTTP framing and cache |
| `security.web-browser-session` | Browser-session | [WEB-PROTOCOL-AND-AUTH.md](WEB-PROTOCOL-AND-AUTH.md) → Browser-session |
| `security.web-federated-identity` | Federated-identity | [WEB-PROTOCOL-AND-AUTH.md](WEB-PROTOCOL-AND-AUTH.md) → Federated-identity |
| `security.web-mfa-passkey-and-account-transition` | MFA, passkey, and account-transition | [WEB-PROTOCOL-AND-AUTH.md](WEB-PROTOCOL-AND-AUTH.md) → MFA, passkey, and account-transition |
| `security.web-api-key-and-mtls` | API-key and mTLS | [WEB-PROTOCOL-AND-AUTH.md](WEB-PROTOCOL-AND-AUTH.md) → API-key and mTLS |
