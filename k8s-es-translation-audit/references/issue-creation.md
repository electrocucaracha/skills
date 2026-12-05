# Creating Translation Issues

Follow this process only when the user requests GitHub issues.
Use the audit JSON for selection,
the current English and Spanish source files for evidence,
and [the issue template](../assets/issue-template.md) for the bodies.

## 1. Confirm the Batch and Author

Confirm any unspecified decisions:

- Number of issues in each category.
- Whether drift means traffic-prioritized drift or quick-win drift.
- Whether to backfill past duplicates and category overlaps.
- GitHub account to use for authorship.

Do not assume the active `gh` account is the intended author.
Read representative previous issues in the target repository
to check title conventions and body structure.
Use `kubernetes/website` unless the user specifies another repository.

For an approved author with stored `gh` credentials,
run submission commands in a dedicated shell:

```bash
export GH_HOST=github.com
export GH_TOKEN="$(gh auth token --hostname github.com --user "$author")"
gh api user --jq .login
```

Verify the returned login matches the approved author.
Do not print, persist, or trace the token,
and do not change the globally active account.
Load the user's configured proxy and CA environment when required;
do not disable certificate verification.

## 2. Select Distinct Candidates

Sort by the audit's composite score ascending:

| Category | Candidate set |
| --- | --- |
| Missing-page quick wins | `missing_in_es` with `cross_lang >= 2` and `lines < 200` |
| Traffic-prioritized missing pages | All `missing_in_es` |
| Traffic-prioritized drift | `drifted`, sorted using each path's score |
| Quick-win drift | `drifted` with at most two reported mismatches |

For mixed batches,
reserve quick-win selections before selecting traffic-prioritized missing pages.
Maintain one set of selected paths across all categories.
Do not create both a quick-win issue and a traffic issue for the same page.

Fetch all open issues,
excluding pull requests:

```bash
gh api "repos/kubernetes/website/issues?state=open&per_page=100" \
    --paginate --slurp
```

Match both exact paths and alternative titles describing the same work.
Check relevant open Spanish pull requests for work already underway.
Do not limit duplicate detection to issues by the current author.
Record skipped paths and their existing issue or pull-request links.

If backfilling was approved,
continue down the ranked candidate set until each category reaches its quota.
Skip pages that are no longer missing or whose reported drift is not verified.
If too few eligible pages remain,
report the shortfall rather than inventing candidates.

## 3. Ground Every Draft in Source

Keep or obtain a shallow sparse source checkout using the skill's clone workflow.
The repository path recorded in an older audit may have been deleted.
Keep the checkout until drafting and verification are complete,
and record its commit with `git rev-parse HEAD`.
Recheck that selected missing pages still lack their Spanish mirror.

Read each English page before drafting its explanation.
For drift,
also read the Spanish page and compare the actual content.
The auditor compares literal heading names,
so a translated heading is not proof that a section is missing.
Code comments can also be mistaken for headings.

Record concrete differences,
such as a front-matter-only Spanish placeholder,
an omitted topic,
an obsolete statement,
or a changed example or link.
If the content is equivalent,
skip that drift candidate and backfill when authorized.
If a source cannot be read,
stop and report the blocker.

Use commit-pinned GitHub source links so evidence remains reproducible.
For drift,
link both the English and Spanish files.
Do not claim that structural evidence alone proves semantic mistranslation.

## 4. Fill the Template for Each Case

For missing-page quick wins,
[issues.py](../scripts/issues.py) can generate initial drafts:

```bash
uv run --script scripts/issues.py \
    --results /tmp/k8s_audit_results.json \
    --out-dir /tmp/k8s_issues \
    --limit 20
```

Resolve script paths from the skill directory.
The renderer selects only missing-page quick wins;
it does not check duplicates, backfill, validate drift, or submit issues.
For other categories or filtered selections,
fill the same template directly for the selected paths.
Do not treat renderer output as a completed issue.

Replace the entire `AI_TO_FILL` block with a concise explanation of:

- Who uses this particular page.
- What the source helps them understand or accomplish.
- How translating or updating it benefits Spanish-speaking readers.

Describe index-page navigation when applicable,
but do not assume every `_index.md` is only navigation;
some contain substantial conceptual guidance.
Keep aggregate audit counts, rankings, scores,
and unsupported traffic claims out of the body.
Traffic ranking selects candidates;
the explanation should describe their practical value.

For missing pages,
use the template's localization title and acceptance criteria.
For drift:

- Use `[es] update content/es/<path> from the English source` as the title.
- Change the scope to updating the existing Spanish file,
  preserving correct translated content.
- Add a **Verified differences** section with source-grounded evidence.
- Replace the new-page acceptance criterion with addressing those differences.
- Require preservation of feature-state markers
  and repair of affected links and anchors.

Keep the approved native-speaker note,
including the explanation of additional language-review work.
Native-speaker contributions still require technical and language review.
Include these commands on separate lines in every body:

```text
/area localization
/language es
/triage accepted
```

## 5. Review and Approve Completed Drafts

Save the completed body files and a manifest in the session artifact directory.
Record the category, path, title, body-file path, source revision,
and verified drift evidence where applicable.
Provide a review index linking all drafts,
with their customized explanations and drift evidence.

Before requesting approval,
check category counts, unique paths,
source availability, absence of `AI_TO_FILL`,
and all three label commands.
Verify the intended GitHub author.
Show the completed drafts and wait for approval;
approval of the generic template is not approval of unreviewed issue bodies.

## 6. Submit Once and Persist Each Result

Recheck for newly opened duplicates before submission.
If a new duplicate affects an approved draft,
pause and report it rather than submitting an unreviewed replacement.

Create each approved issue:

```bash
gh issue create -R kubernetes/website \
    --title "$title" --body-file "$body_file"
```

Immediately save the returned URL and issue number alongside its manifest entry.
Stop on errors and keep successful results.
On resume,
skip already recorded creations.
If a request's outcome is uncertain,
check GitHub before retrying to avoid duplicates.

## 7. Verify and Report

Read back every created issue and verify:

- It exists and is open.
- Its author is the approved account.
- Its title and body match the approved draft.
- Labels include `area/localization`, `language/es`, and `triage/accepted`.

The slash commands request labels through repository automation;
their presence in the body does not prove labels were applied.
If labels are missing,
check automation or permissions and report the unresolved state.
Do not report label verification as successful until confirmed.

Write a grouped summary with every created issue link,
plus skipped duplicates, shortfalls, or unresolved verification failures.
Report category totals and the author.
Keep drafts, creation records, and verification results available for resuming.
Remove only the temporary source checkout created for this batch.
