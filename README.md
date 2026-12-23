# Postfiatd Change pseudo-transaction evidence pack

Change pseudo-transaction rules at a pinned commit:
EnableAmendment and SetFee preflight, preclaim and apply,
amendment enable / got-majority / lost-majority handling,
fee-schedule generation switch, Amendments and FeeSettings
ledger entries and keylets, feature and vote interaction,
generic transactor order for pseudo-transactions,
signature and fee exemptions, exact result codes and
branch order, and negative cases including unknown
amendments, duplicate enable, out-of-bounds fee values,
missing fields, and non-pseudo submission paths.
Evidence: `evidence/2026-12-24-change/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, transcript archived in repo; the genuine
clean-clone check runs in CI at the final commit). CI:
harness, upstream pin, manifest, tamper detection, clean
clone; separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and hosted CI run
evidence for the final commit.
