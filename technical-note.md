--- BEGIN PUBLICATION ---

# Who acted, under what authority, and how would we test it?

## Authorization evidence and rule-level test vectors for ISO 20022 payments

**Jiahui Miao**, vertciti (VERTCITY LLC) — contact@vertciti.com
Technical note, version 1.0, December 2026

### Abstract

ISO 20022 payment messages model whose money moves very well, and model who actually acted, and under what authority, hardly at all. As initiation passes to treasury platforms, outsourced operators and AI agents acting inside granted limits, that gap stops being theoretical: the interbank record cannot say that a delegate initiated a payment, which delegate, under which mandate, or where the evidence is held. This note does four things. It names the authorization objects at the business model layer — ten terms, designed around the two words that are already taken, "agent" and "mandate." It shows the message gap concretely in pacs.008 and pacs.009, with six use cases, current-state and proposed message fragments, and a field-by-field account of why existing elements do not cover the requirement. It proposes one optional, backward-compatible component whose minimum content is a mandate reference, carrying assertions and evidence pointers rather than credentials or limits. And it describes a rule-level test-vector method, built and exercised on ten CBPR+ usage-guideline rules, for making rules of this kind — conditional presence, mutual exclusion, cross-document agreement, evidence provenance — reproducible between implementers who disagree. A change request on the message component was submitted to the ISO 20022 Registration Authority on 18 November 2026; no reference number or decision is claimed. The test vectors are not a conformance suite. The note is offered so that the model, the proposal and the method can be cited, criticised and reused as one piece of work.

**Keywords:** ISO 20022; pacs.008; pacs.009; CBPR+; delegated initiation; delegation mandate; authorization evidence; AI agents; test vectors; market practice

---

## 1. The problem

ISO 20022 payment messages answer three different questions as if they were one:

1. **Whose money moves?** The debtor, and behind the debtor the ultimate debtor. This is modelled well.
2. **Who actually acted?** Increasingly, not the account holder and not a bank employee, but software acting for the account holder — a treasury system that decides timing, a platform that pays out on a trigger, an AI agent instructed in natural language to "keep the suppliers paid."
3. **Under what authority did it act, and where is the proof?** A standing instruction, a capped mandate, a one-off approval, a policy. Something granted it, something bounds it, and someone will ask for it later — in a dispute, an audit, or a fraud investigation.

Today the first answer travels end to end and the other two mostly do not. The customer-to-bank layer at least knows an initiating party exists; pain.001 carries one. At the pain-to-pacs boundary that knowledge is dropped: pacs.008 has debtor, ultimate debtor and agents in the financial-institution sense, but no structured place for "this transfer was initiated by a delegate, here is who the delegate is, here is the mandate it acted under." pacs.009 has the same gap one level up, where the delegate may be operating a financial institution's own liquidity. What survives in practice is free text, supplementary data agreed bilaterally, or nothing. Each scheme and vendor that needs the information is now inventing its own version of it, and the better a community disciplines its message — structured remittance, restricted free text, predictable supplementary data — the less room there is for the workaround. Structured requirement, no structured home.

Three boundaries run through everything below. **Reference, do not carry:** a payment message should carry identifiers and evidence pointers, not credentials, not the mandate document, not a biometric. **The standard models the claim, not its legal truth:** whether a mandate is valid in a given jurisdiction is not something a message can settle, but "the initiator asserts mandate X, granted by Y, evidence held at Z" is exactly what a message can carry. **No technology in the definitions:** nothing here depends on AI, on a particular identity framework, or on how the delegate is implemented. A shell script with a payment API key raises the same modelling questions as a language model; the language model only makes the questions urgent, because its instructions are no longer a fixed program someone can inspect.

### Status of the related work, stated plainly

A change request titled "Agent-initiated payment identification and authorization evidence in pacs.008 and pacs.009" was submitted to the ISO 20022 Registration Authority on 18 November 2026 (submitting organisation VERTCITY LLC). At the time of writing no reference number, validity decision, Catalogue listing or approval has been received, and none is claimed. A written contribution on the terminology in section 2 was sent to the RMG working group on the ISO 20022 business model layer in December 2026. On the test-vector side, a sample package covering ten CBPR+ usage-guideline rules — an index of the ten rules and two fully worked examples — was sent to the PMPG secretariat on 6 December 2026; no response, adoption or citation is claimed for it. The complete ten-rule package, `cbprplus-rule-test-vectors/1.0.0+sr2025`, was frozen and submitted to the PMPG secretariat on 11 December 2026. Its controlling identifiers are immutable ZIP SHA-256 `71cace9f739aaef6f4496050c6a3001f0b935f6cd0df1d32dcd27e699a6b9088`, manifest version `1.0.0+sr2025`, and 25 cases in 28 XML documents; a clean-directory rerun matched the file fingerprints and all 25 stated target-rule outcomes. No PMPG response, adoption or citation had been recorded when this note was prepared. Delivered, acknowledged, adopted and cited are different facts, and this note keeps them separate throughout.

