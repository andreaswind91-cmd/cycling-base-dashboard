# Andreas' Base-Træningsdashboard (GitHub Pages + Intervals.icu)

Statisk webapp til 12-ugers aerob base-træning, som automatisk synkroniseres med **Intervals.icu** via GitHub Actions og hostes på **GitHub Pages**.

## Opsætning på GitHub (2 minutter)

1. **Tilføj din API-nøgle som Secret:**
   - Gå til **Settings → Secrets and variables → Actions → New repository secret**
   - Navn: `INTERVALS_API_KEY`
   - Værdi: din Intervals.icu API-nøgle
2. **Aktivér GitHub Pages:**
   - Gå til **Settings → Pages**
   - Under *Build and deployment*, vælg **Deploy from a branch**
   - Vælg branch `main` og mappen `/docs` → klik **Save**
3. **Kør lokalt i Antigravity:**
   ```bash
   git clone https://github.com/andreaswind91-cmd/cycling-base-dashboard.git
   ```

Herefter opdateres `docs/data.json` automatisk hver 6. time (eller når du trykker *Run workflow* under fanen **Actions**).
