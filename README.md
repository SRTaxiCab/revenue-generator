# Revenue Generator

AI-powered revenue strategy tool that uses Claude to generate actionable revenue plans for your business.

## Features

- **Deep Analysis** — Claude uses adaptive thinking to deeply analyze your business context
- **Streaming Output** — See the strategy generate in real time
- **Interactive Mode** — Guided prompts to capture business context
- **CLI Mode** — Pipe-friendly for automation and scripting
- **Save to File** — Export strategies as Markdown files

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-api-key-here
```

## Usage

### Interactive Mode

```bash
python app.py
```

Follow the prompts to enter your business description, stage, budget, and challenges.

### CLI Mode

```bash
python app.py --business "B2B SaaS project management tool" \
              --stage growth \
              --budget 10000 \
              --challenges "High churn rate, low trial-to-paid conversion"
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `--business` | Business description | *(interactive)* |
| `--stage` | Company stage: `idea`, `pre-revenue`, `early-stage`, `growth`, `scale` | `early-stage` |
| `--budget` | Monthly growth budget (USD) | `5000` |
| `--challenges` | Current revenue challenges | *(default text)* |

## Output

The tool generates a comprehensive revenue strategy with:

1. **Quick Wins (0-30 days)** — High-impact, low-effort tactics
2. **Core Revenue Streams** — Monetization strategies with pricing
3. **Growth Channels** — Top acquisition channels ranked by ROI
4. **Revenue Optimization** — ARPU, churn, LTV improvements
5. **90-Day Roadmap** — Prioritized action plan with milestones
6. **Revenue Projections** — Realistic estimates for your stage and budget

## Examples

```bash
# Early-stage SaaS
python app.py --business "Developer tools SaaS - API testing platform" \
              --stage early-stage --budget 3000

# E-commerce
python app.py --business "Sustainable fashion e-commerce store" \
              --stage growth --budget 15000 \
              --challenges "High CAC, low repeat purchase rate"

# Service business
python app.py --business "Freelance UX design agency, 3 designers" \
              --stage early-stage --budget 2000 \
              --challenges "Inconsistent project pipeline, no retainer clients"
```