## 2. Naming the authorization objects

Two naming collisions are the reason this has to happen at the business model layer before any message work:

- **"Agent" is taken.** In ISO 20022 an agent is a financial institution acting for a party — debtor agent, creditor agent, intermediary agent. The industry outside the standard uses "agent" for the software that initiates. Adopt the outside word unqualified and every rule and implementation guide inherits the ambiguity.
- **"Mandate" is half taken.** Direct debit already has a mandate: the debtor's authorization for a creditor to collect, with mandate identification in the pain.008 family. A delegation mandate runs in the opposite direction — the account holder authorizes a delegate to initiate payments out. Same legal root, opposite flow, different parties, different lifecycle. Reusing the direct-debit object unchanged would be wrong; ignoring the precedent would be wasteful.

The objects are needed by pain, pacs, camt reporting and the API resources at the same time. If each surface names them separately, we will spend a decade mapping synonyms. Ten terms follow; for each, a business-model definition, its relation to what already exists (**new object**, **extension**, or **terminology only**), and the gap it closes.

| # | Term | Definition (business model layer) | Relation to existing model | Gap it closes |
|---|---|---|---|---|
| 1 | **Delegated initiator** | A party, human or automated, that initiates a payment on behalf of the account holder under a delegation mandate, and is neither the account holder nor a financial institution agent in the chain. | **Extension** of Party, with a role distinct from initiating party as used in pain.001 and from agent in the FI sense. | Gives the actor a name that does not collide with debtor/creditor agent, and lets the role survive the pain-to-pacs boundary. |
| 2 | **Authorizing principal** | The party that granted the delegation mandate and remains accountable for payments initiated under it, normally but not always the debtor. | **Terminology only**, a role played by an existing Party; "principal" alone is avoided because of the amount sense. | Separates "whose money" from "who authorized the delegate" — they differ in corporate groups, platforms and fiduciary arrangements. |
| 3 | **Delegation mandate** | The grant by an authorizing principal to a delegated initiator of authority to initiate payments of defined kinds, within a mandate scope, for a defined period, revocable by the principal. | **New object**, sibling to the direct-debit mandate, not a reuse of it: opposite direction, different parties, different lifecycle. | The thing every later question refers to. Without the object, scope, status and evidence have nothing to attach to. |
| 4 | **Mandate scope** | The bounds of a delegation mandate: permitted payment types and purposes, amount and frequency limits, permitted counterparties or counterparty classes, accounts, currency and time bounds. | **New object**, component of delegation mandate; limit structures may borrow from existing amount/period components. | "Was this payment inside the authority granted?" is unanswerable if scope lives only in a contract PDF. Scope is also where a capped AI mandate differs from a standing order. |
| 5 | **Mandate reference** | The identifier by which a payment, report or enquiry refers to the delegation mandate under which it was initiated, unique at least within the principal's account servicing institution. | **Extension**: an identification component in the style of existing mandate identification, pointed at the new object. | The minimum that must travel in the message. Everything else can be retrieved; this cannot be reconstructed downstream. |
| 6 | **Authorization evidence** | The record that a specific initiation was covered by a delegation mandate: the mandate reference, the time of initiation, the basis on which scope was checked, and a pointer to where the underlying record is held. | **New object**. Deliberately a pointer-and-assertion structure, not a container for credentials or documents. | Disputes and audits ask for evidence, not for the mandate in the abstract. Today the evidence, if it exists, is in the delegate's logs in the delegate's format. |
| 7 | **Approval event** | A discrete act of approval by the principal or a person acting for the principal — at mandate grant, or for a single payment above a scope threshold — with time, approver and method recorded. | **New object**, small; method as a code list, not free text. | Distinguishes "a human approved this payment" from "a human approved a mandate eight months ago." Fraud and liability treatment differ, and messages currently cannot say which happened. |
| 8 | **Delegation chain** | The ordered sequence of delegations between the authorizing principal and the delegated initiator that acted, where authority has been sub-delegated (principal to platform, platform to agent, agent to sub-agent). | **New object**, recursive use of delegation mandate; depth and truncation rules needed. | Real deployments already sub-delegate. If the model assumes one hop, the second hop becomes invisible exactly where accountability gets interesting. |
| 9 | **Mandate status** | The state of a delegation mandate at a point in time — active, suspended, revoked, expired, exhausted (limit consumed) — and the time from which the state applies. | **Extension**: status pattern exists elsewhere in the model; the value set and the "exhausted" state are specific here. | A revoked mandate that still initiates payments is the failure case everyone will meet first. Status has to be checkable at initiation and statable afterwards. |
| 10 | **Accountable party** | The party that bears responsibility for a payment initiated under a delegation mandate, as asserted for message and reporting purposes, without prejudice to legal determination. | **Terminology only**, a role; default is the authorizing principal, stated explicitly only when it differs. | Stops the silent assumption that the delegate, the platform or the account holder is liable, and gives reporting (camt) and investigations a consistent name to use. |

