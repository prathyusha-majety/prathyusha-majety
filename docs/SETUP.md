# Profile dashboard — setup and maintenance

This repository is the GitHub profile README for `prathyusha-majety`. Two GitHub Actions workflows keep it up to date.

| Workflow | File | Generates | Published to | Schedule |
|---|---|---|---|---|
| Metrics | `.github/workflows/metrics.yml` | `assets/generated/metrics.svg`, `assets/generated/habits.svg` | `main` (committed by the workflow) | daily 06:17 UTC + manual |
| Snake | `.github/workflows/snake.yml` | `github-contribution-grid-snake.svg`, `github-contribution-grid-snake-dark.svg`, `github-contribution-grid-snake.gif` | `output` branch (force-pushed, one commit) | daily 05:43 UTC + manual + on change to the workflow |

Until each workflow has run once, its images in the README show as broken. That is expected.

## 1. Create the `METRICS_TOKEN` secret (required, one time)

**Why a personal token is needed:** lowlighter/metrics reads user-level data (contributions, calendar, account statistics). The built-in `GITHUB_TOKEN` is scoped to this one repository and cannot read that, so the metrics docs require a personal access token for the `token` input. `GITHUB_TOKEN` is still used — only to commit the generated SVGs.

1. Go to **GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token (classic)**
   (https://github.com/settings/tokens/new).
2. Note: `metrics`. Expiration: your choice (set a calendar reminder to rotate it).
3. **Scopes: leave all boxes unticked.** A scope-less token can read public data, which is all this dashboard uses.
   - Optional: tick `read:user` only if a plugin later warns it needs it.
   - Do **not** tick `repo` unless you want private-repository data; it would also allow private repository names to appear in the activity section.
4. Generate and copy the token.
5. In this repository: **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `METRICS_TOKEN`
   - Value: the token.

The workflow stops with a clear error if the secret is missing. The token is never written to any file in this repository.

> Classic tokens are recommended because the metrics docs specify their scopes; fine-grained token support is not documented there.

### Optional: count private contributions
GitHub profile → **Contributions & activity** → enable **Include private contributions on my profile**. The isometric calendar and snake will then include private contribution *counts* (no repository names) without giving the token any extra scope.

## 2. Repository permissions to check

**Settings → Actions → General**

- **Actions permissions:** "Allow all actions and reusable workflows" (or allow at least `actions/*`, `lowlighter/metrics`, `Platane/snk`).
- **Workflow permissions:** either setting works, because each workflow requests `contents: write` itself. If your organization/account policy forces read-only and blocks overrides, select **"Read and write permissions"**.

No other permissions or secrets are needed. The snake workflow only uses the built-in `GITHUB_TOKEN`.

## 3. Run the workflows manually (first time)

1. Open the **Actions** tab.
2. Select **Snake** → **Run workflow** → branch `main` → **Run workflow**.
3. Select **Metrics** → **Run workflow** → branch `main` → **Run workflow**. (Takes a few minutes: two renders.)

Scheduled GitHub workflows only run on the default branch, and GitHub may pause schedules on repositories with no activity for 60 days; re-enable them from the Actions tab if that happens.

## 4. Check that everything works

- **Snake:** branch `output` exists and contains the three files. This URL should show the animation:
  `https://raw.githubusercontent.com/prathyusha-majety/prathyusha-majety/output/github-contribution-grid-snake-dark.svg`
- **Metrics:** `main` has new commits `chore(metrics): update assets/generated/metrics.svg [skip ci]`, and `assets/generated/` contains both SVGs.
- **Profile:** open https://github.com/prathyusha-majety — dashboard, coding habits and snake render. Images are cached by GitHub's camo proxy; a hard refresh may be needed.
- **Failures:** Actions tab → the failed run → expand the failing step. Plugin warnings also appear inside the rendered SVG.

## 5. Known limitation: GitHub Events API change

GitHub removed the list of commits from `PushEvent` payloads in its Events API. lowlighter/metrics v3.34 (the latest release) still expects that list and crashes, so these parts are **disabled** in `metrics.yml`:

- the `habits` plugin (coding habits),
- the `activity` plugin (recent activity feed),
- the `recently-used` section of the `languages` plugin.

Coding habits are generated instead by `scripts/coding_habits.py`. It uses the commit search API (public, non-fork repositories, up to the 1,000 most recent commits) and the author timestamps, then writes `assets/generated/habits.svg`. Account totals (commits, PRs, issues, reviews) still come from the metrics header. Re-enable the plugins only once a metrics release fixes this.

## 6. GitHub achievements (profile sidebar)

Achievements are shown by GitHub itself in the left sidebar of the profile, not in the README. They appear automatically once earned, provided **Settings → Public profile → Contributions & activity → "Show Achievements on my profile"** is enabled.

## 7. Customising

- **Timezone** for coding habits: `config_timezone` in `metrics.yml` (currently `America/New_York`).
- **Languages:** computed by GitHub (linguist) from your non-fork repositories. Jupyter Notebook byte counts include notebook outputs and can dominate the chart; if you prefer to exclude them, add `plugin_languages_ignored: jupyter notebook`.
- **Section order:** `config_order` in `metrics.yml`.
- **Colours:** `extras_css` in `metrics.yml`; snake colours in the `outputs` query strings in `snake.yml`.
- **Featured projects / tech stack:** edit `README.md` directly.

## Third-party services used by the README

| Service | Used for | If it is down |
|---|---|---|
| img.shields.io | Technology and contact badges | Badges show alt text |
| komarev.com | Profile view counter | Counter missing; delete the last `<img>` in README to remove |

Everything else (dashboard, coding habits, snake, banner, typing line) is generated or stored in this repository.
