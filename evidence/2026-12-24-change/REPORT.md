# Postfiatd Change pseudo-transaction evidence pack

Pinned postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`. All citations
are file:line in that pinned tree, verified by reading the
local checkout. Labels: [FAKTA] = directly in cited source;
[ESTIMASI] = modelled number, never a measurement;
[ANALISIS] = interpretation. Harness cases are named in
INDEX.md; the harness is a synthetic offline model and does
not execute postfiatd code.

Path shorthand: transactors `src/xrpld/app/tx/detail/`,
protocol `include/xrpl/protocol/`, macros
`include/xrpl/protocol/detail/`.

## A1. Types, fields, ledger entries, keylets

[FAKTA] One transactor class `Change` serves four
pseudo-transaction types, aliased `EnableAmendment`,
`SetFee`, `UNLModify`, `ValidatorVote`
(Change.h:27-74, aliases :67-70). Consequences factory is
`Normal` (Change.h:30), not Blocker. `calculateBaseFee`
unconditionally returns `XRPAmount{0}` (Change.h:38-42).

[FAKTA] Transaction formats (transactions.macro):
`ttAMENDMENT` 100, notDelegatable, `uint256{}` feature,
noPriv, `sfLedgerSequence` + `sfAmendment` required
(:1089-1097); `ttFEE` 101, same delegation/feature/priv,
all seven fee fields optional in the format
(`sfLedgerSequence`, `sfBaseFee`, `sfReferenceFeeUnits`,
`sfReserveBase`, `sfReserveIncrement`, `sfBaseFeeDrops`,
`sfReserveBaseDrops`, `sfReserveIncrementDrops`)
(:1101-1117); `ttUNL_MODIFY` 102 (:1122-1131);
`ttVALIDATOR_VOTE` 1501 (:1138-1150). The `uint256{}`
feature field means no amendment gates the type itself in
the generic preflight feature lookup.

[FAKTA] Field widths (sfields.macro): `sfLedgerSequence`
UINT32 :72, `sfCloseTime` UINT32 :73,
`sfReferenceFeeUnits` UINT32 :98, `sfReserveBase` UINT32
:99, `sfReserveIncrement` UINT32 :100, `sfBaseFee` UINT64
:143, `sfAmendment` UINT256 :205, `sfBaseFeeDrops` AMOUNT
:275, `sfReserveBaseDrops` AMOUNT :276,
`sfReserveIncrementDrops` AMOUNT :277, `sfAmendments`
VECTOR256 :354, `sfMajority` OBJECT :394, `sfMajorities`
ARRAY :433.

[FAKTA] Ledger entries (ledger_entries.macro):
`ltAMENDMENTS` 0x0066 singleton, `sfAmendments` /
`sfMajorities` / `sfPreviousTxnID` /
`sfPreviousTxnLgrSeq` all optional (:203-208);
`ltFEE_SETTINGS` 0x0073 singleton, all seven fee fields
plus previous-txn fields optional (:315-326);
`ltNEGATIVE_UNL` 0x004e (:96-102);
`ltVALIDATOR_VOTE_STATS` 0x008A (:521-527).

[FAKTA] Keylets are fixed singletons for amendments/fees:
`keylet::amendments()` = {ltAMENDMENTS,
indexHash(AMENDMENTS)}, `keylet::fees()` = {ltFEE_SETTINGS,
indexHash(FEE_SETTINGS)}, `keylet::negativeUNL()` likewise
(src/libxrpl/protocol/Indexes.cpp:216-238; declarations
Indexes.h:62,91,95). No account component: exactly one
Amendments object and one FeeSettings object can exist at
those keys.

[FAKTA] Flags (TxFlags.h): `tfFullyCanonicalSig`
0x80000000 :60, `tfInnerBatchTxn` 0x40000000 :61,
`tfUniversal` = both :62, `tfGotMajority` 0x00010000 :128,
`tfLostMajority` 0x00020000 :129, `tfChangeMask` =
~(tfUniversal | tfGotMajority | tfLostMajority) :130-131.

[FAKTA] Feature defaults (features.macro):
LendingProtocol Supported::yes DefaultNo :36,
PF_ValidatorVoteTracking DefaultNo :46, XRPFees
DefaultYes :91, NegativeUNL DefaultYes :103. VoteBehavior
is the validator voting default, not enablement state.

## A2. What "pseudo" means: submission, signature, fee

[FAKTA] `isPseudoTx` is exactly {ttAMENDMENT, ttFEE,
ttUNL_MODIFY, ttVALIDATOR_VOTE}; a missing transaction
type is not pseudo (src/libxrpl/protocol/STTx.cpp:868-878).
`passesLocalChecks` rejects every pseudo-transaction with
"Cannot submit pseudo transactions" (:840-844): there is
no ordinary account submission path for these types; they
are system-generated and injected by consensus/validation
machinery, not signed by an account.

[FAKTA] Change has its own `invokePreflight<Change>`
specialization (Change.cpp:42-104), which replaces the
generic template (Transactor.h:410-434). Consequences:
the generic feature gate, `checkExtraFeatures`,
`preflight1`, `T::preflight`, `preflight2`, and
`preflightSigValidated` are all bypassed for Change; only
`preflight0` plus the Change-specific checks run.

[FAKTA] Generic preclaim (applySteps.cpp:171-234) runs
checkSeqProxy, checkPriorTxAndLastLedger, checkSign,
checkFee, checkPermission only when `sfAccount` is
non-zero (:193-221); for the zero account it calls
`T::preclaim` directly. So sequence, prior-tx, signature,
fee-balance and permission checks are structurally
skipped for a well-formed Change transaction, on top of
preflight requiring empty signature material (A3) and
base fee zero (Change.h:38-42). This is the signature/fee
exemption, and it is keyed on the zero account, not on
the transaction type alone: a Change transaction naming a
real account fails preflight first (temBAD_SRC_ACCOUNT),
so it never reaches the generic checks as a pseudo-tx.

[FAKTA] `Transactor::apply()` (Transactor.cpp:671-706)
calls `preCompute()` (Change asserts account is zero,
Change.cpp:196-201), peeks the account SLE, and only if
one exists consumes sequence proxy, pays fee, and updates
`sfAccountTxnID`; otherwise it goes straight to
`doApply()`. With the zero account there is normally no
SLE, so no sequence is consumed and no fee is paid in
apply either.

[ANALISIS] The trust boundary is therefore not a
signature at all: it is that pseudo-transactions cannot
be submitted locally (STTx.cpp:840-844) and are only
constructed inside the server when a flag ledger /
validation round produces them. Anything that could
inject a Change transaction into a ledger proposal would
bypass every account-level check by design.

## A3. Preflight: exact branch order

[FAKTA] `invokePreflight<Change>` (Change.cpp:42-104):

1. `preflight0(ctx, mask)` where mask is `tfChangeMask`
   if LendingProtocol is enabled, else 0 = "allow any
   flags" (:50-61). The comment states the mask check is
   gated on LendingProtocol only because that feature
   introduced the parameter.
2. `sfAccount` must be zero, else temBAD_SRC_ACCOUNT
   (:63-68).
3. `sfFee` must be native and exactly zero, else
   temBAD_FEE (:70-76). A zero non-native fee also fails:
   the native check is first in the `||`.
4. Signing pubkey empty, signature empty, and no
   `sfSigners` field, else temBAD_SIGNATURE (:78-83).
5. `sfSequence` must be 0 and `sfPreviousTxnID` absent,
   else temBAD_SEQUENCE (:85-90).
6. ttUNL_MODIFY with NegativeUNL disabled: temDISABLED
   (:91-94). ttVALIDATOR_VOTE with
   PF_ValidatorVoteTracking disabled: temDISABLED
   (:98-101). No equivalent gate exists for ttAMENDMENT
   or ttFEE.
7. tesSUCCESS (:103).

[FAKTA] Inside `preflight0` (Transactor.cpp:44-96):
pseudo-transaction with `tfInnerBatchTxn` is
temINVALID_FLAG unconditionally (:47-52), even when
LendingProtocol is off and the flag mask is 0. NetworkID:
pseudo-transactions without `sfNetworkID` skip the check
entirely (:54); if the field is present, the ordinary
node-network-id rules apply (legacy node id <= 1024
rejects a present field; larger node id requires an exact
match). Zero transaction id is temINVALID. Finally
`flags & flagMask` is temINVALID_FLAG.

[ANALISIS] Two flag regimes follow. With LendingProtocol
off, preflight accepts arbitrary flag bits on a Change
transaction (except tfInnerBatchTxn); applyAmendment
then interprets only tfGotMajority/tfLostMajority and
ignores the rest. With LendingProtocol on, only
tfUniversal (minus inner-batch, already rejected),
tfGotMajority and tfLostMajority survive preflight.

## A4. Preclaim: open ledger and fee-field shape

[FAKTA] `Change::preclaim` (Change.cpp:106-168). First,
any Change transaction against an open ledger is
temINVALID (:110-115), for every type. Then by type:

- ttFEE with XRPFees enabled: all three Drops fields
  required, any of the four old fields forbidden; both
  violations are temMALFORMED (:120-136).
- ttFEE with XRPFees disabled: all four old fields
  required (missing = temMALFORMED), any Drops field
  present is temDISABLED, not temMALFORMED (:138-156).
  [ANALISIS] The asymmetry is deliberate-looking: the
  new fields are "disabled" before the feature, the old
  fields are merely "malformed" after it.
- In both branches the missing-required check runs
  before the forbidden-present check, so a transaction
  with only the wrong generation's fields reports the
  missing side first.
- ttAMENDMENT, ttUNL_MODIFY, ttVALIDATOR_VOTE:
  tesSUCCESS with no field checks at all in preclaim
  (:158-164). In particular preclaim does not verify
  `sfAmendment` presence/value, `sfLedgerSequence`
  against the ledger, or any UNLModify/ValidatorVote
  field shape; format-level required fields come from
  transactions.macro, and semantic checks live in
  doApply.
- Any other type: temUNKNOWN (:165-168), an internal
  code that should never be returned (TER.h:124).

[FAKTA] No fee value bounds exist in preclaim: zero,
one-drop, or astronomically large Drops amounts all pass
shape checks. Bounds, if any, are a property of how
validators vote (FeeVote), not of Change validation (A7).

## A5. applyAmendment: enable / got-majority / lost-majority

[FAKTA] `Change::applyAmendment` (Change.cpp:285-382),
exact order:

1. Read `sfAmendment` (uint256) (:288). Peek
   `keylet::amendments()`; if absent, create and insert
   the Amendments object immediately (:290-298) — before
   any validation below.
2. If the amendment is already in `sfAmendments`:
   tefALREADY (:300-304). This duplicate check runs
   before the both-flags check, so an already-enabled
   amendment with both majority flags returns tefALREADY,
   not temINVALID_FLAG.
3. Decode tfGotMajority / tfLostMajority (:306-309);
   both set: temINVALID_FLAG (:311-312).
4. Scan `sfMajorities`: entries for other amendments
   pass through in order into the new array; an entry
   for this amendment sets `found`, and if gotMajority
   is also set returns tefALREADY immediately (:314-335)
   (duplicate majority announcement).
5. lostMajority with no existing majority entry:
   tefALREADY (:337-338).
6. gotMajority: append a new majority entry
   {sfAmendment, sfCloseTime = parent ledger close time}
   after the pass-through entries (:340-347). The
   amendment is not enabled. If the amendment is not
   supported by this server, only a warning is logged;
   the majority is still recorded (:349-352).
7. Neither flag (enable): append the amendment to
   `sfAmendments` and write the vector back (:355-359);
   if it is fixTrustLinesToSelf, run the one-off
   trust-line cleanup (:361-362, A8); call
   `AmendmentTable::enable(amendment)` (:364); if the
   amendment is unsupported, log an error and call
   `setAmendmentBlocked()` (:366-371) — but still return
   tesSUCCESS at the end. Enabling also removes any
   majority entry for the amendment, because only
   pass-through entries were kept in step 4.
8. lostMajority (found): no enable, no new entry; the
   net effect is removal of the majority entry.
9. Write `sfMajorities`: absent if the new array is
   empty, else the array (:373-377); `view().update()`
   the object; return tesSUCCESS (:379-381).

[FAKTA] Unknown amendment handling: there is no
allowlist check anywhere in applyAmendment. An amendment
hash this server has never heard of can gain a majority
(recorded, warning only) and can be enabled (appended to
the ledger list, `enable()` called, server marks itself
amendment-blocked). `AmendmentTable::isSupported` is
`s && s->supported` over known features
(src/xrpld/app/misc/detail/AmendmentTable.cpp:791-796);
`enable()` sets enabled=true even when unsupported
(:762-774). The ledger state and the local table both
record the unknown amendment; "blocked" is a local
operational state, not a rejection.

[ANALISIS] This is the intended amendment mechanism, not
a bug: the ledger is the source of truth, and a server
that does not support an enabled amendment must stop
rather than fork. But it means the safety property rests
entirely on pseudo-transaction injection control (A2):
whoever can inject an EnableAmendment can enable
anything, including garbage, and every honest server
will record it and block itself.

[FAKTA] Majority timing: `sfCloseTime` is the parent
ledger's close time, not the current ledger's
(:345-347). The two-week majority-duration rule is not
enforced in Change at all; it is evaluated by the
amendment voting machinery that decides to inject the
enable transaction (AmendmentTable majorityTime_,
detail/AmendmentTable.cpp:422-423). Change trusts the
injected transaction.

## A6. applyFee: verbatim copy, generation switch

[FAKTA] `Change::applyFee` (Change.cpp:384-422): peek
`keylet::fees()`, create+insert FeeSettings if absent
(:387-394). With XRPFees enabled, copy the three Drops
fields from the transaction and remove all four old
fields from the object (:397-408). With XRPFees
disabled, copy the four old fields (:410-415) — and do
not remove any Drops fields that might already be on
the object. [ANALISIS] That asymmetry leaves stale Drops
values readable on the singleton in the disabled branch
if they were ever written; readers keyed on the feature
flag would ignore them, but the object itself is not
cleaned. Then `view().update()`, log "Fees have been
changed", tesSUCCESS (:418-421). applyFee cannot fail:
there is no error return in the function.

[FAKTA] Values are copied verbatim with no bounds,
monotonicity, or sanity check in Change: zero base fee,
zero reserves, or a reserve larger than the total supply
would all be written if injected. Preclaim (A4) checks
only field presence/generation. The fee-voting layer
that generates SetFee transactions votes between current
and target values (src/xrpld/app/misc/FeeVoteImpl.cpp:
76-78, 143-152), so honest injection produces bounded
steps; Change itself enforces none of that.

## A7. Dispatch, UNLModify, ValidatorVote (context)

[FAKTA] `doApply` switches on type to applyAmendment /
applyFee / applyUNLModify / applyValidatorVote; default
is UNREACHABLE + tefFAILURE (Change.cpp:170-194).
applyUNLModify (:424-549) is the strictest of the four:
flag-ledger only, field shape, ledger-sequence equality,
validator key type, and negative-UNL state conflicts all
return tefFAILURE. applyValidatorVote (:551-750)
re-checks PF_ValidatorVoteTracking (temDISABLED),
creates/updates ValidatorVoteStats (tecDIR_FULL if the
owner directory insert fails), and optionally maintains
exclusion lists. These two are documented for dispatch
completeness; the amendment/fee scope above is the
assessed surface.

## A8. fixTrustLinesToSelf activation cleanup

[FAKTA] Enabling fixTrustLinesToSelf runs
`activateTrustLinesToSelfFix` (Change.cpp:203-283)
before `AmendmentTable::enable`: it removes two hardcoded
trust-line ids in a Sandbox, checking type, equal
low/high limits, directory removal, and owner-count
adjustment; the sandbox is applied only if both removals
succeed (a missing or non-matching line counts as
success/skip). [ANALISIS] Hardcoded ledger-object ids in
an activation path are a one-network, one-time migration;
on any other network the ids are absent and the cleanup
is a no-op by the skip branches.

## A9. Negative-case summary

[FAKTA] Unknown amendment: recorded/enabled, not
rejected (A5). Duplicate enable: tefALREADY, checked
before flag validity. Duplicate got-majority: tefALREADY.
Lost-majority without majority: tefALREADY. Both flags:
temINVALID_FLAG (unless already enabled: tefALREADY
first). Fee out of bounds: no such check exists; zero
and huge values pass. Missing fee fields:
temMALFORMED; wrong-generation fields: temMALFORMED
(XRPFees on) vs temDISABLED (XRPFees off). Missing
amendment field: format-required only; preclaim does not
check. Non-zero account: temBAD_SRC_ACCOUNT. Any
signature material: temBAD_SIGNATURE. Non-zero or
non-native fee: temBAD_FEE. Non-zero sequence or
PreviousTxnID: temBAD_SEQUENCE. Open ledger: temINVALID.
Local submission of any pseudo type: rejected in
passesLocalChecks before any of the above.

## A10. Exact result codes

[FAKTA] TER.h: temMALFORMED -299 (:87), temBAD_FEE -295,
temBAD_SEQUENCE -283, temBAD_SIGNATURE -282,
temBAD_SRC_ACCOUNT -281, temINVALID -277,
temINVALID_FLAG -276, temDISABLED -273, temUNKNOWN -264
(:92-124 sequential), tefFAILURE -199 (:166), tefALREADY
-198 (:167), tesSUCCESS 0 (:244), tecDIR_FULL 121
(:287). Harness case exact_result_codes pins these.

## What this does not prove

- The harness is a synthetic model of the cited branches;
  it does not compile or execute postfiatd, and does not
  prove the pinned tree builds or that consensus injects
  these transactions correctly.
- Injection paths (flag-ledger amendment/fee voting,
  validation handling) are cited only where Change
  depends on them; their correctness is out of scope.
- Majority duration, fee-vote target selection, and
  amendment-blocked operational behaviour are described
  from the cited lines, not exercised.
- UNLModify and ValidatorVote internals are
  documented-only beyond dispatch and gates.
- Line citations are for the pinned commit only; other
  commits may differ.