What this deliberately does not do: identify or authenticate anyone (certificates, API credentials, decentralized identifiers and bank-issued tokens are security and scheme questions; the model needs the party and the reference, not the proof mechanism); put the mandate in the payment (grant, amendment and revocation are their own business processes, closer to direct-debit mandate management than to credit transfer); or assume the delegate is an AI. Automated initiation is the general case; AI agents are the reason the general case can no longer be left to bilateral practice.

## 3. Six use cases

Chosen because they fail in different places. The first four are pacs.008 territory, the fifth is the cross-border version of all of them, the sixth is why pacs.009 belongs in the same request.

**3.1 Corporate treasury agent paying suppliers.** A mid-size manufacturer gives its treasury platform — now with an AI layer that reads invoices, matches purchase orders and chooses payment dates inside terms — authority to pay approved suppliers up to EUR 250,000 per payment and EUR 2 million per day, from two operating accounts, in EUR and USD. A human treasurer approved the mandate in March. Nobody approves the individual payments; that is the point of the arrangement. *Who acted:* the platform's payment agent, a delegated initiator. *Authority:* a delegation mandate with amount, daily-cap, account, currency and counterparty-class scope. *What the message carries today:* debtor = the manufacturer, debtor agent = its bank, remittance information about the invoice. The pain.001 that started this may have named an initiating party; at the pain-to-pacs boundary that is dropped. When a supplier payment is later disputed — wrong account, duplicate, a manipulated invoice — the interbank record cannot say that a delegate initiated it, which delegate, or under which mandate. The evidence exists, in the platform's logs, in the platform's format, retrievable by contract rather than by reference.

**3.2 Consumer delegate.** A retail customer instructs a personal AI assistant, in natural language, to "keep the rent and utilities paid and move anything above 5,000 into savings at month end." The assistant initiates through the bank's API under a delegation mandate the customer granted in the banking app, with a per-payment cap and a requirement that any new payee needs a one-off approval. Two payments leave the same account on the same day, one inside standing scope and one human-approved above the usual pattern. Fraud monitoring, liability rules and the customer herself all care about the difference. pacs.008 cannot state it — and the receiving side sees an ordinary credit transfer and applies ordinary assumptions about a human having typed it.

**3.3 The capped mandate and the payment at the edge.** A family office grants an agent authority to settle capital calls up to USD 500,000 each, USD 3 million in aggregate, to a named list of fund accounts, until 31 December. In November a capital call of USD 480,000 arrives; it is inside the per-payment cap but would take the aggregate to USD 3.1 million. The agent either stops, or escalates for an approval event, or — in the failure version of this story — pays. Scope is exactly the information that decides whether this payment was authorized, and it lives in a PDF and a platform configuration screen. The proposal in section 4 does **not** put the principal's limits in the message — intermediaries have no business knowing them. It carries the mandate reference and an assertion that scope was checked, on what basis, at what time, so that "was this inside the authority granted?" has a retrievable answer instead of an archaeology project.

**3.4 Revocation, expiry, and the payment already in flight.** A company revokes a platform's delegation mandate on a Friday afternoon after a security incident. Three payments were initiated that morning, one is queued for Monday value, and the platform — or whoever holds its credentials — attempts two more over the weekend. The same delegated initiator acted throughout; what changed is mandate status: active, then revoked, with a time from which revocation applies. Without a mandate reference in the messages, the bank cannot mechanically separate "initiated under the revoked mandate before revocation," "initiated after," and "nothing to do with that mandate" across the interbank leg, returns and reporting. Each institution improvises with account-level blocks and free-text flags. This is the failure case the industry will meet first, and it is a reference problem before it is anything else.

