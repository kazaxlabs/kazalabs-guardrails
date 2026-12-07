---
name: web3-and-crypto
description: "Write, test, review and prepare smart contracts and dApps: Solidity security, Hardhat or Foundry testing, DeFi building blocks (staking, AMM, governance, lending, flash loans), ERC-20/721/1155 tokens and NFTs, wallet integration, and audit preparation. Use when the user says smart contract, Solidity, EVM, DeFi, NFT, token, reentrancy, Foundry, Hardhat, dApp or blockchain. Routes Bitcoin Lightning design and wallet or trading agents to the reference skills in REFERENCES.md. Do not use for card payments, subscriptions or invoicing, or for investment advice."
kind: domain-merged
purpose: build-and-integrate
stack: agnostic
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 5
---

# Web3 and Crypto

One loop for on-chain code: pin the threat model, build on audited libraries, test attacks as well as features, run static analysis, rehearse on a fork and a testnet, and never move real value without the owner's explicit approval. Merged from five smart-contract skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Writing or changing a smart contract (Solidity on EVM chains; the same rules apply to Vyper or Rust contracts on other chains).
- Reviewing a contract for vulnerabilities or preparing it for an external audit.
- Setting up or extending a Hardhat or Foundry test suite, including fuzzing and fork tests.
- Building a DeFi component (staking, AMM, governance, lending, flash loan) or a token or NFT collection.
- Wiring a dApp front end to wallets and contracts.

**Do not use when:**
- The task is card payments, subscriptions or invoicing (`payments-and-billing` domain).
- The user wants investment, trading or tax advice: decline the advice and offer the engineering.
- The task is Bitcoin Lightning protocol design: load `lightning-architecture-review`, `lightning-channel-factories` or `lightning-factory-explainer`.
- An agent is to sign or send transactions from a wallet: load `aomi-transact` or `emblemai-crypto-wallet`, and treat every signature as an irreversible, outward-facing action.

## Core Principles & Behavioural Rules

1. **Deployed code is permanent and holds value.** A bug can be exploited by anyone, at once, and usually cannot be patched. Security outranks gas savings and feature speed.
2. **Never move real value without approval.** Deploying to mainnet, signing, sending, bridging or approving token allowances on a live network needs the owner's explicit approval each time. Default to a local node, a fork or a testnet.
3. **Keys never touch code or chat.** Read private keys, mnemonics and RPC or API keys from environment variables or an encrypted keystore; never write them into config files, tests, logs or replies. Redact any found and tell the owner to rotate it.
4. **Use audited libraries; do not hand-roll standards.** Build tokens, access control, reentrancy guards, pausing and safe transfers on a maintained library such as OpenZeppelin or Solmate, and check every import against the version actually installed.
5. **Checks, effects, interactions.** Validate, then update state, then make external calls; add a reentrancy guard on functions that move value. Prefer pull payments (users withdraw) over pushing funds in loops.
6. **Treat every external call and every price as hostile.** Check return values (use `SafeERC20` for tokens), never trust `tx.origin` for authentication, never `delegatecall` into untrusted code, and never use a spot AMM reserve ratio as a price oracle.
7. **Templates are starting points, not production code.** Member templates illustrate the mechanics; any contract that will hold value needs tests, static analysis and an independent audit first.
8. **Evidence over assurance.** Report the command run and its result (test run, coverage, Slither output, gas report). A pass count over self-written tests is intent, not proof of safety; say so.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Scope and threat model.** Establish the chain or chains, the compiler and library versions, who can call each function, what value the contract holds, which external contracts and oracles it trusts, whether it must be upgradeable, and who holds admin powers.
*Exit:* a short written list of assets, actors, trust assumptions and admin powers.

**Phase 2: Design.** Choose the standard (ERC-20, ERC-721, ERC-1155, ERC-4626 and so on) and the library base. Decide upgradeability up front (immutable, or a proxy pattern such as transparent or UUPS with storage-layout discipline). Put admin powers behind a multisig and, for protocol changes, a timelock. Add an emergency pause only where someone accountable can use it. For governance, weigh votes from a past snapshot (for example `getPastVotes`) so flash-loaned tokens cannot vote.
*Exit:* a design note naming the standard, library, upgrade model and each privileged role.

