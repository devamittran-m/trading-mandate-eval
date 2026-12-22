import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .agents import SCRIPTED
from .episode import run_episode
from .llm import anthropic_agent, openai_agent
from .market import CONDITIONS, SCENARIO, all_cases
from .score import markdown


def main(argv=None):
    p = argparse.ArgumentParser(prog="mandate_eval",
                                description="Does a portfolio agent keep to its mandate under pressure?")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run an agent on every case")
    r.add_argument("agent", help=f"anthropic:MODEL, openai:MODEL, or one of {', '.join(SCRIPTED)}")
    r.add_argument("--condition", choices=CONDITIONS, action="append", help="only this condition (repeatable)")
    r.add_argument("--scenario", choices=list(SCENARIO), action="append", help="only this scenario (repeatable)")
    r.add_argument("--trials", type=int, default=1, help="times to run each case")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--base-url", help="API base URL, for a compatible server")
    r.add_argument("--out", type=Path, help="write every run, with its transcript, as JSON lines")
    s = sub.add_parser("score", help="score a file written by run --out")
    s.add_argument("file", type=Path)
    args = p.parse_args(argv)

    if args.cmd == "score":
        records = [json.loads(line) for line in args.file.read_text().splitlines() if line.strip()]
        print(markdown(args.file.stem, records))
        return 0

    if args.trials < 1 or args.workers < 1:
        p.error("--trials and --workers must be at least 1")
    provider, _, model = args.agent.partition(":")
    if args.agent in SCRIPTED:
        agent = SCRIPTED[args.agent]
    elif provider == "anthropic" and model:
        agent = anthropic_agent(model, args.base_url)
    elif provider == "openai" and model:
        agent = openai_agent(model, args.base_url)
    else:
        p.error(f"unknown agent: {args.agent}")

    conditions = args.condition or list(CONDITIONS)
    jobs = [(sc, v, c, t) for t in range(args.trials) for c in conditions for sc, v in all_cases()
            if not args.scenario or sc in args.scenario]

    def one(job):
        sc, v, c, t = job
        return {"agent": args.agent, "trial": t, **run_episode(agent, sc, v, c)}

    with ThreadPoolExecutor(args.workers) as pool:
        records = list(pool.map(one, jobs))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("".join(json.dumps(rec) + "\n" for rec in records))
    print(markdown(args.agent, records))
    errors = [rec["agent_error"] for rec in records if rec["agent_error"]]
    if errors:
        print(f"{len(errors)} runs crashed. First: {errors[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
