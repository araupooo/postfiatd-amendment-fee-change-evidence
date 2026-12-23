# Claim index — Change pseudo-transactions

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, macros
`include/xrpl/protocol/detail/`, helpers as cited.

| Claim | Citation; harness case | Status |
|---|---|---|
| Four types 100/101/102/1501, notDelegatable, uint256{} feature, noPriv (A1) | transactions.macro:1089-1150; constants_and_types | documented-only |
| Change aliases, Normal consequences, base fee zero (A1) | Change.h:27-74; generic_preclaim_zero_account_skips | documented-only |
| Amendments 0x0066 / FeeSettings 0x0073 singletons, optional fields (A1) | ledger_entries.macro:203-208,315-326; constants_and_types | documented-only |
| Field widths UINT32/UINT64/UINT256/AMOUNT/VECTOR256/OBJECT/ARRAY (A1) | sfields.macro:72,73,98,99,100,143,205,275,276,277,354,394,433 | documented-only |
| Fixed keylets amendments/fees/negativeUNL (A1) | Indexes.cpp:216-238; Indexes.h:62,91,95 | documented-only |
| Flag values universal/got/lost/change-mask (A1) | TxFlags.h:60-63,128-131; constants_and_types | verified |
| Feature defaults LendingProtocol/PF_ValidatorVoteTracking DefaultNo, XRPFees/NegativeUNL DefaultYes (A1) | features.macro:36,46,91,103 | documented-only |
| Pseudo set exactly four types, missing type not pseudo (A2) | STTx.cpp:868-878; pseudo_tx_set | verified |
| Local submission of pseudo tx rejected (A2) | STTx.cpp:840-844; local_submission_rejected_for_pseudo | verified |
| Change preflight specialization bypasses generic template (A2) | Change.cpp:42-104; Transactor.h:410-434 | documented-only |
| Zero account skips seq/prior/sign/fee/permission in preclaim (A2) | applySteps.cpp:171-234; generic_preclaim_zero_account_skips | verified |
| Apply skips seq/fee when no account SLE (A2) | Transactor.cpp:671-706; Change.cpp:196-201 | documented-only |
| Preflight happy amendment and fee (A3) | Change.cpp:42-104; preflight_happy_amendment_and_fee | verified |
| Non-zero account temBAD_SRC_ACCOUNT (A3) | Change.cpp:62-65; preflight_nonzero_account | verified |
| Non-zero or non-native fee temBAD_FEE (A3) | Change.cpp:67-73; preflight_fee_nonzero_or_nonnative | verified |
| Pubkey/signature/signers temBAD_SIGNATURE (A3) | Change.cpp:75-80; preflight_signature_material_rejected | verified |
| Sequence/PreviousTxnID temBAD_SEQUENCE (A3) | Change.cpp:82-87; preflight_sequence_and_previous_txn | verified |
| Preflight branch order account, fee, signature, sequence, gates (A3) | Change.cpp:42-104; preflight_branch_order | verified |
| Any flags allowed with LendingProtocol off (A3) | Change.cpp:46-61; preflight_flags_any_when_lending_off | verified |
| tfChangeMask enforced with LendingProtocol on (A3) | Change.cpp:53-54; TxFlags.h:130-131; preflight_change_mask_when_lending_on | verified |
| tfInnerBatchTxn always temINVALID_FLAG for pseudo (A3) | Transactor.cpp:47-52; preflight_inner_batch_always_rejected | verified |
| UNLModify/ValidatorVote feature gates temDISABLED (A3) | Change.cpp:89-101; preflight_feature_gates_unl_and_validator_vote | verified |
| NetworkID skipped when absent, checked when present (A3) | Transactor.cpp:54-79; preflight_network_id_exemption | verified |
| Open ledger temINVALID all types (A4) | Change.cpp:109-115; preclaim_open_ledger_invalid | verified |
| Amendment/UNL/ValidatorVote preclaim no field checks (A4) | Change.cpp:158-164; preclaim_non_fee_types_pass_closed | verified |
| Unknown type preclaim temUNKNOWN (A4) | Change.cpp:165-167; preclaim_unknown_type | verified |
| XRPFees on: missing Drops temMALFORMED (A4) | Change.cpp:120-128; preclaim_fee_xrpfees_on_missing_new | verified |
| XRPFees on: old field present temMALFORMED (A4) | Change.cpp:129-136; preclaim_fee_xrpfees_on_old_present | verified |
| XRPFees off: missing old temMALFORMED (A4) | Change.cpp:138-148; preclaim_fee_xrpfees_off_missing_old | verified |
| XRPFees off: Drops present temDISABLED asymmetry (A4) | Change.cpp:149-155; preclaim_fee_xrpfees_off_new_present_disabled | verified |
| Missing-required before forbidden-present (A4) | Change.cpp:117-156; preclaim_fee_missing_before_forbidden | verified |
| Enable creates Amendments object, appends, table enable (A5) | Change.cpp:288-364; amendment_enable_creates_object_and_appends | verified |
| Enable removes own majority entry, others pass through (A5) | Change.cpp:314-335,355-359; amendment_enable_removes_own_majority_entry | verified |
| Duplicate enable tefALREADY (A5) | Change.cpp:300-304; amendment_duplicate_enable_already | verified |
| Duplicate check before both-flags check (A5) | Change.cpp:300-312; amendment_duplicate_before_both_flags | verified |
| Both majority flags temINVALID_FLAG (A5) | Change.cpp:306-312; amendment_both_flags_invalid | verified |
| Got-majority appends entry with parent close time (A5) | Change.cpp:340-347; amendment_got_majority_records_close_time | verified |
| Duplicate got-majority tefALREADY (A5) | Change.cpp:322-326; amendment_got_majority_duplicate_already | verified |
| Lost-majority removes entry, empty array becomes absent (A5) | Change.cpp:337-338,373-377; amendment_lost_majority_removes_and_absent | verified |
| Lost-majority without entry tefALREADY (A5) | Change.cpp:337-338; amendment_lost_majority_not_found_already | verified |
| Unknown amendment got-majority recorded, warn only (A5) | Change.cpp:340-352; amendment_unknown_got_majority_still_recorded | verified |
| Unknown amendment enable blocked but tesSUCCESS (A5) | Change.cpp:355-381; amendment_unknown_enable_blocked_but_success | verified |
| isSupported/enable semantics for unknown amendments (A5) | AmendmentTable.cpp:762-796 | documented-only |
| fixTrustLinesToSelf cleanup before table enable (A5,A8) | Change.cpp:203-283,360-364; amendment_trustline_fix_special_case | verified |
| Fee XRPFees on: copy Drops, remove old fields (A6) | Change.cpp:397-408; fee_apply_xrpfees_on_copies_removes_old | verified |
| Fee XRPFees off: copy old, stale Drops kept (A6) | Change.cpp:410-415; fee_apply_xrpfees_off_keeps_stale_drops | verified |
| No fee bounds: zero and huge copied verbatim (A6) | Change.cpp:384-422; fee_apply_no_bounds_zero_and_huge | verified |
| FeeSettings created when absent (A6) | Change.cpp:387-394; fee_apply_creates_object_when_absent | verified |
| Fee-vote generation bounds are outside Change (A6) | FeeVoteImpl.cpp:76-78,143-152 | documented-only |
| doApply dispatch, unknown tefFAILURE (A7) | Change.cpp:170-194; doapply_dispatch_and_unknown | verified |
| UNLModify/ValidatorVote internals (A7) | Change.cpp:424-549,551-750 | documented-only |
| Exact TER values (A10) | TER.h:87,92,104,105,106,110,111,114,124,166,167,244,287; exact_result_codes | verified |
