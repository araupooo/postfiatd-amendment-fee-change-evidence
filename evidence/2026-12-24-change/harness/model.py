#!/usr/bin/env python3
"""Offline postfiatd Change pseudo-transaction model.

Pinned postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55.
Types ttAMENDMENT 100 / ttFEE 101 / ttUNL_MODIFY 102 /
ttVALIDATOR_VOTE 1501, all Delegation::notDelegatable,
uint256{} feature field, noPriv
(include/xrpl/protocol/detail/transactions.macro:1089-1150).
Transactor src/xrpld/app/tx/detail/Change.cpp (752 lines):
invokePreflight<Change> :42-104, preclaim :106-168,
doApply :170-194, preCompute :196-201,
activateTrustLinesToSelfFix :203-283, applyAmendment
:285-382, applyFee :384-422, applyUNLModify :424-549,
applyValidatorVote :551-750. Change.h:27-74 (Normal
consequences :30, calculateBaseFee zero :38-42, aliases
:67-70). Generic: preflight0 Transactor.cpp:44-96;
invokePreflight<T> Transactor.h:410-434 (bypassed by the
Change specialization); preclaim order and zero-account
skip applySteps.cpp:171-234; apply() Transactor.cpp:671-706.
Pseudo set and local-submission rejection
src/libxrpl/protocol/STTx.cpp:830-878. Flags
include/xrpl/protocol/TxFlags.h:60-63,128-131. Keylets
src/libxrpl/protocol/Indexes.cpp:216-238. Synthetic model:
does not execute postfiatd code.
"""
import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TF_FULLY_CANONICAL = 0x80000000   # TxFlags.h:60
TF_INNER_BATCH = 0x40000000       # TxFlags.h:61
TF_UNIVERSAL = TF_FULLY_CANONICAL | TF_INNER_BATCH  # :62
TF_GOT_MAJORITY = 0x00010000      # TxFlags.h:128
TF_LOST_MAJORITY = 0x00020000     # TxFlags.h:129
TF_CHANGE_MASK = ~(TF_UNIVERSAL | TF_GOT_MAJORITY
                   | TF_LOST_MAJORITY) & 0xFFFFFFFF  # :130-131
TX_TYPES = {"ttAMENDMENT": 100, "ttFEE": 101,
            "ttUNL_MODIFY": 102, "ttVALIDATOR_VOTE": 1501}
PSEUDO = frozenset(TX_TYPES)      # STTx.cpp:877
LEDGER_TYPES = {"ltNEGATIVE_UNL": 0x004E,   # ledger_entries.macro:96
                "ltAMENDMENTS": 0x0066,     # :203
                "ltFEE_SETTINGS": 0x0073,   # :315
                "ltVALIDATOR_VOTE_STATS": 0x008A}  # :521
# TER.h:87-124 tem range from temMALFORMED=-299; :166-167
# tefFAILURE=-199, tefALREADY next; :244 tesSUCCESS=0;
# :287 tecDIR_FULL=121.
CODES = {"temMALFORMED": -299, "temBAD_FEE": -295,
         "temBAD_SEQUENCE": -283, "temBAD_SIGNATURE": -282,
         "temBAD_SRC_ACCOUNT": -281, "temINVALID": -277,
         "temINVALID_FLAG": -276, "temDISABLED": -273,
         "temUNKNOWN": -264, "tefFAILURE": -199,
         "tefALREADY": -198, "tesSUCCESS": 0,
         "tecDIR_FULL": 121}
OLD_FEE_FIELDS = ("sfBaseFee", "sfReferenceFeeUnits",
                  "sfReserveBase", "sfReserveIncrement")
NEW_FEE_FIELDS = ("sfBaseFeeDrops", "sfReserveBaseDrops",
                  "sfReserveIncrementDrops")
