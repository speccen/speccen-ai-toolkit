# Update of the architecture analysis without a person

`update_architecture.py` brings an existing analysis up to date with one command, on a computer or in a pipeline. It uses the scripts of
the skills, so it gives the same files. It asks nothing, and it never commits, pushes or makes a pull request.

```bash
python3 <toolkit>/skills/arch/update_architecture.py --root <repo-root> --report report.md
```

| Option | What it does |
|---|---|
| none | Builds the old layers, the layers that read them, and the start page |
| `--check` | Says what is old and which proofs are gone. It changes no layer and opens no database |
| `--accept-version` | Builds all layers with the installed version of the toolkit, and stores its number |
| `--init` | Writes `settings.json` for an analysis from before this script. It adds only what is missing. For a codebase that it cannot add, it shows the entry to complete, and ends with exit code 3 |
| `--jobs <1-3>` | How many codebases it builds at the same time (default 2). The files and the report are the same with each number |
| `--report <file>` | Writes the report also to a file, for the text of a pull request |

When only `proposals.json` or `certified.json` of a behaviour layer changed, the source of that layer is not read again. This takes seconds.

## What it does not do

- It makes no first layer. A person starts the first analysis with the skills. There is one exception: when a person wrote a
  `rules.txt`, `model.txt` or a file of the data meaning (`areas.txt`, `owners.txt`, `codelists.txt`, `versions.txt`) and its pages are not there, the layer is "not built yet", and the update builds it.
- It writes no new rules, statements or conclusions. They need a person or an agent that reads the code. The report names the rules, and the parts and relations of the
  system map, to read again.
- It never writes `rules.txt`, `areas.txt`, `owners.txt`, `codelists.txt`, `notes.txt`, `versions.txt`, `model.txt`, `caches.txt`, `certified.json`, `proposals.json`, `classification.json` or `start-page.json`.

## Settings

`.speccen/architecture/settings.json`. The scripts of the skills add a data store or a codebase the first time. After that the file belongs to the
person, and only `--accept-version` changes the version number.

```json
{"format": "speccen.architecture.settings/1",
 "toolkit_version": "26.1230.1",
 "data_stores": [{"name": "shop_db", "engine": "sqlserver", "connection_env": "SHOP_DB_CONNECTION"}],
 "codebases": [{"name": "shop", "source": "src/Shop", "exclude": ["**/*.Tests/**"], "taxonomy": null, "data_store": "shop_db"}],
 "frontends": [{"name": "web", "source": "src/Web", "exclude": []}]}
```

- `connection_env` is the **name** of an environment variable. Never write the connection string itself in this file. Without the variable the data store
  is left out, and the report says so.
- `frontends` is only there when there is a frontend layer. `source` is the folder with `angular.json`. The update needs Node and the installed packages of that
  project (`node_modules`); a pipeline installs them first, for example with `npm ci --ignore-scripts`. The update installs nothing.
- Paths start at the root of the repository. When you change `source`, `exclude`, `taxonomy` or `data_store`, the next update builds the layers of that codebase again.
- A source folder in another place than this repository or a repository beside it can only be added by hand. Its layers are then built at each update.
- `toolkit_version` is `null` when nobody knows which version built the layers, because an older toolkit did not store it. The script handles it as another version.
- With another version of the toolkit the script stops, because another version can change all pages. Install the stored version, or use `--accept-version`.
- A database is read at each update, because only that shows a change. When only the estimates of the number of rows or the version of the
  database are different, its files stay. So these estimates can be older than the other facts on the page.

## Files that git ignores

In a git repository the layers leave out the C# files that git ignores, for example restored packages. So a developer and a pipeline get the same layers. Of the
settings files that git ignores, only the values are used, for the check that no output has a configuration value. The names of their keys are not written.

## Exit codes

| Code | Meaning | What a pipeline does |
|---|---|---|
| 0 | All was current, or all is updated | Make a pull request when files changed |
| 1 | Failed; the layers that did not fail are updated | Stop and tell the team |
| 2 | Usage or settings error; nothing changed | Stop and tell the team |
| 3 | A person must look: a proof is gone, a new table has no area or owner, or a certified rule no longer exists. With `--check` also: a layer is old | Make the pull request when files changed, and show the report |
| 4 | A layer would have a configuration value, and is not written | Stop and tell the team |

Code 3 comes back at each run until a person corrects the rule in `rules.txt`, the line in a file of the data meaning, or the line in `model.txt`, or removes the old id from `certified.json`.

After an interrupted run, the file `.speccen/architecture/update.lock` can stay. The next run then stops and names it. Remove it when no other update runs.

## In a pipeline

- Run it each night or each week on the main branch, not on each commit. A large codebase needs minutes, and its large files make the repository
  grow with each commit.
