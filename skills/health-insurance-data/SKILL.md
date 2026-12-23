---
name: health-insurance-data
description: Working knowledge for health-benefits data from carriers, TPAs and PBMs - X12 834 eligibility, 837 medical and dental claims, 835 remittance, NCPDP pharmacy claims and carriers' own flat-file extracts. Covers envelopes and delimiters, the fields that drive logic, adjustments and reversals, a canonical benefits model, control-total reconciliation, lineage keys, synthetic fixtures, de-identification and code-set licensing. Use when designing, building, specifying or reviewing a parser, mapping, canonical model, reconciliation or data contract for this kind of data.
---

# Health insurance data

Our own wording, from public knowledge of the HIPAA X12 005010 transactions,
NCPDP pharmacy data and common carrier practice. No implementation guide text
is copied. Where this skill differs from `team/GOVERNANCE.md`,
`team/DECISIONS.md`, CLAUDE.md or team/TEAM.md, those win.

**The carrier's companion guide beats this skill.** Every carrier, TPA and PBM
bends the standards (which qualifiers they send, full or change files, how they
end coverage). Treat everything below as the usual case and confirm it against
the guide for that source before a parser depends on it. Record each source's
quirks in `team/DATA.md` under "Data sources and quirks".

## Which feed is which

| Feed | Standard | What it holds | Who usually sends it |
|---|---|---|---|
| Eligibility / enrollment | X12 834 (005010X220A1) | Members, dependants, coverage lines and dates | Employer or broker → carrier; some carriers send it back as an audit file |
| Medical claims | X12 837P / 837I (X222, X223) | Professional and institutional claims as billed | Provider → payer. Brokers and employers more often get a carrier's own **claims extract** (flat file) with paid amounts added |
| Dental claims | X12 837D (X224) or extract | Dental claims with tooth and surface | Provider → dental carrier; extract to the group |
| Payment / remittance | X12 835 (X221A1) | What was paid, adjusted and why | Payer → provider |
| Pharmacy claims | NCPDP Telecommunication D.0 (real time); NCPDP Post Adjudication standard or a PBM's own layout (reporting files) | Fills, NDC, quantities, costs, reversals | PBM → plan sponsor or broker |
| Eligibility check / claim status | X12 270/271, 276/277 | One-off questions and answers | Real-time; rarely a batch feed |

Ask which one a source really sends before designing: "837 claims" from a
carrier often turns out to be a proprietary extract.

## X12 basics that break parsers

- **Read the delimiters from the ISA segment; never hard-code them.** ISA is
  fixed width (106 characters): the element separator is the character after
  `ISA`, ISA11 is the repetition separator, ISA16 the component separator, and
  the character after ISA16 ends each segment. Files may or may not have line
  breaks after segments.
- **Envelopes nest and carry their own totals.** ISA/IEA (interchange) → GS/GE
  (functional group) → ST/SE (transaction set). IEA01 counts the groups, GE01
  counts the transaction sets, SE01 counts the segments from ST to SE inclusive.
  The control numbers must match: ISA13 = IEA02, GS06 = GE02, ST02 = SE02.
- **Loops are positional.** A segment's meaning depends on the loop it sits in
  (an NM1 in one loop is the member, in another the provider). Parse into a
  loop tree first, then map.
- **Qualifiers choose meaning.** `DTP*348` and `DTP*349` are benefit begin and
  end in an 834 coverage loop; `REF*0F` is the subscriber number; `NM108` says
  what kind of id `NM109` holds (some older feeds still put an SSN there).
- **Acknowledgements:** TA1 answers the interchange, 999 the functional group.
  Store them; they prove what a partner received.

## 834 eligibility

- **Member loop (2000):** `INS01` Y = subscriber, N = dependant; `INS02`
  relationship (18 self, 01 spouse, 19 child, others per guide); `INS03`
  maintenance type (021 add, 001 change, 024 cancel or terminate, 025
  reinstate, 030 audit or compare); `INS05` benefit status (active, COBRA and
  so on).
- **Coverage loop (2300, `HD`):** `HD03` insurance line (HLT medical, DEN
  dental, VIS vision, PDG prescription drug and others), `HD05` coverage level
  (employee only, employee plus spouse, family…), with `DTP*348` / `DTP*349`.
- **Header totals:** many carriers send `QTY` segments in the header with the
  total, employee and dependant counts. Reconcile against them when present.
- **Full file or change file.** A full (audit) file lists everyone covered, so a
  termination can be a member who is simply absent. A change file lists only
  changes. Decide per source, record it in its data contract, and never treat a
  full file as a change file (that deletes nobody) or the reverse (that ends
  everyone not listed).
- **Coverage is a set of dated spans.** Store spans (member, coverage line,
  plan, tier, start, end), not a current flag. Settle per source whether the end
  date is the last covered day (usual) and how "open" is written (missing,
  `99991231`), then normalize to one rule in the canonical model.
- **Retro changes are normal.** An add or a termination can be dated in the
  past; keep every version of a span with the file it came from, so the state
  on any past date can be rebuilt.

## 837 medical and dental claims

- **Header and lines.** Claim loop 2300 `CLM`: `CLM01` patient control
  number, `CLM02` total charge, `CLM05` place or type of service with the
  **claim frequency code** in `CLM05-3` (1 original, 7 replaces an earlier claim,
  8 voids it). `HI` holds ICD-10-CM diagnoses. Service lines (loop 2400) use
  `SV1` (professional: procedure and units), `SV2` (institutional: revenue
  code) or `SV3` (dental: CDT code), each with its own service date.