CONSTANTS = {"pin": PIN, "tx_types": TX_TYPES,
             "ledger_types": LEDGER_TYPES, "codes": CODES,
             "tf_universal": TF_UNIVERSAL,
             "tf_got_majority": TF_GOT_MAJORITY,
             "tf_lost_majority": TF_LOST_MAJORITY,
             "tf_change_mask": TF_CHANGE_MASK,
             "old_fee_fields": list(OLD_FEE_FIELDS),
             "new_fee_fields": list(NEW_FEE_FIELDS)}
EXPECTED_CONSTANTS_SHA256 = (
    "9b240cfabc981b7ae5942c952d59086147c5d38f61f6e488b0037239a6485935")

CASES = []


def case(name, expected, actual):
    CASES.append({"actual": actual, "case": name,
                  "expected": expected,
                  "pass": expected == actual})


def is_pseudo(tx_type):
    """STTx.cpp:868-878: missing type is not pseudo."""
    return tx_type in PSEUDO if tx_type else False


def passes_local_checks(tx_type):
    """STTx.cpp:840-844: pseudo txs cannot be submitted."""
    return not is_pseudo(tx_type)


def preflight0(tx_type, flags, lending, network_id=None,
               node_network_id=0, tx_id_zero=False):
    """Transactor.cpp:45-97 as invoked from Change.cpp:53-54.

    flagMask is tfChangeMask only when LendingProtocol is
    enabled, else 0 (allow any flags). Pseudo txs without
    sfNetworkID skip the network-id check entirely.
    """
    if is_pseudo(tx_type) and flags & TF_INNER_BATCH:
        return "temINVALID_FLAG"
    if not is_pseudo(tx_type) or network_id is not None:
        if node_network_id <= 1024:
            if network_id is not None:
                return "telNETWORK_ID_MAKES_TX_NON_CANONICAL"
        else:
            if network_id is None:
                return "telREQUIRES_NETWORK_ID"
            if network_id != node_network_id:
                return "telWRONG_NETWORK"
    if tx_id_zero:
        return "temINVALID"
    mask = TF_CHANGE_MASK if lending else 0
    if flags & mask:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def preflight(tx_type="ttAMENDMENT", flags=0, lending=False,
              account_zero=True, fee_native=True, fee=0,
              signing_pubkey=False, signature=False,
              signers=False, sequence=0, previous_txn=False,
              negative_unl=True, validator_vote_tracking=True,
              network_id=None, node_network_id=0):
    """Change.cpp:45-105, exact branch order."""
    ret = preflight0(tx_type, flags, lending, network_id,
                     node_network_id)
    if ret != "tesSUCCESS":
        return ret
    if not account_zero:
        return "temBAD_SRC_ACCOUNT"
    if not fee_native or fee != 0:
        return "temBAD_FEE"
    if signing_pubkey or signature or signers:
        return "temBAD_SIGNATURE"
    if sequence != 0 or previous_txn:
        return "temBAD_SEQUENCE"
    if tx_type == "ttUNL_MODIFY" and not negative_unl:
        return "temDISABLED"
    if (tx_type == "ttVALIDATOR_VOTE"
            and not validator_vote_tracking):
        return "temDISABLED"
    return "tesSUCCESS"


def preclaim(tx_type="ttAMENDMENT", open_ledger=False,
             xrp_fees=True, fields=()):
    """Change.cpp:107-169, exact branch order."""
    if open_ledger:
        return "temINVALID"
    present = set(fields)
    if tx_type == "ttFEE":
        if xrp_fees:
            if not set(NEW_FEE_FIELDS) <= present:
                return "temMALFORMED"
            if present & set(OLD_FEE_FIELDS):
                return "temMALFORMED"
        else:
            if not set(OLD_FEE_FIELDS) <= present:
                return "temMALFORMED"
            if present & set(NEW_FEE_FIELDS):
                return "temDISABLED"
        return "tesSUCCESS"
    if tx_type in ("ttAMENDMENT", "ttUNL_MODIFY",
                   "ttVALIDATOR_VOTE"):
        return "tesSUCCESS"
    return "temUNKNOWN"


