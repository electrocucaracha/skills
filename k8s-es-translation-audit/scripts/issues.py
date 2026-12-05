#!/usr/bin/env -S uv --quiet run --script

# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "click>=8.0",
# ]
# ///

"""issues.py — Render GitHub issue drafts for missing-page quick wins.

Usage::

    python3 scripts/issues.py --results <results.json> --out-dir <dir>
        [--limit 20]

Writes one `<NN>.md` body per issue and prints `<file><TAB><title>` lines.
The first line of assets/issue-template.md is the issue title.
The assistant must fill the AI_TO_FILL section before submission.
"""

import json
from pathlib import Path

import click

TEMPLATE = Path(__file__).parent.parent / "assets" / "issue-template.md"


@click.command()
@click.option("--results", required=True, help="Path to JSON produced by audit.py.")
@click.option("--out-dir", required=True, help="Directory for rendered issue bodies.")
@click.option("--limit", default=20, show_default=True, help="Maximum issues.")
# Keep the render loop's template fields together in one function.
# pylint: disable-next=too-many-locals
def main(results: str, out_dir: str, limit: int) -> None:
    """Render quick-win drafts using the same criteria as report.py."""
    d = json.loads(Path(results).read_text(encoding="utf-8"))
    scores = d["scores"]
    ranked = sorted(d["missing_in_es"], key=lambda r: scores[r]["score"])
    quick_wins = [
        r for r in ranked if scores[r]["cross_lang"] >= 2 and scores[r]["lines"] < 200
    ][:limit]

    title_tpl, body_tpl = TEMPLATE.read_text(encoding="utf-8").split("\n\n", 1)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for i, rel in enumerate(quick_wins, 1):
        fields = {"path": rel}
        body_file = out / f"{i:02d}.md"
        body_file.write_text(body_tpl.format(**fields), encoding="utf-8")
        click.echo(f"{body_file}\t{title_tpl.format(**fields)}")


if __name__ == "__main__":
    # pylint: disable-next=no-value-for-parameter
    main()
