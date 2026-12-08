# website

A static Vite and TypeScript page for this study. data.json is built from results/extension-1 by build/project_data.py; build/check_projection.py compares all 744 calls back to the source.

```
npm ci
npm run build      # writes dist/
npm run check      # projection check
npm run preview    # serves on 127.0.0.1
```

Set SITE_BASE to the path the host serves the site under before building (default "./"). tools/check_export.py checks a downloaded comparison. UI-SPEC.md describes the design and UNSLOP_REVIEW.md the design review.