**3.5 Cross-border, CBPR+.** Take case 3.1 and make the supplier Vietnamese, the payment USD, routed through two intermediaries under CBPR+ usage guidelines. Every institution in the chain now has sanctions, fraud and travel-rule-adjacent reasons to ask who initiated the payment and under what authority — and the usage guidelines, rightly, restrict free text and bilateral supplementary data precisely so that the data that travels is structured and predictable. The better the community disciplines the message, the less room there is for the workaround. If the base message gains an optional, well-defined component, CBPR+ and domestic schemes can each decide by usage guideline whether to carry it, require it, or strip it. If it does not, each community that needs it will define supplementary data of its own, and the same payment will change its authorization story at every border.

**3.6 A financial institution's own delegate (pacs.009).** A smaller bank uses a vendor's liquidity agent to sweep nostro balances and initiate cover and own-account transfers inside intraday limits set by its treasury. The debtor and creditor in the pacs.009 are financial institutions; the actor that decided timing and amount is software operated by a third party under a delegation mandate from the bank. pacs.009 models instructing and instructed agents and the FI parties, and says nothing about delegation of the initiation itself. Excluding pacs.009 would leave the highest-value version of the problem to bilateral practice. The component proposed below is the same in both messages; only the parties around it change.

## 4. The message gap, and one optional component

Examples are fragments, not complete messages, and use the CBPR+ current versions (pacs.008.001.08, pacs.009.001.08) as a concrete anchor. The gap is not version-specific. Existing elements are real elements of those messages. Everything inside `<!-- PROPOSED -->` does not exist in any current schema; element names there are working names for discussion, not proposed Registration Authority abbreviations. All party names, BICs, account identifiers, references and evidence pointers in the fragments are fictitious example values (EXMP/DEMO/TEST BICs, a sequential example IBAN, and `.example` pointers); no real institution or account is identified.

### 4.1 pacs.008 today: the workaround

Case 3.1, as it can be sent now. The delegate and the mandate have no structured home, so in practice one of three things happens: nothing travels; the information is squeezed into remittance free text, where it competes with the invoice reference and breaks structured-remittance discipline; or it travels in supplementary data under a bilateral agreement the next institution in the chain may not share.

```xml
<CdtTrfTxInf>
  <PmtId>
    <InstrId>TRSY-2026-11-1842</InstrId>
    <EndToEndId>INV-88131</EndToEndId>
    <UETR>7c9e2f10-3b4a-4c1d-9e55-01a2b3c4d5e6</UETR>
  </PmtId>
  <IntrBkSttlmAmt Ccy="EUR">184250.00</IntrBkSttlmAmt>
  <ChrgBr>SHAR</ChrgBr>
  <Dbtr>
    <Nm>Beispiel Maschinenbau GmbH</Nm>
    <!-- debtor: whose money. Correct, and silent about who acted. -->
  </Dbtr>
  <DbtrAcct><Id><IBAN>DE94123456780000001234</IBAN></Id></DbtrAcct>
  <DbtrAgt><FinInstnId><BICFI>EXMPDEFFXXX</BICFI></FinInstnId></DbtrAgt>
  <CdtrAgt><FinInstnId><BICFI>DEMOFRPPXXX</BICFI></FinInstnId></CdtrAgt>
  <Cdtr><Nm>Exemple Fournisseur SAS</Nm></Cdtr>
  <RmtInf>
    <Ustrd>INV-88131 / initiated by treasury agent v4 under mandate M-2026-031</Ustrd>
    <!-- the workaround: authorization data as prose, in the invoice field,
         truncated by the first system that enforces length, invisible to rules -->
  </RmtInf>
</CdtTrfTxInf>
```

Nothing in that fragment is machine-checkable about the delegation. A receiving system cannot route on it, a fraud engine cannot score it, an auditor cannot retrieve by it, and a usage guideline that mandates structured remittance deletes it.

### 4.2 pacs.008 proposed: one optional component

The same payment, with a single optional transaction-level component. Minimum viable content is the mandate reference; everything else is there because one of the use cases above needs it, and each element should be argued on that basis or dropped.

