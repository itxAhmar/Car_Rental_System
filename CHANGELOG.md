# Changelog

## 1.1.0 — 2026-12-18 (GitHub audit Phase 1)
- Removed hardcoded Flask secret key: `SECRET_KEY` from environment,
  random per-process fallback, required in production.
- Removed default admin account/known password: first admin is created
  only from `ADMIN_EMAIL`/`ADMIN_PASSWORD`; demo credentials removed
  from the login page and README.
- Logout, cancellation and all admin mutations are POST-only with CSRF
  protection on every form.
- Availability calculated from booking date ranges with transactional
  overlap prevention (adjacent ranges allowed); `is_available` is now
  only an admin enable/disable switch.
- Debug mode off unless `FLASK_DEBUG=1`; password minimum length 8;
  validated admin car input; added `.gitignore`.
- Added pytest suite (overlap, adjacent, cancel, concurrency, CSRF,
  POST-only logout); CI workflow prepared (pending GitHub App
  `workflows` permission to push `.github/workflows/ci.yml`).

## 1.0.0
- Initial LuxeDrive car rental app.
