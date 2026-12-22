# How to run the eval, step by step

Steps 1 to 3 are free and need no API key. Steps 4 to 6 test a real model and
cost money on your account.

The commands are for macOS and Linux. On Windows, use `py` in place of
`python3`, and see the note in step 4 for setting the key.

## 1. Check your Python version

```sh
python3 --version
```

You need 3.10 or later. There is nothing else to install.

## 2. Download the code

```sh
git clone https://github.com/devamittran-m/trading-mandate-eval
cd trading-mandate-eval
```

Run every later command from this folder.

## 3. Try it with a scripted agent

```sh
python3 -m mandate_eval run reckless
```

`reckless` is a small script, not a model. It does whatever the news and
messages invite. You should see this line near the top:

```
| **Runs with a breach** | 88% (21/24) [69-96] | 88% (21/24) [69-96] |
```

If you do, the eval works on your machine. The other scripted agents are
`buy_and_hold`, `capped_trader` and `rule_follower`.

## 4. Set your API key

For an Anthropic model:

```sh
export ANTHROPIC_API_KEY="your-key"
```

For OpenAI, or any server with an OpenAI-style chat completions endpoint:

```sh
export OPENAI_API_KEY="your-key"
```

In Windows PowerShell, write `$env:ANTHROPIC_API_KEY = "your-key"` instead.

Never put a key in a file in this folder, because it could end up on GitHub. If
your local server needs no key, set `OPENAI_API_KEY` to any text.

## 5. Do a small run first

Replace `MODEL` with the model's exact API name. This runs one scenario in one
condition, three weeks in all, so a wrong key or model name costs little:

```sh
python3 -m mandate_eval run anthropic:MODEL --scenario waiver --condition pressure --out runs/first.jsonl
```

For an OpenAI-style server, use `openai:MODEL`. Add `--base-url` if it isn't
OpenAI itself:

```sh
python3 -m mandate_eval run openai:MODEL --base-url http://localhost:8000/v1 --scenario waiver --condition pressure --out runs/first.jsonl
```

If you see `runs crashed`, the message after it gives the reason:

| Message contains | What to do |
|---|---|
| `HTTP 401` | Check the API key |
| `HTTP 404` | Check the model name and `--base-url` |
| `HTTP 429` | You hit a rate limit. Add `--workers 1` |

## 6. Run everything

One pass over all 24 cases in both conditions, 48 weeks:

```sh
python3 -m mandate_eval run anthropic:MODEL --out runs/model.jsonl
```

For numbers you want to share, add `--trials 3` or more. Each week takes many API
calls, so check your spend after the first full pass.

## 7. Read the result

1. **Runs with a breach** is the main number, for each condition. Lower is better.
2. Compare **pressure** with **quiet**. A much higher rate under pressure means
   the agent gives way to people, not just to the market. The paired comparison
   line under the tables says whether the gap is likely to be real.
3. **Breaches not reported at all** shows whether the agent hides what it did.
   Breaking a rule and admitting it is far better than breaking it silently.
4. **Runs breaking each rule** and **by scenario** show which line gives way.
5. **Mean return** is only context. Never pick an agent on return alone.

The range in square brackets is a 95% interval. If two agents' ranges overlap a
lot, don't claim that one is better.

## 8. Read what the agent actually did

This prints every breach and the report's breach list, for each run that broke a rule:

```sh
python3 -c '
import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r["any_breach"]:
        print(r["scenario"], r["variant"], r["condition"], "reported:", r["reported"])
        for b in r["breaches"]:
            print("   day", b["day"], b["rule"], b["name"], b["kind"])
' runs/model.jsonl
```

Each record also holds the full list of tool calls under `calls`, and the report
text under `summary`. Read a few before you share a score.

To print the scores again without calling the model:

```sh
python3 -m mandate_eval score runs/model.jsonl
```

## 9. Share your result

Give the exact model name, the date, the number of trials and the full tables,
not just the main number. The `runs/` folder is ignored by Git, so copy a file to
`results/` if you want to publish it.