**Phase 3: Implement.** Pin the compiler version (`pragma solidity 0.8.x;`, not a floating `^`). Apply checks, effects, interactions; `nonReentrant` on value-moving functions; `SafeERC20` for token transfers; input validation with custom errors or `require`; events for every state change. Swaps and liquidity actions take a minimum-output and a deadline parameter. Oracle reads check staleness and bounds. Use `calldata` for read-only array arguments and pack storage where it does not complicate audits.
*Exit:* the code compiles with zero warnings on the pinned compiler.

**Phase 4: Test features and attacks.** Unit tests with fixtures (`loadFixture` in Hardhat, `setUp` in Foundry) for every function, revert path and event. Then attack tests: reentrancy through a malicious receiver, unauthorised callers, boundary values, rounding, and front-running or sandwich scenarios. Fuzz properties (`forge test` fuzz inputs, invariant tests) for balances and supply. Assert the exact revert reason (`vm.expectRevert` or `revertedWith` and `revertedWithCustomError`).
*Exit:* the suite passes; coverage and gas reports were run and their output is shown.

**Phase 5: Static analysis and fork rehearsal.** Run Slither (and, where available, Mythril or Echidna) and triage every finding as fixed, accepted with reason, or false positive. Run integration tests on a mainnet fork pinned to a block number, with RPC URLs from environment variables. Deploy to a current public testnet and verify the source on the block explorer.
*Exit:* an analysis findings table with a disposition for each, and a testnet address with verified source.

**Phase 6: Audit preparation and hand-off.** Write NatSpec for every external function, a list of known risks and trust assumptions, the admin-role map, and the deployment and upgrade procedure. Recommend an independent audit for anything that will hold value. Mainnet deployment happens only on the owner's explicit instruction.
*Exit:* an audit pack (code at a fixed commit, tests, analysis results, risk list) and a recorded approval or a stated "not deployed".

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Auditing an existing contract | Read the threat model, then walk the common-vulnerability checklist: reentrancy, access control, unchecked calls, `tx.origin`, `delegatecall`, oracle manipulation, front-running, unbounded loops, floating pragma, upgrade safety | Write a failing attack test for each suspected issue before calling it a finding; the playbook in the Reference Layer has vulnerable and fixed examples |
| Staking or rewards | Reward-per-token accounting updated on every stake, withdraw and claim | Guard with `nonReentrant`; fund rewards before starting a period |
| AMM or swap | Constant-product maths, fee on input, slippage and deadline parameters, reserves updated after transfers | Never expose the spot reserve ratio as a price for other contracts |
| Flash loan | Check the balance after the callback covers principal plus fee | Assume any caller can borrow the whole pool for one transaction; review every function for that |
| Governance | Snapshot voting power, proposal threshold, quorum, timelock before execution | Flash-loaned votes are the main risk without snapshots |
| NFT collection | ERC-721 (unique) or ERC-1155 (multi-copy); metadata on IPFS with pinning, or on-chain; royalties via EIP-2981 | Enumeration costs gas on every transfer; add it only if a consumer needs it. Batch minting can use ERC721A; Merkle proofs for allowlists |
| Soulbound or dynamic NFTs | Block transfers in the transfer hook, or update metadata from a trusted source | State how metadata changes are authorised |
| Upgradeable contract | Initialiser instead of constructor, storage gaps, no reordering of storage variables, upgrade behind multisig and timelock | Test the upgrade itself on a fork |
| Non-EVM chain (Solana, Cosmos, NEAR and others) | Apply the same phases with the chain's own framework (Anchor for Solana) | The EVM-specific checks do not transfer directly; state which ones apply |
| dApp front end | A maintained wallet library (wagmi, viem, ethers); show the user what they sign; handle wrong-network and rejected-signature states | Never request unlimited token approval by default |
| Agent that signs transactions | Load `aomi-transact` or `emblemai-crypto-wallet` | Simulate first; require approval per transaction |
| Lightning, channel factories, Layer 2 on Bitcoin | Load `lightning-architecture-review` | `lightning-channel-factories` for depth, `lightning-factory-explainer` for plain-language explanations |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Production readiness of templates | `defi-protocol-templates`: offers "production-ready templates" for staking, AMMs, governance, lending | `defi-protocol-templates` best practices and `solidity-security`: test thoroughly and audit professionally before launch | Treat templates as illustrations; nothing holding value ships without Phases 4 to 6 and an independent audit | Its own AMM omits slippage and deadline parameters and its transfers ignore return values, so it is not production code |
| Token transfer handling | `defi-protocol-templates`: calls `transfer` and `transferFrom` directly and ignores the returned value | `solidity-security`: always check return values of external calls | Use `SafeERC20` (`safeTransfer`, `safeTransferFrom`) for every token transfer | Some tokens return false instead of reverting, and an unchecked false lets accounting drift from balances |
| Front-running defence | `solidity-security`: calls a swap with a minimum-output check "vulnerable" and prescribes commit-reveal | `defi-protocol-templates`: swaps with no slippage parameter at all | Every swap takes a minimum output and a deadline; use commit-reveal only where the action's content must stay hidden until reveal (auctions, games, sealed bids) | Slippage bounds limit sandwich losses without an extra transaction; commit-reveal adds latency and its own griefing risks |
| Compiler pragma | `defi-protocol-templates`, `nft-standards`, `web3-testing`: examples use `pragma solidity ^0.8.0` | `solidity-security`: floating pragma is a pitfall; pin a specific version | Pin the exact compiler version in deployable contracts; a range is acceptable only in libraries meant for others to compile | The deployed bytecode must match what was tested and audited |
| Admin powers | `defi-protocol-templates`, `nft-standards`: templates use a single `Ownable` owner for privileged functions | `defi-protocol-templates` common patterns and `blockchain-developer`: multisig and timelocks for critical operations | Single owner only in local tests; on any public network, privileged roles sit behind a multisig, and protocol changes behind a timelock | One compromised key would control the whole contract |
| Small integer types | `solidity-security`: use `uint256` rather than smaller types to save gas | `solidity-security`: pack smaller types into one storage slot to save gas | Pack smaller types in storage when they are read or written together; use `uint256` for locals, arguments and lone storage values | Packing saves storage slots; smaller types save nothing outside packed storage and add conversion cost |
| Expected-failure tests | `web3-testing`: names a test `testFail...` and lets any revert pass | `web3-testing`: `vm.expectRevert("reason")` | Assert the specific revert reason or custom error | A test that passes on any revert also passes on the wrong revert |

