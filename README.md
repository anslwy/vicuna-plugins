# Vicuna plugins

The official plugin index for [Vicuna](https://github.com/vicuna-app/vicuna).
Settings → Plugins → **Explore** reads [`index.json`](index.json) from this
repo, so everything listed here can be installed with one click.

## Submit a plugin

1. Publish your plugin in a public GitHub repo with a `vicuna-plugin.json`
   (on the default branch, or as an asset of the latest release). See the
   samples: [Scratchpad](https://github.com/vicuna-app/vicuna-plugin-scratchpad)
   (side panel) and [Lagoon](https://github.com/vicuna-app/vicuna-theme-lagoon)
   (themes).
2. Open a PR here that adds one entry to `plugins` in `index.json`:

   ```json
   {
     "id": "my-plugin",
     "name": "My Plugin",
     "description": "One or two sentences.",
     "author": "your-github-name",
     "source": "you/vicuna-my-plugin",
     "kinds": ["theme"],
     "icon": "https://raw.githubusercontent.com/you/vicuna-my-plugin/main/icon.svg",
     "screenshot": "https://raw.githubusercontent.com/vicuna-app/vicuna-plugins/main/screenshots/my-plugin.png",
     "tags": ["dark"],
     "minVicuna": "0.0.45"
   }
   ```

   | field | rules |
   |---|---|
   | `id` | lowercase letters, digits, dashes; must equal the manifest's `id` |
   | `name`, `author` | 1–60 characters |
   | `description` | 1–300 characters, plain text |
   | `source` | `owner/repo` on GitHub |
   | `kinds` | `theme`, `panel` and/or `harness`, matching what the manifest provides |
   | `icon`, `screenshot` | optional; https on `raw.githubusercontent.com` or `github.com` only (screenshots can live in this repo's `screenshots/`) |
   | `tags` | optional; up to 8 short strings |
   | `minVicuna` | optional; oldest Vicuna version the plugin works with |

3. CI (`scripts/validate.py`) checks the entry and fetches your manifest.
   Run it locally with `python3 scripts/validate.py`.

Vicuna treats this index as untrusted: entries that break these rules are
skipped, text is shown as plain text, and installs still validate the
plugin's own manifest.

## Catalog statistics

The daily **Refresh plugin stats** workflow manages these optional fields in
`index.json`. Leave them out of new submissions and let the workflow update
existing values.

- `downloads` sums GitHub's download counts for all assets on published
  releases, including prereleases. The field is omitted when there are no
  published releases. A published release with no assets contributes zero.
- `updatedAt` is the latest release's publication time, or the repository's last
  push time when there are no published releases.
- `addedAt` is the UTC date when the plugin ID first appeared in `index.json`
  on the default branch, based on Git history.

Dates use UTC in `YYYY-MM-DD` or `YYYY-MM-DDTHH:MM:SSZ` format. If a source is
unavailable or its refresh is incomplete, the workflow keeps its previous
values. When GitHub rate limits a run, the workflow keeps any completed updates
and leaves the remaining entries for a future run.

To preview a refresh, run `GITHUB_TOKEN="$(gh auth token)" python3 scripts/update_stats.py --dry-run`
from the repository root with full Git history. Public requests also work
without a token, subject to GitHub's unauthenticated rate limit.

## Harness plugins

A plugin with `harnesses` adds a Work harness: an ACP-speaking CLI that the user installs themselves.
`acp.command` must be a bare program name (no paths), `acp.args` must not contain shell metacharacters, and
Vicuna asks the user to approve the exact command before it runs. `scripts/validate.py` checks the same rules
as Vicuna. [vicuna-app/vicuna-plugin-muse](https://github.com/vicuna-app/vicuna-plugin-muse) documents the full manifest
and works as a template.
