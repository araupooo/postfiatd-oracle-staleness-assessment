# Postfiatd oracle publication and staleness assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels.

## Inventory [source]

| Element | Evidence |
|---|---|
| Provider/asset-class length bounds | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetOracle.cpp#L53-L55 |
| lastUpdateTime within delta of close time | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetOracle.cpp#L69-L83 |
| Update time must increase | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetOracle.cpp#L126 |
| Provider/asset-class consistency on update | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/SetOracle.cpp#L129 |

## Harness [modelled]

Fresh accept, stale reject, non-increasing reject, unauthorized
reject, inconsistent provider reject, median aggregation,
shrunk-manifest abort, manifest-tamper abort, full digests.

## Findings

1. **MEDIUM** [modelled] Single-provider oracle is a trust point;
   aggregation across providers (median) is consumer-side.
2. **LOW** [source] Timestamp window + monotonicity prevent
   backdated/stale replay (SetOracle.cpp#L69-L83, #L126).
3. **LOW** [modelled] Median resists single outlier; mean would not.

Remediation: consume multiple oracles, staleness checks at read
time, alert on update gaps.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