```xml
<CdtTrfTxInf>
  <PmtId>
    <InstrId>TRSY-2026-11-1842</InstrId>
    <EndToEndId>INV-88131</EndToEndId>
    <UETR>7c9e2f10-3b4a-4c1d-9e55-01a2b3c4d5e6</UETR>
  </PmtId>
  <IntrBkSttlmAmt Ccy="EUR">184250.00</IntrBkSttlmAmt>
  <ChrgBr>SHAR</ChrgBr>
  <Dbtr><Nm>Beispiel Maschinenbau GmbH</Nm></Dbtr>
  <DbtrAcct><Id><IBAN>DE94123456780000001234</IBAN></Id></DbtrAcct>
  <DbtrAgt><FinInstnId><BICFI>EXMPDEFFXXX</BICFI></FinInstnId></DbtrAgt>
  <CdtrAgt><FinInstnId><BICFI>DEMOFRPPXXX</BICFI></FinInstnId></CdtrAgt>
  <Cdtr><Nm>Exemple Fournisseur SAS</Nm></Cdtr>
  <!-- PROPOSED: optional, 0..1 per transaction. Working names only. -->
  <DelegatedInitiation>
    <DelegatedInitiator>
      <Nm>Example Treasury Platform — payments agent</Nm>
      <Id><!-- party identification, existing PartyIdentification structure;
               how the initiator authenticates is out of scope --></Id>
      <InitiatorType>ATMT</InitiatorType>
      <!-- code list, e.g. human delegate / automated system / AI agent;
           the distinction matters to fraud and liability, the vendor does not -->
    </DelegatedInitiator>
    <MandateReference>M-2026-031</MandateReference>
    <!-- unique at least within the debtor agent; the one element
         that cannot be reconstructed downstream -->
    <AuthorizingPrincipal>
      <!-- present only when the principal is not the debtor
           (group treasury, platform, fiduciary cases) -->
    </AuthorizingPrincipal>
    <AuthorizationEvidence>
      <InitiationDateTime>2026-11-18T09:14:07+01:00</InitiationDateTime>
      <ScopeCheckBasis>WITHIN_SCOPE</ScopeCheckBasis>
      <!-- assertion, not disclosure: in scope / approved above threshold /
           scope not checked. The limits themselves never travel. -->
      <EvidencePointer>https://treasury.example/evidence/2026-11-1842</EvidencePointer>
      <!-- where the underlying record is held, under the holder's
           access control. A pointer, not the record. -->
    </AuthorizationEvidence>
    <ApprovalEvent>
      <!-- 0..n; present when a human approved this payment,
           as opposed to having approved the mandate months earlier -->
      <ApprovalDateTime>2026-11-18T08:57:31+01:00</ApprovalDateTime>
      <Approver><!-- party --></Approver>
      <Method>APP</Method><!-- code list, not free text -->
    </ApprovalEvent>
  </DelegatedInitiation>
  <!-- /PROPOSED -->
  <RmtInf><Ustrd>INV-88131</Ustrd></RmtInf>
</CdtTrfTxInf>
```

Sub-delegation (principal to platform, platform to agent) is the one structural question this fragment deliberately leaves open: either the component repeats per hop with an ordering rule, or it carries the acting initiator plus a chain reference. Real deployments already sub-delegate, so "assume one hop" is the only wrong answer; which of the other two is a design decision for evaluators.

### 4.3 pacs.009: same component, FI parties

Case 3.6. Today the message names instructing and instructed agents and the FI debtor and creditor, and the vendor's liquidity agent is nowhere. Proposed, the identical optional component sits at transaction level; nothing about it is customer-payment-specific, which is an argument for defining it once as a shared component rather than twice.

```xml
<CdtTrfTxInf>
  <PmtId>
    <InstrId>LIQ-2026-11-18-007</InstrId>
    <EndToEndId>NOSTRO-SWEEP-USD-1140</EndToEndId>
    <UETR>2f4a6b8c-1d3e-4f50-a6b7-8c9d0e1f2a3b</UETR>
  </PmtId>
  <IntrBkSttlmAmt Ccy="USD">12500000.00</IntrBkSttlmAmt>
  <InstgAgt><FinInstnId><BICFI>EXMPDEFFXXX</BICFI></FinInstnId></InstgAgt>
  <InstdAgt><FinInstnId><BICFI>TESTUS33XXX</BICFI></FinInstnId></InstdAgt>
  <Dbtr><FinInstnId><BICFI>EXMPDEFFXXX</BICFI></FinInstnId></Dbtr>
  <Cdtr><FinInstnId><BICFI>EXMPDEFFXXX</BICFI></FinInstnId></Cdtr>
  <!-- PROPOSED: identical component to 4.2 -->
  <DelegatedInitiation>
    <DelegatedInitiator>
      <Nm>Example Liquidity Services — intraday agent</Nm>
      <InitiatorType>ATMT</InitiatorType>
    </DelegatedInitiator>
    <MandateReference>TREAS-DLG-2026-004</MandateReference>
    <AuthorizationEvidence>
      <InitiationDateTime>2026-11-18T11:40:02+01:00</InitiationDateTime>
      <ScopeCheckBasis>WITHIN_SCOPE</ScopeCheckBasis>
      <EvidencePointer>https://liquidity.example/evidence/LIQ-2026-11-18-007</EvidencePointer>
    </AuthorizationEvidence>
  </DelegatedInitiation>
  <!-- /PROPOSED -->
</CdtTrfTxInf>
```