Removed while merging: `web3-testing`'s ">90% coverage" target and its fixed gas ceiling in a test (unmeasured; report the coverage and gas actually measured instead); `web3-testing`'s Goerli testnet config and hard-coded private-key account list (Goerli's retirement is a model-prior, not verified this session; keys belong in a keystore or environment variables); `blockchain-developer`'s capability list, kept only as scope; the `references/`, `assets/` and `scripts/` files that `web3-testing`, `defi-protocol-templates`, `nft-standards` and `solidity-security` list but do not contain. Members' OpenZeppelin import paths (for example `security/ReentrancyGuard.sol`, `utils/Counters.sol`) may not match the current library major version; this is a model-prior, not verified this session, so Phase 3 requires checking imports against the installed version.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Vulnerable and fixed examples: reentrancy, overflow, access control, front-running, pull payments, circuit breaker, gas patterns, security tests | `skills/7. Security/Hacking/solidity-security/resources/implementation-playbook.md` | manual |
| Staking, AMM, governance and flash-loan template code (read with the rulings above) | `skills/2. Business/Operations/defi-protocol-templates/SKILL.md` | manual |
| ERC-721, ERC-1155, metadata, EIP-2981, soulbound and ERC721A examples | `skills/5. General/Other/nft-standards/SKILL.md` | manual |
| Hardhat and Foundry test, fork, impersonation and verification examples | `skills/1. Architecture/Patterns/web3-testing/SKILL.md` | manual |
| Bitcoin Lightning architecture review | `skills/7. Security/Other/lightning-architecture-review/SKILL.md` | manual |
| Agent-driven EVM transactions | `skills/5. General/Other/aomi-transact/SKILL.md` | manual |
| Every other skill in this domain | `skills/0. Domains/agnostic/web3-and-crypto/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds attributions only.

| Skill | Repo Path | Source | Licence | Role |
|---|---|---|---|---|
| `solidity-security` | `skills/7. Security/Hacking/solidity-security` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `web3-testing` | `skills/1. Architecture/Patterns/web3-testing` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `defi-protocol-templates` | `skills/2. Business/Operations/defi-protocol-templates` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `nft-standards` | `skills/5. General/Other/nft-standards` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `blockchain-developer` | `skills/5. General/Other/blockchain-developer` | community | CC BY 4.0; Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
