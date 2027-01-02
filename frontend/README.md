# Fintrix frontend

Run from this directory with Node 22.14.0 and npm 10.9.2 (the development baseline). From the repository root in PowerShell use `Set-Location frontend` first.

```powershell
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1 --strictPort
```

Open http://127.0.0.1:5173/ for the public site. The shared layout in src/public/Site.tsx renders child routes from src/app/App.tsx. Content for /business, /personal, /features, /about, /privacy and /security lives in src/public/content.ts. Keep the fictional illustration independent of workspace fixtures. Production hosting needs SPA fallback to index.html for direct links. Policy copy awaits review.

Open http://127.0.0.1:5173/preview for the layout index or http://127.0.0.1:5173/design-preview for the synthetic component gallery. Vite drops both development-only routes and their lazy imports from production. No backend is required.

## Phase 4.2C dashboard review

### Desktop viewport checks

Use /preview/business/dashboard at 100% browser zoom with the default approved FY 2025 data. Measure the browser content area in CSS pixels, excluding the Windows taskbar and browser tools. At 1366×650, 1366×768, 1536×700, 1536×864, 1920×880 and 1920×1080 the four KPIs and both primary chart plots fit in the initial view in Edge. Compare the viewport and full-page captures under screenshots/phase-4.2c/desktop-review/. Alerts, expanded data details, text scaling and narrower windows can move charts down.

The document owns workspace scrolling. The sticky sidebar scrolls only when its links exceed the available height. Fold inactive groups using their headings. Profile, Settings and Sign Out live in the profile dropdown. To reproduce the drawer check, scroll partway down the page, inspect Net profit and expand Data details. Wheel input outside the dialog should leave the report still. Scroll inside, then press Escape to restore focus and the previous page position. Native scrollbar appearance and gutter reservation depend on browser and OS support. These captures cover Edge with synthetic content, not physical touch devices or a full screen-reader audit.

### Dashboard controls

Open the business dashboard below. Data details exposes approval dates and retrieval context. The source only provides an approval date. Inspect a KPI to see the breakdown, comparison and source. Closing cash and operating cash flow show paired amounts only. The period-end statement balance has no bank connection.

Charts.tsx uses local SVG geometry, native buttons and exact source strings in tooltips and disclosure tables. Focus, tap or hover a category and use Escape to dismiss the value. Mobile uses a chart switcher. The waterfall uses signed running coordinates for display only. No chart dependencies or financial service calls are required.

The statements page filters by type and status. Counts exclude missing kinds. Preview controls apply changes with Done. Access loss removes the entire business shell. Use Return to Workspaces to choose another synthetic membership. Screenshots are ignored under screenshots/phase-4.2c/.

## Phase 4.2B layout review

All records and interactions are synthetic. Do not enter private information. The authentication examples use a fixed read-only password, an example email and local transitions without a submission endpoint. Personal finance and account recovery are informational.

| Development path | Review task |
|---|---|
| /preview/public | Explore the compact public header and hero |
| /preview/login, /preview/register, /preview/recovery | Check validation and the paused local loading state |
| /preview/workspaces, /preview/business/onboarding | Select a workspace or review unsaved business details |
| /preview/business/dashboard | Switch appearance, role, scenario, context and year. Open a metric for evidence |
| /preview/business/statements, /preview/business/reconciliation | Inspect submitted, draft and missing source examples |
| /preview/business/analysis, /preview/business/comparison | Inspect ratios, change units and chart tables |

Open **Preview controls** on the dashboard. Ceytrix has two years of reporting. The other two companies demonstrate empty contexts. Start the five-second refresh and switch businesses before completion to check cancellation. Unresolved roles and permission failures withhold financial content. Role previews are presentation only. All mutations remain simulations.

The preview folder separates route composition (Lab), the business shell (Business), evidence and statements (Finance), display fixtures, controls and scoped styles. Native modal dialogs handle focus containment. Profile navigation uses a disclosure with ordinary links. The performance switch uses pressed buttons. No additional UI packages are required.

The FY 2025 fixture assumes LKR 5,000 depreciation within operating expenses, no other income or finance charges, no distributions, and gross capital spending equal to net investing outflows in magnitude. The tests reconcile the statements with exact integer assertions. The chart converts amounts solely for SVG widths. Real calculations and authorization belong in future backend integration.

Screenshots are local review artifacts under screenshots/phase-4.2b/ and are ignored by Git. Check both themes from 320 through 1920 CSS pixels. After building, open the preview URLs on the production preview server and expect the unknown-page fallback.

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

### Phase 4.4 account access

Use a configured FastAPI development server on http://127.0.0.1:8000 and start Vite with `npm.cmd run dev`. Use synthetic accounts only. The existing Vite proxy forwards /api. The optional public VITE_API_BASE_URL defaults to /api/v1 and must be same-origin. Never put credentials in VITE_ variables. Production hosting would require HTTPS and a trusted same-origin API proxy. The development proxy does not ship with dist.

Open /register, then /login and /workspaces. Registration creates a user only. Login sends JSON email and password once and checks the bearer token with GET /auth/me. The token stays in a session-scoped closure. Reloading ends access. The 15-minute JWT has no refresh or server logout endpoint. Local sign-out cannot invalidate another copy. Expiry or a private 401 aborts session requests, drops the session and clears the query cache. The appearance preference is independent. Recovery is unavailable.

GET /businesses and GET /businesses/{id}/members use offset pagination. Match both IDs to resolve a role and repeat on selection. Missing or unknown roles cannot enter. Membership changes are observed on refetch, not pushed. The API must authorize every future operation. Query keys include user and business scope where applicable. Do not include tokens, passwords or private responses in logs, URLs or persisted caches.

**Precision boundary.** The JSON client in src/api/client.ts is for non-monetary metadata. Before connecting financial endpoints, use decimal strings from a verified contract or consume response.text() with a lossless parser before any JavaScript Number conversion. Preserve exact decimal lexemes through display and submission, including trailing precision and numeric zero. Handle null separately. Never reconstruct amounts from rounded JS numbers. Keep authoritative calculations and rounding on the backend.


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