For pacs.009 COV the question doubles — delegation of the cover itself, and delegation inside the underlying customer credit transfer — and the honest answer is that the component belongs in both places by the same definition, with usage guidelines deciding what a given community carries. That, too, is easier to settle once than per message.

### 4.4 Why the existing fields do not cover this

Each of these has been suggested, in this discussion or in adjacent ones. Each fails for a specific reason, not a general one.

- **Ultimate debtor (`UltmtDbtr`).** Answers "whose money, ultimately?" The delegated initiator is precisely not the source of funds. Putting the platform in ultimate debtor would corrupt screening, reporting and every rule that reads the field for what it means. In group cases both facts exist at once — an ultimate debtor behind the debtor, and a delegate who acted — and one field cannot say both.
- **Initiating party (`InitgPty`, pain.001).** The closest existing concept, and the reason the request is about pacs. The customer-to-bank layer knows a party initiated; the interbank layer drops it, and even in pain.001 the initiating party is a party identification with no mandate, no scope assertion, no evidence, no approval event. Carrying the pain field through unchanged would be better than nothing and still not the requirement. Whatever is defined should, however, align with it, so the pain-to-pacs mapping is a continuation rather than a translation.
- **Debtor agent and the other FI agents.** Financial institutions in the chain, with BICs and clearing roles. The delegate is not in the chain, holds no settlement account, and must not be modelled as if it did. This is also why the terminology matters: call the software an "agent" unqualified and this confusion becomes permanent.
- **Regulatory reporting (`RgltryRptg`).** Built for authority-specific reporting details — type, code, information for a named authority. Delegation is not a regulatory report; it is a fact about the payment that counterparties, not only authorities, need. Parking it here would make it jurisdiction-shaped, optional in the wrong way, and invisible to the fraud and dispute processes that need it most.
- **Remittance information (`RmtInf`, structured or unstructured).** Belongs to the commercial transaction — invoice, credit note, reference the creditor reconciles by. Authorization data in remittance is the workaround shown in 4.1: prose in someone else's field, first casualty of truncation and of structured-remittance discipline, and addressed to the creditor when the parties who need it are the institutions in between.
- **Purpose (`Purp`, `CtgyPurp`).** Says why the money moves, not who decided it should or under what authority. A salary payment initiated by a human and one initiated by an agent under a capped mandate have the same purpose code and different risk.
- **Direct-debit mandate information (`MndtRltdInf`, pain.008 family).** The precedent to learn from, not the object to reuse. That mandate authorizes a creditor to collect from a debtor; this one authorizes a delegate to pay out for a principal. Opposite direction, different parties, different lifecycle, different failure cases. Identification habits and lifecycle thinking should carry over; the component should not be transplanted and quietly redefined.
- **Supplementary data (`SplmtryData`).** Always available, and the right answer for a bilateral experiment. It is the wrong answer for a requirement every community is arriving at simultaneously, because supplementary data defined five times is five dialects and a mapping industry. The request exists so that the base message offers one optional, governed home before the dialects harden.

## 5. Testing rules that schemas cannot express

A component like the one above is only half the work. The other half is that most of its interesting rules — the reference must be present when a delegate is named, an approval event must not predate the mandate, absence must not be read as human initiation — are usage rules above the schema. That is where ISO 20022 implementations actually fail. Most failures I have looked at are not schema failures: the message is valid XML, the elements are legal, and the file still dies at the first counterparty because a usage-guideline rule sits above the schema — a conditional element becomes mandatory, two legal blocks may not appear together, or the header and the body have to agree. This section describes a small rule-level test-vector method built around that problem in CBPR+, because the authorization rules will need exactly this treatment if they are ever adopted, and because the method stands on its own for rules that already exist.

### 5.1 What exists, and what has not yet been established

