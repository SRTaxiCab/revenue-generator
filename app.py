#!/usr/bin/env python3
"""
Revenue Generator — AI-powered revenue strategy tool using Claude.

Usage:
    python app.py
    python app.py --business "SaaS project management tool" --stage "early-stage" --budget 5000
"""

import argparse
import os
import sys
import anthropic
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt, Confirm
from rich.spinner import Spinner
from rich.live import Live

console = Console()

SYSTEM_PROMPT = """You are an expert revenue strategist and business growth consultant with deep expertise in:
- B2B and B2C monetization models
- Pricing strategy and optimization
- Sales funnel design and conversion optimization
- Customer acquisition and retention
- Growth hacking and viral loops
- Revenue diversification

When analyzing a business, you provide concrete, actionable revenue strategies with:
1. Specific tactics that can be implemented immediately
2. Realistic revenue projections where possible
3. Prioritized recommendations based on effort vs. impact
4. Risk considerations and mitigation strategies

Format your response with clear sections using markdown headers. Be specific and practical."""


def build_prompt(business: str, stage: str, budget: int, challenges: str) -> str:
    return f"""Analyze this business and generate comprehensive revenue strategies:

**Business Description:** {business}
**Company Stage:** {stage}
**Monthly Budget for Growth:** ${budget:,}
**Current Challenges:** {challenges}

Please provide:
1. **Quick Wins (0-30 days)** — High-impact, low-effort revenue tactics
2. **Core Revenue Streams** — Primary monetization strategies with pricing recommendations
3. **Growth Channels** — Top 3-5 acquisition channels ranked by ROI potential
4. **Revenue Optimization** — Ways to increase ARPU, reduce churn, improve LTV
5. **90-Day Revenue Roadmap** — Prioritized action plan with milestones
6. **Revenue Projections** — Realistic estimates based on the budget and stage

Focus on tactics that fit the ${budget:,}/month budget and {stage} stage."""


def stream_revenue_strategy(
    client: anthropic.Anthropic,
    business: str,
    stage: str,
    budget: int,
    challenges: str,
) -> str:
    prompt = build_prompt(business, stage, budget, challenges)
    full_response = []

    console.print()
    console.print(Panel(
        "[bold cyan]Generating Revenue Strategy...[/bold cyan]",
        border_style="cyan"
    ))
    console.print()

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        thinking_shown = False
        response_started = False

        for event in stream:
            if event.type == "content_block_start":
                if event.content_block.type == "thinking" and not thinking_shown:
                    console.print("[dim italic]Claude is thinking deeply about your business...[/dim italic]")
                    thinking_shown = True
                elif event.content_block.type == "text":
                    if not response_started:
                        response_started = True
                        if thinking_shown:
                            console.print()

            elif event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    text = event.delta.text
                    full_response.append(text)
                    console.print(text, end="")

    console.print()
    return "".join(full_response)


def interactive_mode(client: anthropic.Anthropic) -> None:
    console.print(Panel(
        "[bold green]Revenue Generator[/bold green]\n"
        "[dim]AI-powered revenue strategy tool powered by Claude[/dim]",
        border_style="green",
        padding=(1, 4),
    ))
    console.print()

    business = Prompt.ask(
        "[bold]Describe your business[/bold]\n"
        "  [dim](e.g., B2B SaaS for project management, e-commerce pet supplies, freelance design agency)[/dim]\n"
        "  Business"
    )

    console.print()
    stage = Prompt.ask(
        "[bold]What stage is your company?[/bold]",
        choices=["idea", "pre-revenue", "early-stage", "growth", "scale"],
        default="early-stage",
    )

    console.print()
    budget_str = Prompt.ask(
        "[bold]Monthly budget for growth (USD)[/bold]",
        default="5000",
    )
    try:
        budget = int(budget_str.replace(",", "").replace("$", ""))
    except ValueError:
        console.print("[red]Invalid budget, using $5,000[/red]")
        budget = 5000

    console.print()
    challenges = Prompt.ask(
        "[bold]What are your biggest revenue challenges?[/bold]\n"
        "  [dim](e.g., low conversion rates, high churn, no clear monetization)[/dim]\n"
        "  Challenges",
        default="Finding product-market fit and acquiring first paying customers",
    )

    result = stream_revenue_strategy(client, business, stage, budget, challenges)

    console.print()
    save = Confirm.ask("Save this strategy to a file?", default=True)
    if save:
        filename = f"revenue_strategy_{business[:30].replace(' ', '_').lower()}.md"
        filename = "".join(c for c in filename if c.isalnum() or c in "._-")
        with open(filename, "w") as f:
            f.write(f"# Revenue Strategy\n\n")
            f.write(f"**Business:** {business}\n")
            f.write(f"**Stage:** {stage}\n")
            f.write(f"**Budget:** ${budget:,}/month\n")
            f.write(f"**Challenges:** {challenges}\n\n")
            f.write("---\n\n")
            f.write(result)
        console.print(f"\n[green]Strategy saved to:[/green] [bold]{filename}[/bold]")

    console.print()
    if Confirm.ask("Generate another strategy?", default=False):
        interactive_mode(client)


def cli_mode(
    client: anthropic.Anthropic,
    business: str,
    stage: str,
    budget: int,
    challenges: str,
) -> None:
    result = stream_revenue_strategy(client, business, stage, budget, challenges)
    print(result)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Revenue Generator — AI-powered revenue strategy tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python app.py
  python app.py --business "B2B SaaS HR tool" --stage growth --budget 10000
  python app.py --business "Online tutoring platform" --stage pre-revenue --budget 1000 \\
                --challenges "No paying customers yet"
        """,
    )
    parser.add_argument("--business", type=str, help="Business description")
    parser.add_argument(
        "--stage",
        type=str,
        choices=["idea", "pre-revenue", "early-stage", "growth", "scale"],
        default="early-stage",
        help="Company stage (default: early-stage)",
    )
    parser.add_argument(
        "--budget",
        type=int,
        default=5000,
        help="Monthly growth budget in USD (default: 5000)",
    )
    parser.add_argument(
        "--challenges",
        type=str,
        default="Finding product-market fit and acquiring first paying customers",
        help="Current revenue challenges",
    )

    args = parser.parse_args()

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[red]Error:[/red] ANTHROPIC_API_KEY environment variable not set.")
        console.print("Set it with: [bold]export ANTHROPIC_API_KEY=your-key-here[/bold]")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    if args.business:
        cli_mode(client, args.business, args.stage, args.budget, args.challenges)
    else:
        interactive_mode(client)


if __name__ == "__main__":
    main()
