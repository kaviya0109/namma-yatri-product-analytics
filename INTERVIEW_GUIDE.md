# Interview guide

## 60-second introduction

I built a synthetic marketplace product analytics lab around a proposed Reliable Pickup experience. SQLite and SQL calculate the metrics, Streamlit makes them explorable, and Python supports retention and experimentation statistics. I explicitly distinguish simulated results from real customer evidence.

## Answers to anchor your interview practice

1. **What is a funnel?** An ordered journey; each stage converts users reaching it divided by the eligible earlier stage.
2. **Why use first-request cohorts?** It includes customers whose first ride cancelled, avoiding selection on success.
3. **What is a p-value?** The probability of a result this extreme under the null; not the probability that the null is true.
4. **Why check practical significance?** A tiny significant effect can still fail to justify operational cost or risk.
5. **How diagnose an orders drop?** Validate data, segment funnel by time/city/device, locate the denominator change, form hypotheses, and test safely.
6. **How does this transfer to Zepto?** Substitute picker availability and delivery ETA for drivers and pickup; cohorts, funnels, guardrails, and tests remain applicable.

Use `sql/portfolio_queries.sql` for 30 concrete SQL examples spanning joins, CTEs, windows, cohorts, funnels, reconciliation, and experiment balance.