- **Dental:** `TOO` gives the tooth (US Universal numbering: 1–32 permanent,
  A–T primary; other countries use ISO 3950) and surfaces (M, O, D, B or F, L,
  I). Some procedures use an area of the oral cavity instead of a tooth.
- **Billed is not paid.** An 837 carries charges. Allowed, paid, deductible,
  copay, coinsurance and member responsibility come from the 835 or the
  carrier's extract. Keep each amount in its own field.

## Carrier claims extracts (flat files)

- Every layout is the carrier's own. Each gets a data contract: fields,
  positions or columns, types, keys, trailer, and what each amount means.
- **Versions:** a claim can arrive several times (original, adjustments,
  reversals). Keep every version and its source file; derive the current state
  by the carrier's claim id plus its adjustment or version sequence. Never
  overwrite in place.
- **Paid date versus incurred date:** reports by service date keep changing for
  months as late claims arrive (run-out). Store both dates and say which one a
  report uses.

## 835 remittance

- `CLP` per claim: `CLP02` status (1, 2, 3 processed as primary, secondary,
  tertiary; 4 denied; 22 reversal of an earlier payment), `CLP03` charge,
  `CLP04` paid. `CAS` adjustments carry a group code (CO contractual, PR
  patient responsibility, OA other, PI payer initiated, CR correction or
  reversal) and a reason code.
- **It balances.** Per claim, charge minus adjustments equals paid. Per check,
  the sum of claim payments less provider-level adjustments (`PLB`) equals the
  total in `BPR02`. A file that doesn't balance is quarantined.

## Pharmacy (NCPDP and PBM files)

- Fields that drive logic: BIN, PCN and group (which plan), cardholder id and
  person code (which member), date of service, prescription number and fill
  number (0 = new), pharmacy id (NPI or NCPDP id), NDC, quantity dispensed,
  days supply, DAW code, ingredient cost, dispensing fee, patient pay and plan
  paid.
- **NDC is 11 digits in the 5-4-2 shape.** Ten-digit NDCs come as 4-4-2, 5-3-2
  or 5-4-1; pad the short part with a leading zero. Store the normalized 11
  digits and keep the original as sent.
- **Reversals:** a reversal (transaction B2, or a negative or "reversed" row in
  a reporting file) cancels an earlier paid claim; match on pharmacy,
  prescription number, fill number and date of service. Net them, never drop
  them, and keep both rows for lineage.
- Quantities are decimals in metric units; money is decimal. Never floats.

## A canonical benefits model (starting point for the tech lead's ADR)

- **Carrier**, **Plan** (product, coverage line), **Group** (employer or
  sponsor), **Person** (one key across sources, from an identity-resolution
  step the data-scientist specifies), **Member** (a person's enrolment under a
  group and subscriber, with relationship).
- **CoverageSpan:** member, plan, coverage line, tier, start, end, source file
  and line.
- **Claim** and **ClaimLine** (medical and dental, with tooth and surface on
  dental lines), **PharmacyClaim**, **Provider** (NPI), **Payment** and
  **Adjustment** (from 835 or extract).
- Every row carries its **lineage keys**: source file checksum, interchange
  control number (or the extract's file id), transaction or record number, and
  the parser or mapping version that produced it.
- Money in decimal (or integer cents), dates as dates without time zones,
  codes as strings (leading zeros matter: NDCs, ZIP codes, revenue codes).

## Control-total reconciliation, step by step

1. **File:** checksum recorded; the same file (checksum or ISA13 already seen
   from that sender) is not loaded twice.
2. **Envelope:** the X12 counts and control numbers above match. Extracts:
   trailer record count and amount sums match the rows read.
3. **Business totals:** 834 header `QTY` counts; 837 claim charge equals the sum
   of its line charges; 835 balancing; extract amount sums; PBM file totals
   against the PBM invoice when the owner provides it.
4. **Cross-feed checks (warnings unless the contract says block):** claims for
   a member with no coverage on the service date; pharmacy claims for a member
   without drug coverage; duplicates across files.
5. **Outcome:** counts in, counts loaded, counts quarantined with reason codes,
   written to the lineage store. A mismatch quarantines the batch; nothing loads
   in part.

## Synthetic fixtures

- Never use real member files, even "just for a test". Build fixtures from a
  seeded generator (the team's own, or Synthea for synthetic people and
  encounters) and write the X12 or extract layer on top.
- Use identifiers that cannot be real (an obviously fake prefix, names from a
  fixed fake list, a reserved ZIP range) and keep each fixture small enough to
  check by hand.
- Each source gets fixtures for: a clean file, every reconciliation failure,
  each maintenance or frequency code it sends, a reversal, a retro change and
  an empty file.

## Privacy and licensing

- Names, addresses, birth dates, member ids, SSNs, claim numbers and service
  dates are personal data; diagnoses, procedures and drugs are sensitive.
  Classify them in `team/GOVERNANCE.md` before code reads them.
- HIPAA's minimum-necessary rule: each use gets only the fields it needs.
  De-identification follows the owner's standard (Safe Harbor removes 18 kinds
  of identifier, cuts dates to the year and ZIP codes to three digits, with
  exceptions; expert determination is the alternative).
- **Code sets:** ICD-10-CM, HCPCS Level II and the FDA's NDC directory are
  public. CPT (AMA) and CDT (ADA) are licensed: don't commit their code tables
  or descriptions unless the owner confirms a licence. X12 implementation
  guides are copyrighted and carriers' companion guides may be confidential:
  link or summarize them in your own words, never paste them into the repo.
