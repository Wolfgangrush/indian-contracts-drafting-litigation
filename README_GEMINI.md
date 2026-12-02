# 🇮🇳 Indian Contracts and Conveyancing Drafting — Gemini CLI Port

> The same `indian-contracts-drafting` pipeline you know, now invokable from Gemini CLI. **Same 6-agent pipeline. Same canonical agent specs. Same filing-grade output. Different LLM brain.**

**Version:** v0.2.3-alpha (Gemini port 2026-05-25) · **License:** MIT · **Publisher:** wolfgang_rush

---

## What this port adds

```
indian-contracts-drafting/
├── .claude-plugin/                  ← Claude plugin manifest (unchanged)
├── agents/                          ← Canonical 6-agent specs (unchanged · single source of truth)
├── skills/                          ← case-type templates (unchanged)
├── .gemini/                         ← NEW
│   └── commands/
│       ├── reader.toml · format.toml · drafter.toml
│       ├── verifier.toml · refiner.toml · overseer.toml
│       └── pipeline.toml             ← runs all 6 sequentially
├── GEMINI.md                        ← NEW · auto-loaded context
└── README_GEMINI.md                 ← NEW · this file
```

Each Gemini command reads its canonical spec from `agents/<name>/<name>.md` via shell injection at call time — `.md` files remain the single source of truth. Because Gemini CLI does not set `${CLAUDE_PLUGIN_ROOT}`, run `.docx` pairing from the plugin root via `bash skills/_contract_drafting_base/pair_md_to_docx.sh <file.md>` (or `export CLAUDE_PLUGIN_ROOT="$(pwd)"` before launching `gemini`).

---

## Install — 4 steps

### Step 1 — Install Gemini CLI and `.docx` rendering prerequisites

Requires Node.js 20+ ([download](https://nodejs.org/)), `pandoc`, and `python3` with `python-docx`:

```bash
npm install -g @google/gemini-cli
gemini --version
pip install -r requirements.txt    # installs python-docx
# Also install pandoc via your OS package manager (e.g., brew install pandoc / apt install pandoc)
```

### Step 2 — Set your API key

Get one from [Google AI Studio](https://aistudio.google.com/apikey).

**For client work → enable PAID billing first** (free tier sends prompts into training).

```bash
echo 'export GEMINI_API_KEY="paste-your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### Step 3 — Prepare your deal folder

```
<deal-folder>/
├── contract-config.md               ← advocate-supplied (required)
├── inputs/
│   └── <documents>.pdf              ← deal documents
└── laws/                            ← put required statute PDFs here
```

### Step 4 — Launch Gemini CLI from the plugin folder

```bash
cd "indian-contracts-drafting"
gemini
```

Gemini auto-loads `GEMINI.md` + all 7 slash commands.

---

## Use — the 7 commands

| Command | Stage | Output |
|---|---|---|
| `/reader <folder>` | 1 | `deal-facts.md` |
| `/format <folder>` | 2 | `format-shell.md` |
| `/drafter <folder>` | 3 | `draft-v1.docx` |
| `/verifier <folder>` | 4 | `verification-report.md` |
| `/refiner <folder>` | 5 | `draft-v2.docx` |
| `/overseer <folder>` | 6 | `opposing-notes.md` + `final-draft.docx` |
| `/pipeline <folder>` | all | runs 6 sequentially |

---

## Privacy

- Deal documents you load are sent to the AI model you use (Gemini or Claude), and the model sees real names, numbers, and figures.
- `[Placeholder]` labels in `deal-facts.md` are a **drafting aid only, NOT a privacy control**.
- If confidentiality requires it, remove or mask client identifiers before loading documents (as an optional manual step, you can use the separate [pseudonymisation-gateway](https://github.com/Wolfgangrush/pseudonymisation-gateway) repository by hand).
- ✅ **Gemini paid tier** → templates, study, public-record / consented matters
- ✅ **Local Ollama** (via parent `ailawfirm-india` CLI) → real client matters under BCI Rule 17
- ❌ **Gemini free tier** → never for client work
- ❌ **Any cloud LLM** for client data without consent + DPA → breach of BCI Rule 17 + Advocates Act §35

---

## Forum support

**Forum:** Transactional documents — no forum (governing-law / arbitration-seat / exclusive-jurisdiction clauses parametrised via contract-config)

**Case types covered (10 skills):** Commercial Service Agreement / MSA (`commercial-service-agreement-draft`) · Non-Disclosure Agreement (`nda-draft`) · Employment / Independent Contractor Agreement (`employment-agreement-draft`) · Lease Deed / Leave & License (`lease-deed-draft`) · Sale Deed (`sale-deed-draft`) · General / Special Power of Attorney (`gpa-spa-draft`) · Shareholders Agreement (`shareholders-agreement-draft`) · Last Will and Testament (`will-draft`) · Loan Agreement (`loan-agreement-draft`) · Arbitration Clause / Agreement (`arbitration-clause-draft`)

---

## What this port does NOT do

- Does **NOT** modify any existing file in the plugin
- Does **NOT** replace the Claude port
- Does **NOT** invent its own agent specs (reads canonical `.md` at call time)
- Does **NOT** route around BCI Rule 17 / DPDP Act 2023

---

## ⚖️ Compliance

Same Supreme Court e-Committee alignment as the Claude port: *"AI and digital tools must be used as supportive instruments and should not be allowed to override judicial reasoning."* — Justice Rajesh Bindal, April 2026.

Every draft must be advocate-owned and human-verified before filing.

---

## ⚠️ Third-party CLI tools — user assumes all risk

The publisher does NOT recommend Gemini CLI specifically, receives no compensation from Google, and verifies no claims about Gemini's privacy posture. Use of this Gemini port is at your own risk under MIT license + Google's Gemini API terms.

---

`चलिए शुरू करें · Let's begin.` 🙏
