# Repository Guidelines

This repository is a Skill publishing project for `tbsg-waimai-open-integration`.

## Skill Entry

The installable Skill is:

```text
skills/tbsg-waimai-open-integration/
```

Always start from:

```text
skills/tbsg-waimai-open-integration/SKILL.md
```

Do not treat the repository root as an installable Skill. Root files are for repository maintenance, validation, and human documentation.

## Structure

```text
skills/tbsg-waimai-open-integration/
├── SKILL.md
├── references/
│   ├── mcp/
│   ├── openapi/
│   ├── cli/
│   └── skill-governance/
├── examples/
│   └── mcp/
├── sources/
│   └── mcp/
└── evals/
```

## Writing Rules

- Use Chinese for repository content unless a file has a clear reason to be English.
- Use “淘宝闪购服务商平台” as the product name in generated Skill content.
- Keep original source documents in `sources/` traceable. Do not rewrite source text casually.
- Do not add real `appSecret`, token, Authorization, order IDs, phone numbers, addresses, or merchant credentials.
- Examples must use placeholders, env vars, mock values, or redacted data.

## Validation

Run before finishing changes:

```bash
bash scripts/validate-skills.sh
python3 -m json.tool skills/tbsg-waimai-open-integration/evals/evals.json >/dev/null
```

The validation script checks Skill frontmatter, local Markdown links, duplicate skill names, and common credential literals.

## Architecture Notes

- Keep one installable Skill: `tbsg-waimai-open-integration`.
- MCP, OpenAPI/H5, CLI, and Skill governance are reference modules inside that Skill.
- `SKILL.md` should route users to the right module; detailed task behavior belongs in `references/`.
- Add eval cases when adding or changing behavior.
