# Submission checklist: journal version

Target: **Computers & Industrial Engineering** (primary) or **International Journal of Production Research** (alternate).
Find every open item with: `grep -n "\[\[" *.md`

## A. Analyses that need your experiment code (cannot be written without new runs)

| ID | Where | What to do |
|---|---|---|
| A1 | §5.4, Table 12 | Paired bootstrap 95% CIs (10,000 resamples over episodes) for the six ablation contrasts; Wilcoxon signed-rank with Holm correction. Report descriptively for HERMLE/Spinner. |
| A2 | §6.5 | Run Algorithm 1 on the 3-item and 25-item LP instances; report optimality gap and runtime vs N. |
| A3 | §6.6 | Sensitivity grid (cost ratio, α, η, λ, δ, shrinkage); one risk–recovery frontier figure; say whether Table 12 rankings change. If time is short, at least the cost ratio and λ. |
| A4 | Data availability | Deposit code + processed data on Zenodo; insert DOI (keep anonymized if double-blind). |

## B. Facts to confirm against your code (I inferred these from the PDF)

| ID | Where | Question |
|---|---|---|
| B1 | Eq. (11) | Is the planning loss evaluated with the nominal posterior p_i or the screened p̲_i? |
| B2 | Table 7 | Does "Global guard 1-step" use the latent-pattern mixture (so that it differs from Unified 1-step only in warning type)? The ablation interpretation depends on it. |
| B3 | Table 13 | Are "Cal. min. K / Cal. max. W" the fixed-graph targets (as now labelled) or the selected policy's calibration values? |
| B4 | §6.3 | Validate-all has the highest incorrect reuse. Confirm which decision rule it uses after observing evidence, and add one sentence explaining why. |
| B6 | Supp. Table S2 | Exact list of the six numerical CNC items (which phase each refers to). |
| B5 | §5.2 | Line evaluation n = 48 = 12 episodes × 4 regimes (equipment, relocation, combined, crew/supplier). Confirm. |

## C. Front and back matter

| ID | Item |
|---|---|
| A5 | Generative-AI declaration (required by both publishers). This rewrite was AI-assisted, so it must be disclosed. |
| A6 | Article number for Martinez et al. (2025), *Scientific Data* 12. |
| A7 | Random seeds in Supplementary Section S7. |
| C1 | Title page: names, affiliations, ORCID, corresponding author. |
| C2 | CRediT, funding, competing interests (title-page.md). |
| C3 | Conference overlap: if the IISE 2027 paper covers part of this work, cite it and state the new elements in the cover letter and title page. |
| C4 | Suggested reviewers (3) in the cover letter. |

## D. Journal-specific settings (verify on the official guide; automated access was blocked)

| Item | C&IE (Elsevier) | IJPR (Taylor & Francis) |
|---|---|---|
| Highlights | Required: 3–5 bullets, ≤85 characters each (highlights.md) | Not used; delete |
| Graphical abstract | Upload figures/graphical-abstract/graphical_abstract.pdf (or .tif); 6296 × 2482 px, 13:5 | Not used |
| Abstract | Check the limit on the Guide for Authors (current: 192 words) | Check the limit (current: 192 words) |
| Keywords | 6 provided | 6 provided |
| References | Any consistent style at first submission ("Your Paper Your Way"); APA used | APA author–date required; already APA |
| Anonymization | Check single vs double-anonymized; manuscript.md is anonymized and title-page.md is separate | Single-anonymized: you may merge the title page into the manuscript |
| Cover letter | Addressed to C&IE; change journal name for IJPR | Same |
| Figures | Upload each file from figures/main separately (PDF or TIFF) | Same |
| Supplementary material | Upload supplementary.pdf as "Supplementary material" (figures are embedded) | Upload as "Supplemental online material" |

## E. Regenerating the Word and PDF files

From the repository root, in PowerShell (Word must be installed):

```
Set-ExecutionPolicy -Scope Process Bypass
& '.\paper\journal\build.ps1'
```

This rebuilds manuscript, supplementary, title-page, highlights and cover-letter as .docx and .pdf.
Figures: `python paper/journal/figures/make_figs.py` (needs matplotlib).

Figures are generated from the manuscript's own table values by `figures/make_figs.py` into `figures/main`, `figures/supplementary` and `figures/graphical-abstract` (PNG, PDF and TIFF each); see `figures/README.md`.