def apply_amendment(amendment, flags=0, enabled=(),
                    majorities=(), supported=True,
                    parent_close_time=0, object_exists=True):
    """Change.cpp:286-383.

    Returns (result, enabled_list, majorities_list_or_None,
    side_effects). majorities entries are (amendment,
    close_time) tuples; None means sfMajorities absent.
    Note the Amendments object is created/inserted before
    every check (:291-298); object_exists is reported in
    side_effects as created_object.
    """
    enabled = list(enabled)
    side = {"created_object": not object_exists,
            "table_enable": False, "blocked": False,
            "warn_unsupported_majority": False,
            "trustline_fix": False}
    if amendment in enabled:
        return ("tefALREADY", enabled,
                list(majorities) or None, side)
    got = bool(flags & TF_GOT_MAJORITY)
    lost = bool(flags & TF_LOST_MAJORITY)
    if got and lost:
        return ("temINVALID_FLAG", enabled,
                list(majorities) or None, side)
    new_majorities = []
    found = False
    for entry in majorities:
        if entry[0] == amendment:
            if got:
                return ("tefALREADY", enabled,
                        list(majorities) or None, side)
            found = True
        else:
            new_majorities.append(entry)
    if not found and lost:
        return ("tefALREADY", enabled,
                list(majorities) or None, side)
    if got:
        new_majorities.append((amendment, parent_close_time))
        if not supported:
            side["warn_unsupported_majority"] = True
    elif not lost:
        enabled.append(amendment)
        if amendment == "fixTrustLinesToSelf":
            side["trustline_fix"] = True
        side["table_enable"] = True
        if not supported:
            side["blocked"] = True
    return ("tesSUCCESS", enabled,
            new_majorities or None, side)


def apply_fee(tx_fields, xrp_fees=True, fee_object=None):
    """Change.cpp:385-423. No bounds checks anywhere."""
    obj = dict(fee_object or {})
    created = fee_object is None
    if xrp_fees:
        for f in NEW_FEE_FIELDS:
            obj[f] = tx_fields[f]
        for f in OLD_FEE_FIELDS:
            obj.pop(f, None)
    else:
        for f in OLD_FEE_FIELDS:
            obj[f] = tx_fields[f]
        # Drops fields are NOT removed in this branch.
    return ("tesSUCCESS", obj, created)


def generic_preclaim(account_zero=True):
    """applySteps.cpp:193-221: zero account skips seq,
    prior-tx, sign, fee and permission checks entirely."""
    if account_zero:
        return ["T::preclaim"]
    return ["checkSeqProxy", "checkPriorTxAndLastLedger",
            "checkSign", "checkFee", "checkPermission",
            "T::preclaim"]


def dispatch(tx_type):
    """Change.cpp:171-195 doApply switch."""
    return {"ttAMENDMENT": "applyAmendment",
            "ttFEE": "applyFee",
            "ttUNL_MODIFY": "applyUNLModify",
            "ttVALIDATOR_VOTE": "applyValidatorVote"}.get(
                tx_type, "tefFAILURE")


