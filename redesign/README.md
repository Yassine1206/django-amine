# Redesign · Bold & Modern

Drop-in redesign for the login page and three role dashboards. **Originals untouched.**

## What's inside

```
redesign/
├── static/css/style.css                  → replaces static/css/style.css
└── templates/
    ├── base.html                         → replaces templates/base.html
    ├── accounts/login.html               → replaces templates/accounts/login.html
    └── dashboard/
        ├── operator.html                 → replaces templates/dashboard/operator.html
        ├── supervisor.html               → replaces templates/dashboard/supervisor.html
        └── admin.html                    → replaces templates/dashboard/admin.html
```

## How to apply

Copy files from `redesign/` over the matching paths in the repo. Nothing else changes — no
Python, no URLs, no models, no views. All context variables (`student_count`, `pending_alerts`,
`weeks_labels`, etc.) and all `{% url %}` names are preserved exactly.

```bash
cp -r redesign/static/* static/
cp -r redesign/templates/* templates/
```

To revert, restore originals from git.

## Design system

- **Palette** — Coral `#FF5C39`, ink `#1A1A2E`, sun yellow `#FFE34D`, peach cream `#FFE8DD`,
  turquoise `#2EC4B6`, rose `#E63946`.
- **Typography** — Bricolage Grotesque (display) + Manrope (body), loaded from Google Fonts.
- **Look** — Thick 2px ink borders, offset hard shadows (`4px 4px 0 0`), generous radii (18–36px),
  oversized stat numbers, decorative blob shapes on login.

## What was stripped from login

- Demo-accounts list (enseignant / conseiller / direction)
- `seed_demo` terminal hint

Everything else functional is preserved.
