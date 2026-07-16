# FastAPI HTML/CSS/JS Parity Checklist

Use this against the app at `http://127.0.0.1:8000`.

## Auth & branding

- [ ] Platform picker shows xIoTz and UniShield
- [ ] Login logo/colors match selected brand
- [ ] Invalid credentials rejected
- [ ] Sign out clears session and returns to login

## Sidebar controls

- [ ] Customer select updates address and ES base URL
- [ ] Main category → feature → query checkboxes populate fields
- [ ] Time quick select (1/7/30/90) and custom range work
- [ ] Load Agents returns filter values
- [ ] Custom instructions accepted
- [ ] Generate AI Summary starts a job with progress updates

## Cyber Intelligence Report

- [ ] KPIs render after generate
- [ ] Executive summary markdown renders
- [ ] Per-category analysis + aggregation tables render

## Statistical Infographics

- [ ] Plotly bar/pie charts render for selected viz fields
- [ ] Charts PDF job completes and downloads

## Risk Predictions

- [ ] Cyber Risk Index shows score + rating
- [ ] Host synopsis table populated when AI JSON succeeds
- [ ] Prediction markdown renders

## Forensic Evidences

- [ ] Evidence JSON download works
- [ ] Synopsis JSON download works
- [ ] Intelligence PDF job completes
- [ ] Forensic chat answers questions after generate
- [ ] Suggested questions populate; clear chat works

## Entity Lens

- [ ] Load live entity map returns profiles
- [ ] Search filters entities
- [ ] Entity detail shows aliases + category tables

## ML Analytics

- [ ] Top entities tables appear after generate
- [ ] DBSCAN clusters and Isolation Forest anomalies appear

## Config

- [ ] Secrets loaded from `config/secrets.toml` (legacy `.streamlit/secrets.toml` fallback still works)