- Install a fixed version of the toolkit, the one in `settings.json`. Each version has a tag.
- Run `--check` on pull requests only as information. As a blocking step, each code change would need new pages.
- The pull request of the pipeline must not start the same pipeline again. Both examples run only on a schedule or by hand.
- Give the pipeline a database account that can read the catalog only.

Both examples use the fixed branch `architecture-update`. Each run writes it again, so do not work on that branch. Change the names to those of your project.

### GitHub Actions

The setting "Allow GitHub Actions to create and approve pull requests" must be on.

```yaml
name: Update the architecture analysis
on:
  schedule: [{cron: "0 3 * * 1"}]
  workflow_dispatch:
permissions: {contents: write, pull-requests: write}
concurrency: architecture-update
jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - name: Install the toolkit
        run: |
          version=$(python -c 'import json; print(json.load(open(".speccen/architecture/settings.json", encoding="utf-8"))["toolkit_version"])')
          git clone --quiet --depth 1 --branch "v$version" https://github.com/speccen/speccen-ai-toolkit "$RUNNER_TEMP/toolkit"
          pip install pymssql   # only for a SQL Server database; psycopg[binary] for PostgreSQL
      - name: Update
        env:
          SHOP_DB_CONNECTION: ${{ secrets.SHOP_DB_CONNECTION }}
        run: |
          code=0
          python "$RUNNER_TEMP/toolkit/skills/arch/update_architecture.py" --root . --report "$RUNNER_TEMP/report.md" || code=$?
          if [ "$code" -ne 0 ] && [ "$code" -ne 3 ]; then exit "$code"; fi
      - name: Pull request
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          git add .speccen/architecture
          if git diff --cached --quiet; then exit 0; fi
          git config user.name "architecture-update"
          git config user.email "architecture-update@users.noreply.github.com"
          git switch -c architecture-update
          git commit -m "docs: update the architecture analysis"
          git push --force origin architecture-update
          head -c 60000 "$RUNNER_TEMP/report.md" > "$RUNNER_TEMP/body.md"
          open=$(gh pr list --head architecture-update --state open --json number --jq '.[0].number // empty')
          if [ -n "$open" ]; then gh pr edit "$open" --body-file "$RUNNER_TEMP/body.md"
          else gh pr create --head architecture-update --title "Update the architecture analysis" --body-file "$RUNNER_TEMP/body.md"; fi
```

### Azure Pipelines

The build service of the project needs the permissions "Contribute", "Create branch", "Force push" and "Contribute to pull requests" on the repository.

```yaml
trigger: none
pr: none
schedules:
  - cron: "0 3 * * 1"
    displayName: Each week
    branches: {include: [main]}
    always: true
pool: {vmImage: ubuntu-latest}
steps:
  - checkout: self
    persistCredentials: true
  - task: UsePythonVersion@0
    inputs: {versionSpec: "3.12"}
  - bash: |
      set -e
      version=$(python -c 'import json; print(json.load(open(".speccen/architecture/settings.json", encoding="utf-8"))["toolkit_version"])')
      git clone --quiet --depth 1 --branch "v$version" https://github.com/speccen/speccen-ai-toolkit "$(Agent.TempDirectory)/toolkit"
      pip install pymssql   # only for a SQL Server database; psycopg[binary] for PostgreSQL
    displayName: Install the toolkit
  - bash: |
      code=0
      python "$(Agent.TempDirectory)/toolkit/skills/arch/update_architecture.py" --root . --report "$(Agent.TempDirectory)/report.md" || code=$?
      if [ "$code" -ne 0 ] && [ "$code" -ne 3 ]; then exit "$code"; fi
    displayName: Update
    env:
      SHOP_DB_CONNECTION: $(SHOP_DB_CONNECTION)   # a secret variable of the pipeline
  - bash: |
      set -e
      git add .speccen/architecture
      if git diff --cached --quiet; then exit 0; fi
      git config user.name "architecture-update"
      git config user.email "architecture-update@example.com"
      git switch -c architecture-update
      git commit -m "docs: update the architecture analysis"
      git push --force origin architecture-update
      text=$(head -c 3900 "$(Agent.TempDirectory)/report.md")   # a description has at most 4000 characters
      open=$(az repos pr list --detect true --source-branch architecture-update --status active --query "[0].pullRequestId" -o tsv)
      if [ -n "$open" ]; then az repos pr update --detect true --id "$open" --description "$text"
      else az repos pr create --detect true --source-branch architecture-update --target-branch main --title "Update the architecture analysis" --description "$text"; fi
    displayName: Pull request
    env:
      AZURE_DEVOPS_EXT_PAT: $(System.AccessToken)
```
