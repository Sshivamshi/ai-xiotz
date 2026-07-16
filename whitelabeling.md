# Whitelabeling Guide (Add a New Brand)

How to add a new brand to the FastAPI + HTML/CSS/JS app without breaking existing flows.

## Current Branding Architecture

- Brand assets are loaded from `branding/brands/<BrandFolder>/`.
- Runtime brand resolution is handled by `src/04_xIoTz_Brand_Manager.py`.
- Brand selection UI lives in `web/templates/index.html` + `web/static/js/app.js` (platform picker).
- Theme colors come from `colors.json` and are applied as CSS variables via `/api/auth/brand` and `/api/auth/login`.
- Footer links/company metadata come from `footer_links.json`.
- PDF logos/headers/footers/backgrounds are loaded via `BrandManager` with fallback filenames (`backend/services/pdf_service.py`).

## 1) Create the Brand Folder

Create a new folder under:

- `branding/brands/<YourBrandFolder>`

Example:

- `branding/brands/AcmeBank`

Important:

- Folder name can use any casing. The app resolves brand names case-insensitively via `BrandManager`.
- Keep one canonical folder name and reuse it consistently.

## 2) Add Required Brand Files

At minimum, add these two files inside the brand folder:

- `colors.json`
- `footer_links.json`

### 2.1 `colors.json` (required)

Use keys that UI currently reads:

- `primary`
- `secondary` (optional but recommended)
- `background`
- `text` (recommended)
- `muted_text` (optional)
- `border` (optional)
- `button_text`

Minimal example:

```json
{
  "primary": "#0B3954",
  "secondary": "#033E6B",
  "background": "#FFFFFF",
  "text": "#0F172A",
  "muted_text": "#64748B",
  "border": "#E5E7EB",
  "button_text": "#FFFFFF"
}
```

### 2.2 `footer_links.json` (required)

Include company metadata used in PDF/footer flows:

```json
{
  "company_name": "Acme Bank Security",
  "website": "https://example.com",
  "support_email": "security@example.com"
}
```

## 3) Add Visual Assets

Recommended filenames (BrandManager tries several fallbacks):

- Login: `*_Login_Logo.png`, `*_header_login.svg`, `logo.png`
- PDF: `*_PDF_Logo.png`, `*_PDF_Header.png`, `*_PDF_Footer.png`, `*_PDF_BG.png`, `*_PDF_Backcover.png`, `*_PDF_Awards.jpeg`

## 4) Wire the Brand into the Login UI

In `web/templates/index.html` / `web/static/js/app.js`, add a platform button that posts:

```http
POST /api/auth/brand
{ "brand": "acmebank" }
```

Brand string must match the folder name (case-insensitive).

Optional portal credentials can live in `config/secrets.toml` under `[brand_credentials]` or `[unishield_credentials]`-style tables (see `backend/secrets_loader.py`).

## 5) Verify

```bash
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

1. Open the app and choose the new platform.
2. Confirm login logo and CSS variables.
3. Generate a report and PDF to confirm branded assets load.