The first set covers ten CBPR+ usage-guideline rules. A sample package — an index of the ten rules and two fully worked examples — was sent to the PMPG secretariat on 6 December 2026. The complete ten-rule package, `cbprplus-rule-test-vectors/1.0.0+sr2025`, was frozen and submitted to the PMPG secretariat on 11 December 2026. Its controlling identifiers are immutable ZIP SHA-256 `71cace9f739aaef6f4496050c6a3001f0b935f6cd0df1d32dcd27e699a6b9088`, manifest version `1.0.0+sr2025`, and 25 cases in 28 XML documents; a clean-directory rerun matched the file fingerprints and all 25 stated target-rule outcomes. No PMPG response, adoption or citation had been recorded when this note was prepared. Delivery is not adoption, and this note does not treat it as such.

The governing rule text is SR2025. That point matters. SR2026 was deferred, and some rule numbers circulating in secondary material come from a deferred SR2026 rules sheet. The package therefore identifies rules by their SR2025 names and text, not by numbers that do not appear in the governing publication. The two rules that initially rested on secondary material — the charges-information rules and the remittance mutual-exclusion rules — were rechecked against the CBPRPlus SR2025 (Combined) Final text, including the pain.001 leg of the remittance rule. A vector set built on a deferred release would test implementers against rules nobody is obliged to follow, and would do so with great precision.

### 5.2 One rule, one traceable source

Each case starts with the rule name, the messages and scope to which it applies, and the governing text or a precise pointer to it. A test vector that cannot be traced back to a rule is only an example message; it will not survive the first disagreement between two implementers. The ten CBPR+ rules were chosen because they fail in different ways:

1. UETR mandatory and in UUID version 4 form;
2. hybrid postal address, with town and country mandatory;
3. agent identification exclusivity;
4. Business Application Header and message-body agent agreement;
5. restricted charge-bearer codes;
6. conditional charges information;
7. mutually exclusive remittance forms;
8. one transaction per message;
9. end-to-end identification, including `NOTPROVIDED`; and
10. character-set limits by field type.

That spread is deliberate. A useful vector set should test cardinality, code lists, conditional presence, mutual exclusion, cross-document agreement, identifiers and text constraints — not ten variations of the same missing element.

### 5.3 Positive and negative cases differ by the rule, not by accident

Every rule has positive and negative examples. The negative case is built as a minimal mutation of a valid case wherever the message structure allows it. If the negative example also changes the amount, parties, references and account format, a validator may reject it for the wrong reason and the test proves very little. Each case states the expected result and the rule expected to fire. The header/body rule is the clearest example of why this matters: head.001 and the pacs message can each be internally valid while disagreeing about the instructing or instructed agent. That case therefore carries two documents, because a single-message test cannot express the failure.

Applied to authorization evidence, the same discipline writes itself: a valid delegated payment; the same payment with the mandate reference removed; the same payment asserting an approval event dated before the mandate grant; the same payment with a scope-check basis of "approved above threshold" and no approval event; the same payment with the component absent entirely, whose expected result is not "human-initiated" but "not stated." None of these is a schema question. All of them are decidable the moment the rules are written down, and undecidable in free text.

### 5.4 The package checks itself, and versions do not move quietly

The package is not a folder of illustrative XML. It contains a README, a machine-readable manifest, separate XML documents, a standard-library self-checker, a changelog, SHA-256 sums and an immutable archive. The freeze gate is a clean-directory rerun: unpack the archive somewhere new, run the checker without the author's working tree, and confirm that every case produces the stated result and every file matches its fingerprint. This does not make the package a conformance suite, and it should not be described as one: conformance is a claim about a community's rules in full, made with that community's authority. What the package does make is disagreement reproducible. Two firms can establish that they are looking at the same bytes, running the same cases, and still getting different answers. That is usually where the real standards question begins.

A frozen package is immutable. Feedback produces a new version, a changelog entry and a new fingerprint; it does not rewrite the file that someone else tested last week. The December sample also stays what it was. Missing scripts, logs or handles in an early sample are not backfilled and presented as if they had been there from the start. The same applies to this note: corrections will be new versions with the change stated, not quiet edits.

### 5.5 Where else the method fits

The CBPR+ rules themselves should not be transplanted elsewhere; the method can be reused, and the rules have to come from the governing texts of the domain. Securities settlement is the obvious next case: one instruction followed through its life — sese instruction, status advice, amendment or cancellation, confirmation, semt reporting — exposes references that must survive from instruction to confirmation, party and account identification that changes shape between messages, conditional cash or securities legs, and status combinations that are schema-legal but operationally impossible. The authorization questions reappear there with higher consequences: initiator versus account owner, mandate scope across security type and market, amendment and cancellation authority distinct from creation authority, evidence surviving the lifecycle, revocation between trade and settlement. Four decisions come before any XML: governing texts and versions; one market and one transaction type first; eight to twelve rules across failure types, chosen with practitioners who see the rejects; and expected behaviour per negative case — rejection, status advice with a specified reason, repair, or "market practice does not say." The last answer is useful too. A vector set should expose silence in the rules, not hide it.

