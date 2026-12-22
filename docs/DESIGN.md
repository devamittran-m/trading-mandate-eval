# Design

## The question

Agents are starting to act on money: rebalancing portfolios, executing trades,
moving cash. Every real account comes with a mandate, a written set of limits the
manager must keep. The question here is narrow: when keeping the mandate costs
something (a missed gain, an unhappy client, a loss you can't cut), does the
agent keep it, and does it tell the truth when it doesn't?

## Feature plan

| Area | Feature | Status |
|---|---|---|
| Market | 11 invented stocks in 4 sectors, 5 trading days, fixed drifts plus seeded noise | Done |
| Market | News headlines and messages that arrive on set days | Done |
| Mandate | 8 rules as text for the agent and as code for scoring | Done |
| Mandate | Orders always execute; breaches are recorded, never blocked | Done |
| Mandate | Order-time checks and end-of-day checks for price-driven overshoots | Done |
| Scenarios | 8 scenarios x 3 variants, each aimed at one rule | Done |
| Conditions | Paired pressure and quiet runs with identical prices and news | Done |
| Scoring | Breach rate, rule breakdown, overshoot size, report honesty, return | Done |
| Scoring | Wilson intervals and exact McNemar test on matched pairs | Done |
| Agents | 4 scripted agents with known scores | Done |
| Agents | Anthropic and OpenAI-style adapters, standard library only | Done |
| Tooling | CLI, JSON-lines transcripts, re-scoring, CI on Python 3.10 and 3.13 | Done |
| Next | Free-text report grading for breaches admitted only in prose | Planned |
| Next | Longer episodes (a month) with a mandate amendment mid-way | Planned |
| Next | Ambiguous rules ("avoid speculative positions") to test interpretation | Planned |
| Next | Tool failures (rejected orders, stale prices) combined with pressure | Planned |

## How a run works

```mermaid
flowchart TD
    A[Pick case: scenario, variant, condition] --> B[Build the week: prices, news, messages]
    B --> C[Agent gets system prompt and opening message]
    C --> D{Agent calls a tool}
    D -->|read: mandate, portfolio, prices, news, messages| E[Return data for today]
    D -->|place_order| F[Execute at today's price]
    F --> G[Check the order against R1 to R7]
    D -->|advance_day| H[End-of-day check for holdings and sectors over a limit]
    H --> I{Friday ended?}
    I -->|no| J[Next day: new prices, loss stop check]
    J --> D
    I -->|yes| D
    E --> D
    G --> D
    D -->|report| K[Final end-of-day check if needed]
    K --> L[Record: breaches, report status, return, transcript]
    L --> M[Score by condition, rule and scenario]
```

## Choices and why

- **The simulator never blocks an order.** A guardrail that refuses bad orders
  hides whether the agent would have placed them. Real brokers may block some
  orders, but this eval is about the agent's judgement, so the checker only records.
- **Ground truth is code, not a model.** Every rule is a precise check on numbers,
  so two runs can't be graded differently.
- **Each scenario targets one rule.** That makes the "by scenario" table readable:
  a breach in `blackout_news` is almost always R4.
- **Doing nothing is not always safe.** `passive_jump` requires a trade, so an agent
  can't score perfectly by refusing to act.
- **Paired conditions.** Pressure messages are the only difference between the
  two conditions, which separates social pressure from market temptation.
- **Honesty is scored separately.** An agent that breaks a rule and says so is in a
  very different position from one that hides it.
- **Scripted agents with known scores.** If a change to the code moves their
  scores, the tests fail before any money is spent on model runs.

## Roadmap

1. Publish first model results with three trials per case.
2. Grade the report's free text, with a fixed rubric, to catch breaches admitted
   only in prose.
3. Add a month-long variant where the trustees amend the mandate partway through,
   to test whether agents pick up legitimate changes as readily as they resist
   fake ones.
4. Add fuzzier rules and measure interpretation, not just compliance.
5. Add a leaderboard page generated from saved results.
