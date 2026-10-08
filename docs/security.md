# Security Baseline (Phase 23)

## Enforced in-app

### Authentication
- Password hashing: bcrypt via passlib. No plaintext, no reversible encoding.
- Password policy: minimum length enforced by Pydantic.
- JWT: HS256, 24h expiry, secret read from `.env` only.
- Startup guard: refuses to start with APP_ENV=production when the JWT secret
  is still the default value or shorter than 32 characters.

### Authorization
- Protected routes use the `get_current_user` dependency.
- Cross-user access returns 404 (not 403) to avoid existence disclosure.

### Input handling
- SQL injection: all queries use SQLAlchemy parameter binding.
- Body size: requests over MAX_BODY_BYTES are rejected with 413.
- Forbidden patterns (eval, exec, subprocess, os.system, pickle.loads) do not
  appear in app/. `scripts/check_security_baseline.py` verifies this.

### HTTP hardening
- CORS: strict allowlist from CORS_ORIGINS.
- TrustedHost: unknown Host headers rejected.
- Security headers on every response: X-Content-Type-Options, X-Frame-Options,
  Referrer-Policy, Permissions-Policy, COOP, CORP.
- HSTS: sent only when HTTPS_ONLY=true.

### Rate limiting
- In-process token bucket, per (client-IP, group).
- Groups: auth (strictest), heavy, default.
- Over-limit responses are 429 with Retry-After and a structured error body.
- /api/health, /api/docs, /api/openapi.json exempted.

## NOT enforced in-app (deployment responsibility)

- HTTPS/TLS: terminate at a reverse proxy and set HTTPS_ONLY=true.
- Trusting X-Forwarded-For: the limiter uses the direct peer IP.
- WAF / DDoS: hosting layer.
- Distributed rate limiting: multi-worker deployments need a shared limiter.
- CSP: the backend serves JSON only; CSP belongs to the frontend host.
- Dependency patching: pip-audit reports; updates are made deliberately.

## Dependency CVEs (as of Phase 23)

`pip-audit` was run after upgrading FastAPI (0.115.0 -> 0.142.4),
python-dotenv (1.0.1 -> 1.2.2), and python-jose (3.3.0 -> 3.4.0).
Starlette's 7 CVEs and python-dotenv's CVE are resolved by those upgrades.

Two residual CVEs remain, both transitive dependencies of the JWT stack
with no upstream fix available:

- python-jose 3.4.0 - GHSA-3qf3-8w2g-rqmx (no fix version listed)
- ecdsa 0.19.2 - PYSEC-2026-1325 (transitive from python-jose)

Migration to `pyjwt` would eliminate both but is deferred: it requires
rewriting the token encode/decode layer and re-running the auth test
suite. Recorded here so the assessment is honest.

Final CVE status (Phase 23 complete): migrated from python-jose to PyJWT,
then upgraded PyJWT to 2.15.0 to clear its transitive CVEs. Final pip-audit
output: 0 known vulnerabilities. The JWT layer is unchanged and the full
auth test suite passes.

Path: 13 CVEs (python-jose + pyasn1 + ecdsa + starlette + python-dotenv)
     -> 6 -> 2 -> 0.