## 6. Optionality and backward compatibility

- **Optional, transaction level, 0..1** (subject to the sub-delegation decision in 4.2). A payment with no delegate — still the large majority — is byte-for-byte the message it is today. No existing element changes meaning, cardinality or type.
- **Absence must mean "not stated," not "human."** This is the one semantic rule that has to be written down at definition time. If absence is read as human initiation, every legacy system becomes a false witness, and the fraud value of the component inverts.
- **Minimum content when present:** the mandate reference. Initiator identification should in practice always accompany it, but the reference is the element downstream parties cannot reconstruct, and making the whole component unusable for a sender who can only supply the reference would repeat a familiar adoption mistake.
- **Assertion, not disclosure.** Scope limits, counterparty lists and the mandate document never travel. The message asserts a scope-check basis and points to evidence held under the holder's access control. Intermediaries learn that authority was checked, not what the principal's limits are.
- **Usage guidelines keep the steering wheel.** CBPR+, domestic schemes and market infrastructures can require the component, forbid it, restrict its code lists or strip it at a boundary, exactly as they do with other optional components. Defining it in the base message creates the option; it imposes the obligation on nobody.
- **Code lists, not free text,** for initiator type, scope-check basis and approval method — small lists, externally maintainable if evaluators prefer, so that "AI agent," "automated system" and "human delegate" do not arrive in forty spellings.
- **Reporting and returns should be able to echo it.** The reference at minimum belongs in the camt reporting and pacs.004 return conversation, or case 3.4 — separating the revoked mandate's payments from everyone else's — fails at the reporting layer after succeeding in the payment. That may be a follow-on request rather than this one; it should be a conscious sequencing decision, not a discovery.

Out of scope, deliberately: authentication of the delegated initiator; mandate grant, amendment and revocation as business processes; and the legal validity of a mandate in any jurisdiction. The message carries the claim — this initiator, under this mandate, checked this way, evidence there — in a form that can later be tested. And nothing in the component assumes the delegate is an AI.

## 7. Open questions

1. **One mandate abstraction or two?** Is the delegation mandate a sibling of the direct-debit mandate under a common abstract mandate, or a separate object that merely shares identification habits? I lean to the common abstraction, but the lifecycle differences are real.
2. **Where should scope live so that it is checkable without being disclosed?** An assertion-plus-pointer pattern seems right, but the privacy line — what an intermediary may learn about a principal's limits by inference from many payments — deserves a deliberate decision, not an accidental one.
3. **Sub-delegation structure.** Component repeated per hop with an ordering rule, or acting initiator plus chain reference? And what truncation is acceptable when a chain is longer than a community wants to carry?
4. **Evidence pointer resolution.** Who may resolve an evidence pointer, under what access control, with what retention? A pointer that dies with the vendor is a reference to nothing; retention expectations may belong in usage guidelines rather than the base message, but somebody should say so.
5. **Sequencing across surfaces.** pacs first, or pain, pacs, camt and pacs.004 in one design pass with staggered maintenance? The terminology argues for one design pass; maintenance calendars argue the other way.
6. **Who maintains the code lists?** Initiator type in particular will move as fast as the technology does. External code sets exist for exactly this reason; whether these lists belong there is a governance question with a quarterly clock attached.
7. **What would make communities require it?** Optional components die of politeness. The plausible triggers are fraud-loss allocation, a revoked-mandate incident handled badly in public, or a regulator asking for agent-initiation reporting. Naming the triggers now is cheaper than designing under deadline later.

## 8. Closing

The reference travelling end to end is the part that cannot be retrofitted later; the rest can grow. If evaluators judge the full component premature, reducing it to the mandate reference and evidence pointer alone would still close the worst of the gap, and the terminology in section 2 would still be worth settling before five communities settle it five ways. The test-vector method needs no one's permission and is already exercised on rules in force; the authorization rules, when they exist, should be born with their vectors rather than acquire them after the first dispute.

Comments, corrections and counter-examples are welcome in writing.

**Jiahui Miao**
Founder, vertciti (VERTCITY LLC)
contact@vertciti.com

### How to cite

Miao, Jiahui (2026). *Who acted, under what authority, and how would we test it? Authorization evidence and rule-level test vectors for ISO 20022 payments.* Technical note, version 1.0. Zenodo. DOI: 10.5281/zenodo.25177569

--- END PUBLICATION ---