def main():
    case("constants_and_types",
         [100, 101, 102, 1501, 0x66, 0x73, 0x10000, 0x20000],
         [TX_TYPES["ttAMENDMENT"], TX_TYPES["ttFEE"],
          TX_TYPES["ttUNL_MODIFY"],
          TX_TYPES["ttVALIDATOR_VOTE"],
          LEDGER_TYPES["ltAMENDMENTS"],
          LEDGER_TYPES["ltFEE_SETTINGS"],
          TF_GOT_MAJORITY, TF_LOST_MAJORITY])
    case("pseudo_tx_set",
         [True, True, True, True, False, False],
         [is_pseudo(t) for t in
          ("ttAMENDMENT", "ttFEE", "ttUNL_MODIFY",
           "ttVALIDATOR_VOTE", "ttPAYMENT", None)])
    case("local_submission_rejected_for_pseudo",
         [False, False, True],
         [passes_local_checks("ttAMENDMENT"),
          passes_local_checks("ttFEE"),
          passes_local_checks("ttPAYMENT")])
    case("preflight_happy_amendment_and_fee",
         ["tesSUCCESS", "tesSUCCESS"],
         [preflight("ttAMENDMENT"), preflight("ttFEE")])
    case("preflight_nonzero_account",
         "temBAD_SRC_ACCOUNT",
         preflight(account_zero=False))
    case("preflight_fee_nonzero_or_nonnative",
         ["temBAD_FEE", "temBAD_FEE", "tesSUCCESS"],
         [preflight(fee=1), preflight(fee_native=False),
          preflight(fee=0, fee_native=True)])
    case("preflight_signature_material_rejected",
         ["temBAD_SIGNATURE"] * 3,
         [preflight(signing_pubkey=True),
          preflight(signature=True),
          preflight(signers=True)])
    case("preflight_sequence_and_previous_txn",
         ["temBAD_SEQUENCE", "temBAD_SEQUENCE"],
         [preflight(sequence=1),
          preflight(previous_txn=True)])
    case("preflight_branch_order",
         ["temBAD_SRC_ACCOUNT", "temBAD_FEE",
          "temBAD_SIGNATURE", "temBAD_SEQUENCE"],
         [preflight(account_zero=False, fee=1),
          preflight(fee=1, signature=True),
          preflight(signature=True, sequence=1),
          preflight(sequence=1, tx_type="ttUNL_MODIFY",
                    negative_unl=False)])
    case("preflight_flags_any_when_lending_off",
         ["tesSUCCESS", "tesSUCCESS"],
         [preflight(flags=TF_GOT_MAJORITY | TF_LOST_MAJORITY),
          preflight(flags=0x00000001)])
    case("preflight_change_mask_when_lending_on",
         ["tesSUCCESS", "tesSUCCESS", "temINVALID_FLAG"],
         [preflight(flags=TF_GOT_MAJORITY, lending=True),
          preflight(flags=TF_UNIVERSAL & ~TF_INNER_BATCH,
                    lending=True),
          preflight(flags=0x00000001, lending=True)])
    case("preflight_inner_batch_always_rejected",
         ["temINVALID_FLAG", "temINVALID_FLAG"],
         [preflight(flags=TF_INNER_BATCH),
          preflight(flags=TF_INNER_BATCH, lending=True)])
    case("preflight_feature_gates_unl_and_validator_vote",
         ["temDISABLED", "temDISABLED", "tesSUCCESS",
          "tesSUCCESS"],
         [preflight("ttUNL_MODIFY", negative_unl=False),
          preflight("ttVALIDATOR_VOTE",
                    validator_vote_tracking=False),
          preflight("ttUNL_MODIFY", negative_unl=True),
          preflight("ttVALIDATOR_VOTE",
                    validator_vote_tracking=True)])
    case("preflight_network_id_exemption",
         ["tesSUCCESS",
          "telNETWORK_ID_MAKES_TX_NON_CANONICAL",
          "tesSUCCESS"],
         [preflight(node_network_id=9999),
          preflight(network_id=5, node_network_id=0),
          preflight(network_id=9999,
                    node_network_id=9999)])
    case("preclaim_open_ledger_invalid",
         ["temINVALID"] * 3,
         [preclaim(t, open_ledger=True) for t in
          ("ttAMENDMENT", "ttFEE", "ttUNL_MODIFY")])
    case("preclaim_non_fee_types_pass_closed",
         ["tesSUCCESS"] * 3,
         [preclaim(t) for t in
          ("ttAMENDMENT", "ttUNL_MODIFY",
           "ttVALIDATOR_VOTE")])
    case("preclaim_unknown_type",
         "temUNKNOWN", preclaim("ttPAYMENT"))
    case("preclaim_fee_xrpfees_on_missing_new",
         ["temMALFORMED", "temMALFORMED", "tesSUCCESS"],
         [preclaim("ttFEE", xrp_fees=True, fields=()),
          preclaim("ttFEE", xrp_fees=True,
                   fields=NEW_FEE_FIELDS[:2]),
          preclaim("ttFEE", xrp_fees=True,
                   fields=NEW_FEE_FIELDS)])
    case("preclaim_fee_xrpfees_on_old_present",
         ["temMALFORMED"] * 4,
         [preclaim("ttFEE", xrp_fees=True,
                   fields=NEW_FEE_FIELDS + (f,))
          for f in OLD_FEE_FIELDS])
    case("preclaim_fee_xrpfees_off_missing_old",
         ["temMALFORMED", "temMALFORMED", "tesSUCCESS"],
         [preclaim("ttFEE", xrp_fees=False, fields=()),
          preclaim("ttFEE", xrp_fees=False,
                   fields=OLD_FEE_FIELDS[:3]),
          preclaim("ttFEE", xrp_fees=False,
                   fields=OLD_FEE_FIELDS)])
    case("preclaim_fee_xrpfees_off_new_present_disabled",
         ["temDISABLED"] * 3,
         [preclaim("ttFEE", xrp_fees=False,
                   fields=OLD_FEE_FIELDS + (f,))
          for f in NEW_FEE_FIELDS])
    case("preclaim_fee_missing_before_forbidden",
         ["temMALFORMED", "temMALFORMED"],
         [preclaim("ttFEE", xrp_fees=True,
                   fields=OLD_FEE_FIELDS),
          preclaim("ttFEE", xrp_fees=False,
                   fields=NEW_FEE_FIELDS)])
    r = apply_amendment("A", object_exists=False)
    case("amendment_enable_creates_object_and_appends",
         ["tesSUCCESS", ["A"], None, True, True],
         [r[0], r[1], r[2], r[3]["created_object"],
          r[3]["table_enable"]])
    r = apply_amendment("A", enabled=("X",),
                        majorities=(("A", 111), ("B", 222)))
    case("amendment_enable_removes_own_majority_entry",
         ["tesSUCCESS", ["X", "A"], [("B", 222)]],
         [r[0], r[1], r[2]])
    case("amendment_duplicate_enable_already",
         ["tefALREADY", ["A"]],
         list(apply_amendment("A", enabled=("A",))[:2]))
    case("amendment_duplicate_before_both_flags",
         "tefALREADY",
         apply_amendment(
             "A", flags=TF_GOT_MAJORITY | TF_LOST_MAJORITY,
             enabled=("A",))[0])
    case("amendment_both_flags_invalid",
         "temINVALID_FLAG",
         apply_amendment(
             "A", flags=TF_GOT_MAJORITY | TF_LOST_MAJORITY)[0])
    r = apply_amendment("A", flags=TF_GOT_MAJORITY,
                        majorities=(("B", 222),),
                        parent_close_time=999)
    case("amendment_got_majority_records_close_time",
         ["tesSUCCESS", [], [("B", 222), ("A", 999)]],
         [r[0], r[1], r[2]])
    case("amendment_got_majority_duplicate_already",
         "tefALREADY",
         apply_amendment("A", flags=TF_GOT_MAJORITY,
                         majorities=(("A", 111),))[0])
    r = apply_amendment("A", flags=TF_LOST_MAJORITY,
                        majorities=(("A", 111),))
    case("amendment_lost_majority_removes_and_absent",
         ["tesSUCCESS", [], None], [r[0], r[1], r[2]])
    case("amendment_lost_majority_not_found_already",
         ["tefALREADY", "tefALREADY"],
         [apply_amendment("A", flags=TF_LOST_MAJORITY)[0],
          apply_amendment("A", flags=TF_LOST_MAJORITY,
                          majorities=(("B", 1),))[0]])
    r = apply_amendment("UNKNOWN", flags=TF_GOT_MAJORITY,
                        supported=False, parent_close_time=7)
    case("amendment_unknown_got_majority_still_recorded",
         ["tesSUCCESS", [("UNKNOWN", 7)], True],
         [r[0], r[2], r[3]["warn_unsupported_majority"]])
    r = apply_amendment("UNKNOWN", supported=False)
    case("amendment_unknown_enable_blocked_but_success",
         ["tesSUCCESS", ["UNKNOWN"], True, True],
         [r[0], r[1], r[3]["table_enable"],
          r[3]["blocked"]])
    r = apply_amendment("fixTrustLinesToSelf")
    case("amendment_trustline_fix_special_case",
         ["tesSUCCESS", True],
         [r[0], r[3]["trustline_fix"]])
    new_tx = {f: i + 1 for i, f in enumerate(NEW_FEE_FIELDS)}
    old_obj = {f: 90 + i for i, f in enumerate(OLD_FEE_FIELDS)}
    r = apply_fee(new_tx, xrp_fees=True, fee_object=old_obj)
    case("fee_apply_xrpfees_on_copies_removes_old",
         ["tesSUCCESS", new_tx, False], [r[0], r[1], r[2]])
    old_tx = {f: i + 1 for i, f in enumerate(OLD_FEE_FIELDS)}
    drops_obj = {f: 50 for f in NEW_FEE_FIELDS}
    r = apply_fee(old_tx, xrp_fees=False,
                  fee_object=drops_obj)
    merged = dict(drops_obj)
    merged.update(old_tx)
    case("fee_apply_xrpfees_off_keeps_stale_drops",
         ["tesSUCCESS", merged], [r[0], r[1]])
    zero_tx = {f: 0 for f in NEW_FEE_FIELDS}
    huge_tx = {f: 10**18 for f in NEW_FEE_FIELDS}
    case("fee_apply_no_bounds_zero_and_huge",
         [["tesSUCCESS", zero_tx], ["tesSUCCESS", huge_tx]],
         [list(apply_fee(zero_tx)[:2]),
          list(apply_fee(huge_tx)[:2])])
    r = apply_fee(new_tx, fee_object=None)
    case("fee_apply_creates_object_when_absent",
         ["tesSUCCESS", True], [r[0], r[2]])
    case("generic_preclaim_zero_account_skips",
         [["T::preclaim"],
          ["checkSeqProxy", "checkPriorTxAndLastLedger",
           "checkSign", "checkFee", "checkPermission",
           "T::preclaim"]],
         [generic_preclaim(True), generic_preclaim(False)])
    case("doapply_dispatch_and_unknown",
         ["applyAmendment", "applyFee", "applyUNLModify",
          "applyValidatorVote", "tefFAILURE"],
         [dispatch(t) for t in
          ("ttAMENDMENT", "ttFEE", "ttUNL_MODIFY",
           "ttVALIDATOR_VOTE", "ttPAYMENT")])
    case("exact_result_codes",
         [-299, -295, -283, -282, -281, -277, -276, -273,
          -264, -199, -198, 0, 121],
         [CODES[k] for k in
          ["temMALFORMED", "temBAD_FEE", "temBAD_SEQUENCE",
           "temBAD_SIGNATURE", "temBAD_SRC_ACCOUNT",
           "temINVALID", "temINVALID_FLAG", "temDISABLED",
           "temUNKNOWN", "tefFAILURE", "tefALREADY",
           "tesSUCCESS", "tecDIR_FULL"]])
    digest = hashlib.sha256(json.dumps(
        CONSTANTS, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    case("constants_canonical_sha256_full",
         EXPECTED_CONSTANTS_SHA256, digest)
    overall = all(c["pass"] for c in CASES)
    print(json.dumps({"cases": CASES,
                      "constants_canonical_sha256": digest,
                      "overall_pass": overall,
                      "pinned_commit": PIN},
                     indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if overall else 'FAIL'}: "
          f"{sum(c['pass'] for c in CASES)}/{len(CASES)} "
          "cases passed", file=sys.stderr)
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
