# Shared — Git Workflow Reference

# Git Workflow — Job Intelligent Project

## Branch Structure

```
main       ← protected, production-ready, requires PR + review
 ├── salma   ← Salma's working branch (Phases 1-3)
 └── mohamed ← Mohamed's working branch (Phases 4-6)
```

## Initial Setup (run once)

```bash
git clone https://github.com/<org>/job-intelligent.git
cd job-intelligent
git checkout -b salma && git push -u origin salma
git checkout main
git checkout -b mohamed && git push -u origin mohamed
```

## Daily Workflow

### Salma
```bash
git checkout salma
git pull origin salma
git pull origin main          # get latest approved merges
# ... do work ...
git add <files>
git commit -m "feat(scraping): <description>"
git push origin salma
# Open PR: salma → main (assign Mohamed as reviewer)
```

### Mohamed
```bash
git checkout mohamed
git pull origin mohamed
git pull origin main
# ... do work ...
git add <files>
git commit -m "feat(ml): <description>"
git push origin mohamed
# Open PR: mohamed → main (assign Salma as reviewer)
```

## Commit Message Convention

| Prefix | Use case | Example |
|--------|----------|---------|
| `feat` | New feature | `feat(api): add /recommend endpoint` |
| `fix` | Bug fix | `fix(spider): handle 429 error` |
| `refactor` | No behaviour change | `refactor(db): extract repository` |
| `test` | Add/update tests | `test(unit): cover MatchScorer` |
| `docs` | Documentation only | `docs(readme): update install guide` |
| `chore` | Config, deps | `chore: bump sentence-transformers` |

## Pull Request Rules

1. PR title: `[Phase-X] Task Y: short description`
2. Assign the other team member as reviewer
3. All tests must pass (pytest --cov)
4. No merge conflicts with main
5. Squash commits if > 5 commits on the PR

## Tagging Releases

```bash
# After final merge to main
git checkout main && git pull
git tag -a v1.0.0 -m "Academic submission v1.0.0"
git push origin v1.0.0
```
