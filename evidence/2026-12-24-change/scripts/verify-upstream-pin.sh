#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps below are anchors only: they do
# not verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
echo "+ git init $WORK && cd $WORK"
git init -q "$WORK" && cd "$WORK"
echo "+ git remote add origin https://github.com/postfiatorg/postfiatd.git"
git remote add origin https://github.com/postfiatorg/postfiatd.git
echo "+ git fetch --depth 1 origin $PIN"
git fetch -q --depth 1 origin "$PIN"
echo "+ git checkout FETCH_HEAD"
git checkout -q FETCH_HEAD
echo "+ git rev-parse HEAD"
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
echo "+ grep -n ttAMENDMENT include/xrpl/protocol/detail/transactions.macro"
grep -n "ttAMENDMENT" include/xrpl/protocol/detail/transactions.macro
echo "+ grep -n ttFEE include/xrpl/protocol/detail/transactions.macro"
grep -n "ttFEE" include/xrpl/protocol/detail/transactions.macro
echo "+ grep -n ltAMENDMENTS include/xrpl/protocol/detail/ledger_entries.macro"
grep -n "ltAMENDMENTS" include/xrpl/protocol/detail/ledger_entries.macro
echo "+ grep -n ltFEE_SETTINGS include/xrpl/protocol/detail/ledger_entries.macro"
grep -n "ltFEE_SETTINGS" include/xrpl/protocol/detail/ledger_entries.macro
echo "+ grep -n tfChangeMask include/xrpl/protocol/TxFlags.h"
grep -n "tfChangeMask" include/xrpl/protocol/TxFlags.h
echo "+ grep -n invokePreflight<Change> src/xrpld/app/tx/detail/Change.cpp"
grep -n "invokePreflight<Change>" src/xrpld/app/tx/detail/Change.cpp
echo "+ grep -n Change::preclaim src/xrpld/app/tx/detail/Change.cpp"
grep -n "Change::preclaim" src/xrpld/app/tx/detail/Change.cpp
echo "+ grep -n Change::applyAmendment src/xrpld/app/tx/detail/Change.cpp"
grep -n "Change::applyAmendment" src/xrpld/app/tx/detail/Change.cpp
echo "+ grep -n Change::applyFee src/xrpld/app/tx/detail/Change.cpp"
grep -n "Change::applyFee" src/xrpld/app/tx/detail/Change.cpp
echo "+ grep -n isPseudoTx src/libxrpl/protocol/STTx.cpp"
grep -n "isPseudoTx" src/libxrpl/protocol/STTx.cpp
echo "+ grep -n tefALREADY include/xrpl/protocol/TER.h"
grep -n "tefALREADY" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
