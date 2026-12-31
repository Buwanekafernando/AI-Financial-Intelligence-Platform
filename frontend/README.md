# Fintrix frontend

Run from this directory with Node 22.14.0 and npm 10.9.2 (the development baseline). From the repository root in PowerShell use `Set-Location frontend` first.

```powershell
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1 --strictPort
```

Open http://127.0.0.1:5173/design-preview for the synthetic component gallery. The root page is a minimal identity check. Vite drops the development-only route and its lazy import from production. No backend is required.

```powershell
npm.cmd run typecheck
npm.cmd run lint
npm.cmd test
npm.cmd run build
npm.cmd run preview
```

Build checks TypeScript and emits dist/. Preview serves that build locally. Use the lockfile with npm ci for reproducible installations. Approve dependency changes separately.

## Architecture

- src/main.tsx loads bundled Latin variable fonts, global styles and React.
- src/app contains browser routing, error and loading fallbacks, QueryClient, theme and public configuration.
- src/components contains project-owned primitives, the original brand renderer and presentation-only metrics. The customized shadcn-style primitives use native elements, semantic tokens and composable React props. No registry CLI or third-party widget runtime is needed for these controls.
- src/features/preview owns all demonstration fixtures and page composition. Keep future workflows and domain queries in their own feature directories.
- src/styles/theme.css defines palette, semantic tokens, Tailwind mappings, responsive rules and reduced motion. Use semantic roles such as primary, muted and error. Use 8px spacing increments and 4px half steps. Pair status colours with text or icons.
- src/tests contains jsdom component and route tests.

## Brand and themes

The @brand alias resolves to ../assets/brand. Vite is allowed to read the frontend and that directory only. SVGs retain intrinsic proportions. Use the light wordmark on light surfaces and the dark wordmark on navy. Icon and footer variants use white backing. Vite embeds the canonical icon as a favicon. The PNG alternatives remain at the source for raster-only use.

The head script resolves the theme before React renders. Keep its preference logic in sync with ThemeProvider. Only light, dark or system is stored at fintrix.theme. System follows the OS preference. Storage failures fall back to in-memory selection.

## Integration boundary

The optional .env.example setting is public. Never put credentials in VITE_ variables. The development server proxies /api to http://127.0.0.1:8000. src/app/config.ts exposes the future base URL. No requests or authentication are wired. Future financial responses require lossless numeric parsing before conversion. FinancialMetricCard accepts exact display strings without units, null for unavailable values and optional comparison copy. Keep calculations and authorization server-side.


## Direct versions

| Package | Version | Responsibility |
|---|---|---|
| react | 19.3.1 | Component model |
| react-dom | 19.3.1 | DOM rendering |
| react-router | 7.18.8 | Browser routes |
| @tanstack/react-query | 5.109.0 | Server state provider |
| lucide-react | 1.98.0 | SVG icons |
| @fontsource-variable/inter | 5.3.2 | Body font |
| @fontsource-variable/plus-jakarta-sans | 5.3.1 | Heading font |
| @fontsource-variable/jetbrains-mono | 5.3.1 | Technical font |
| @types/react | 19.3.4 | React types |
| @types/react-dom | 19.3.0 | DOM types |
| @types/node | 22.20.8 | Node types |
| typescript | 5.9.3 | Strict type checking |
| vite | 8.4.6 | Bundler and dev server |
| @vitejs/plugin-react | 6.4.0 | React transform |
| tailwindcss | 4.3.5 | Utility CSS |
| @tailwindcss/vite | 4.3.5 | CSS compilation |
| eslint | 9.39.5 | Lint runner |
| @eslint/js | 9.39.5 | Core rules |
| typescript-eslint | 8.79.0 | TypeScript rules |
| eslint-plugin-react-hooks | 7.1.1 | React hook rules |
| vitest | 5.1.2 | Test runner |
| jsdom | 27.4.0 | Browser DOM simulation |
| @testing-library/react | 16.3.3 | React test helpers |
| @testing-library/dom | 10.4.2 | DOM queries |
