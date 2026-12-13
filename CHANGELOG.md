# Changelog for LANshark Django Project Copier Template

All notable changes to this project are documented in this file.

## Next Release

## 2026-12-12: Release-2026.12.12.02

- Publish reusable apps to PyPI with signed attestations (PEP 740, #106): the
  generated `release.yml` now uses `pypa/gh-action-pypi-publish` instead of
  `uv publish`, and builds in a separate job without publishing permissions.
  The trusted publisher setup on PyPI is unchanged. The generated README notes
  that a local `publish` doesn't create attestations.
- Set `readme` in the generated reusable app's `pyproject.toml`, so its PyPI
  page shows the README instead of a blank description.

## 2026-12-12: Release-2026.12.12.01

- Update pinned versions in generated projects: Mailpit v1.31 to v1.35,
  Vector 0.60.0 to 0.63.0, VictoriaLogs v1.53.0 to v1.56.0, `setup-uv`
  v10.4.0 to v10.4.2, and the djLint (v1.54.8) and ruff (v0.17.7)
  pre-commit hooks. If you run the VictoriaLogs stack, back up its data
  volume before upgrading; only a fresh install was tested.
- Remove the `uv` and `docker` entries from this repo's `dependabot.yml`.
  Both kept failing on their weekly runs because the repo has no root Python
  manifest and the template's Dockerfile has a Copier-templated path that
  Dependabot can't read. Dependabot now only updates the GitHub Actions in
  `.github/workflows/`, still weekly.
- Run this repo's `pre-commit-autoupdate.yml` weekly (Mondays, 02:15 UTC)
  instead of nightly, and stop it overlapping with Dependabot:
  `update_action_pins.py` now only bumps actions in
  `template/.github/workflows/`. The job also updates this repo's own
  `.pre-commit-config.yaml`, which nothing kept current before.
- Fix the `setup-uv` "No file matched" cache warning in this repo's
  workflows: `test-template.yml` now keys its uv cache on
  `template/pyproject.toml.jinja`, so it refreshes when the template's
  dependencies change, and `pre-commit-autoupdate.yml` no longer caches.
- `test-template.yml`'s "Validate vector.yaml" step now runs the Vector image
  pinned in the rendered `docker-compose.vector.yml` instead of its own
  hardcoded copy of the version, so a bump to the template is what CI tests.
- `pre-commit-autoupdate.yml` now also bumps the Docker images pinned to a
  specific release in the template's compose files (currently Mailpit,
  Vector, and VictoriaLogs), via a new `update_image_pins.py`. It stays
  within each image's major version; `redis`, `caddy`, and `node` major
  versions, and the Postgres and Python choices, are still updated by hand.

## 2026-11-28: Release-2026.11.28.03

- Add an `all-checks` job to this repo's `test-template.yml` that depends
  on both matrix jobs (`render-and-test`, `render-and-test-app`) and fails
  unless every matrix entry succeeded. It is the single required status
  check in the `main` ruleset, so pull requests (including
  `gh pr merge --auto`) can't merge until the whole template matrix passes,
  and matrix entries can be added or removed without editing the ruleset.

## 2026-11-28: Release-2026.11.28.02

- Fix `copier update` for generated projects: the template now renders a
  `.copier-answers.yml` (`template/{{ _copier_conf.answers_file }}.jinja`)
  recording the template source, version, and answers. Previously no
  answers file was written, so `copier update` could not run on any
  generated project. Projects generated before this release need the file
  created by hand once (see README, "Updating an existing generated
  project"). New CI step asserts every rendered project has the file.

## 2026-11-28: Release-2026.11.28.01

- **Breaking:** remove the document-first AI-development scaffold from the
  generated project; it now lives in the separate agent-copier-template
  Copier template (`gh:lanshark/agent-copier-template`), which works on any
  project. Removed `AGENTS.md`, `CLAUDE.md`,
  `docs/vision.md`, `docs/adr/`, `features/` (`_template/` and
  `ai-driven-development/`), the `.agents/skills` and `.claude/skills`
  symlinks, the `new-feature` recipe from all four Makefile/Justfile
  variants, and `_preserve_symlinks` from `copier.yml`.
  `docs/architecture.md` keeps its Django content but drops the AI layout
  entries and the Development Flow, Feature Folder Convention, and ADR
  Convention sections in favour of agent-copier-template's
  `docs/ai/workflow.md`.
  Module-level `AGENTS.md` files are unchanged. Projects already generated
  from this template should apply agent-copier-template **before** running
  `copier update`, otherwise the update deletes their unmodified root
  `AGENTS.md`, `CLAUDE.md`, and feature scaffolding. README now documents
  pairing the two templates.

- Update pinned pre-commit hook versions in the generated project's
  `.pre-commit-config.yaml` — `djlint/djLint` `v1.49.3` → `v1.54.2`,
  `astral-sh/ruff-pre-commit` `v0.17.3` → `v0.17.6` — and pinned GitHub
  Actions versions: `astral-sh/setup-uv` `v10.3.3` → `v10.4.0` (this
  repo's `test-template.yml` and `pre-commit-autoupdate.yml`, and the
  generated `ci.yml` variants, `pre-commit-autoupdate.yml`, and
  `release.yml`), `peter-evans/create-pull-request` `v8.1.1` → `v8.1.3`
  (this repo's and the generated `pre-commit-autoupdate.yml`), and
  `docker/login-action` `v4.7.0` → `v4.8.0` (generated `build.yml`).
  From the automated dependency-update PRs #93 and #95.

## 2026-11-02: Release-2026.11.02.01

- Add a `use_mkdocs` question (default `false`, no `project_type`
  restriction — both `full_project` and `reusable_app` already generate
  `docs/vision.md`, `docs/architecture.md`, and `docs/adr/`) that adds
  MkDocs: the `mkdocs` dev dependency, a minimal `mkdocs.yml` (no explicit
  `nav:` on purpose — new ADRs show up automatically from the file tree),
  `site/` added to `.gitignore`, and `docs-serve`/`docs-build` recipes in
  all four Makefile/Justfile variants. Verified by rendering both
  `project_type`s with both task runners, installing deps, and running
  `mkdocs build --strict` (and the `make`/`just docs-build` recipes
  directly) — confirms it discovers `vision.md`, `architecture.md`, and
  `adr/0001-template.md` with no broken links. New `with-mkdocs` (full
  project) and `app-mkdocs` (reusable app) CI matrix entries, each running
  `mkdocs build --strict`.

- Add a `use_feature_flags` question (`full_project` only, default `false`)
  that wires in `django-waffle` for feature flags (flags/switches/samples,
  managed through the admin UI) — `"waffle"` in `INSTALLED_APPS`,
  `"waffle.middleware.WaffleMiddleware"` in `MIDDLEWARE`, and the
  `django-waffle` dependency. No extra settings needed: an undefined flag
  evaluates to off everywhere by default. New `with-feature-flags` CI
  matrix entry; also added `with-feature-flags-django-6.1` since
  django-waffle 5.0.0's own PyPI classifiers only list Django up through
  5.2 — verified directly (rendered, migrated, ran the full test suite,
  `ruff`/`pyright`/`manage.py check --deploy`) that it works fine against
  6.1 anyway, and confirmed Flag/Switch/Sample all auto-register in
  `admin.site`.

- Add a standalone `docker-compose.victorialogs.yml`, generated when the new
  `use_victorialogs` question (only asked once `use_log_shipping` is set,
  default `false`) is true — a dedicated toggle rather than reusing
  `use_log_shipping`, since most projects only ship logs and should never
  get this file generated into them at all; it's for whichever single
  project stands up the shared log host. This is the centralized log store
  Vector ships to, not previously generated at all; meant to be started on
  exactly one dedicated log host for a whole fleet (`docker compose -f
  docker-compose.victorialogs.yml up -d`), with the same distinct
  Compose-project-name treatment as the other standalone stacks so
  `--remove-orphans` elsewhere can't remove it. Binds to `127.0.0.1` only
  by default, since VictoriaLogs has no authentication of its own —
  reaching it from other hosts needs a reverse proxy with TLS and auth in
  front (Caddy, the same way `docker-compose.caddy.yml` fronts this
  project's own `web`), documented rather than automated, since that's a
  real security decision for whoever operates the log host to make. New
  CI step validates it via `docker compose config`. Verified beyond that,
  live: started the real container, confirmed `/health` and the `vmui` UI
  respond, and round-tripped a log line through the Elasticsearch-protocol
  `_bulk` ingest endpoint and the LogsQL query API — the same wire format
  Vector's sink uses — to confirm actual interoperability, not just that
  the compose file parses

- Add a `DOCKER_SOCK` env var override for `docker-compose.vector.yml`'s
  socket mount, and document that Vector runs under Podman. Verified
  directly, not just inferred: started Podman's rootless API socket
  locally, mounted it into the `timberio/vector` image at the path Vector
  expects, and confirmed its `docker_logs` source discovered and streamed
  logs from a real running container. Podman's rootless socket isn't at
  `/var/run/docker.sock` by default, though (usually
  `/run/user/<uid>/podman/podman.sock`), so `${DOCKER_SOCK:-/var/run/docker.sock}`
  — Compose's own variable substitution, read from `.env`, resolved before
  any container starts — lets the host side of that mount be overridden;
  `DOCKER_SOCK` is left unset (defaulting to the Docker path) and is never
  passed into the container, since only the host-side mount target needs
  it. Re-verified end-to-end with the override set: ran the actual
  rendered `docker-compose.vector.yml` via `podman compose up` against the
  real Podman socket and confirmed Vector's logs showed the exact
  `container_id` of a test container, not just that `docker compose
  config` resolves the substitution correctly

- Move Vector into its own standalone `docker-compose.vector.yml`, started
  independently of `docker-compose.yml` (`docker compose -f
  docker-compose.vector.yml up -d`), rather than as a `vector` service
  embedded in the project's own compose file — the same treatment Caddy
  got in a companion change, applied for the same reason: one Vector
  instance per host is meant to be shared across however many projects
  generated from this template also need log shipping (already documented
  that way), and it needs its own Compose project name
  (`name: vector`) so `docker compose up --remove-orphans` on the
  application stack can't remove it. Unlike Caddy, no shared network is
  needed — Vector reads the host's Docker socket directly, not any
  container by name, so there's nothing for it to reach. New CI step
  validates `docker-compose.vector.yml` via `docker compose config`. Also
  fixes the same pre-existing, unrelated `mailpit` healthcheck bug
  (missing `"CMD"` prefix) the Caddy change found, since this branched
  from `main` before that fix had landed — verified against the real
  Docker Compose V2 plugin, not just podman-compose, same as before
- Document how to remove the legacy Caddy proxy and migrate its persistent
  volumes when upgrading to the standalone Caddy Compose stack.
- Give the standalone Caddy Compose stack its own project name so application
  `--remove-orphans` cleanup cannot stop the shared proxy.
- Document creating the external `caddy_net` before the Quickstart's first
  `docker compose up` when Caddy is enabled.
- Add a `use_error_tracking` question (full_project only, default `false`)
  wiring error tracking via the standard `sentry-sdk`. Step 4 of 4 — last of
  the observability/ops steps that started with #63's structured logging,
  #64's Caddy reverse proxy, and #65's Vector/VictoriaLogs log shipping.
  Provider-neutral by design (named/worded that way after review, not just
  `use_bugsink`): `ERROR_TRACKING_DSN` works against Sentry itself or any
  Sentry-protocol-compatible self-hosted alternative (BugSink, GlitchTip) —
  just a DSN, no code changes either way, since the integrations used
  (`DjangoIntegration`, optionally `RqIntegration`) and the deliberately
  default `send_default_pii=False` are all plain, portable `sentry-sdk`
  usage with no BugSink-specific behavior. `sentry_sdk.init(dsn=
  config("ERROR_TRACKING_DSN"), integrations=[DjangoIntegration(){% if use_redis %},
  RqIntegration(){% endif %}])` only runs in `prod.py`, mirroring
  `email_provider`'s prod-only pattern — no point reporting local dev noise,
  and the dev/test settings modules never import `sentry_sdk` at all.
  Instead of PII capture, `config/logging.py` (converted to `.jinja`, since
  this is its first conditional content) tags every event with the same
  `request_id` structlog's `RequestContextMiddleware` binds, and
  `apps/<app>/auth.py`'s `JWTAuth` tags the signed-in user's id — so an
  error-tracking event and its correlated log lines share an id without
  opting into PII capture. `RqIntegration` is added alongside
  `DjangoIntegration` when `use_redis`, so RQ task failures (not just web
  request exceptions) get captured too. New CI matrix entry
  `with-error-tracking`, validated via the existing prod-settings
  `manage.py check` pattern (dummy DSN). GitHub Copilot's PR review caught a
  real gap: the example `django-tasks` job bound `request_id` to structlog's
  context but never tagged the error-tracking scope with it, so an exception
  inside an RQ worker (captured by `RqIntegration` automatically) would
  reach BugSink/Sentry without the `request_id` tag that ties it back to the
  request that enqueued it — unlike the web-request path, which already
  tagged both. Fixed (`apps/<app>/tasks.py` converted to `.jinja`, since
  this is its first conditional content), and backed by a new
  `test_error_tracking.py` (only generated when `use_error_tracking`) that
  initializes `sentry_sdk` with a capturing `Transport` test double and
  asserts `request_id` actually lands on a captured event — for both the
  task path (the gap just fixed) and the middleware path (proving the
  existing tagging isn't just a no-op that happens not to crash, which is
  all the pre-existing request-id tests in `test_views.py` prove, since
  they run without `sentry_sdk` ever being initialized)

- Add a `use_log_shipping` question (full_project only, default `false`)
  wiring Vector to ship container logs to a centralized VictoriaLogs
  instance. Step 3 of 4 toward observability/ops for the generated
  full_project (follows #63's structured logging and #64's Caddy reverse
  proxy; BugSink error tracking is last). New `vector.yaml` (new `vector`
  service in `docker-compose.yml`, mounting the host's Docker socket
  read-only): a `docker_logs` source, a `remap` transform tagging
  `host`/`project`/`service`/`env`, and an `elasticsearch`-protocol sink
  pointed at `${VICTORIALOGS_ENDPOINT}` with basic auth and a disk buffer
  (survives a network/log-host outage). When `use_caddy` is also set, a
  second `remap` transform reshapes Caddy's access-log fields before the
  sink. Deliberately configured via env vars
  (`VICTORIALOGS_ENDPOINT`/`_USER`/`_PASSWORD`) rather than at generation
  time, unlike `domain_name` for Caddy — a centralized log store is
  typically shared across more than one project and can move independently
  of any one of them. Sets `VECTOR_DANGEROUSLY_ALLOW_ENV_VAR_INTERPOLATION:
  "true"` on the `vector` service — found by actually running `vector
  validate`, not just reading the config format docs: Vector now refuses
  `${VAR}` interpolation in config files unless explicitly opted in, so
  without this the sink's endpoint/auth fields would resolve to the literal,
  unexpanded string `${VICTORIALOGS_ENDPOINT}` and fail with an invalid-URI
  error. New CI matrix entries `with-log-shipping` and
  `with-log-shipping-caddy` (exercises the Caddy-aware transform), validated
  via `vector validate --no-environment` (skips the live Docker-socket and
  endpoint health checks; no real VictoriaLogs instance or docker.sock mount
  in CI). GitHub Copilot's PR review caught three further correctness
  issues in `vector.yaml`'s VRL, all fixed on the same PR before merge: the
  `parse` transform's `merge!(., parsed)` now only runs when the parsed
  JSON is actually an object (`is_object(parsed)`) — a log line that's
  valid-but-non-object JSON (e.g. a bare `42` or `["x"]`) would otherwise
  abort the transform and forward the event untagged; `.level =
  upcase(...)` moved out of the `use_caddy`-only block so level
  normalization (structlog's lowercase `info`/`error` etc.) applies whether
  or not Caddy is enabled, instead of silently breaking the documented
  `level:ERROR` query for the plain `use_log_shipping=true` case; and
  `.host` now reads an optional `HOST_HOSTNAME` env var before falling back
  to `get_hostname!()`, since that function returns the Vector *container's*
  hostname (its container ID) — not the Docker host's — making it useless
  for telling hosts apart in the multi-host setup this feature exists for,
  and liable to change on every container recreation

- Add a `use_caddy` question (full_project only, default `false`) and, when
  true, a `domain_name` question, wiring Caddy as a reverse proxy with
  automatic HTTPS (Let's Encrypt). Step 2 of 4 toward observability/ops for
  the generated full_project (follows #63's structured logging; Vector/
  VictoriaLogs shipping and BugSink error tracking are next). New
  `Caddyfile` (JSON logs on stdout, `log_append request_id
  {http.request.uuid}` so proxy and app logs correlate via the same
  `request_id` field `config/logging.py` already uses). `prod.py` sets
  `SECURE_PROXY_SSL_HEADER` (without it, `SECURE_SSL_REDIRECT` would
  redirect-loop, since Caddy talks to gunicorn/uvicorn over plain HTTP
  internally) and `CSRF_TRUSTED_ORIGINS`. `.env.example`'s
  `DJANGO_ALLOWED_HOSTS` includes `domain_name` when set. New CI matrix
  entry `with-caddy`, validated via `caddy validate` (no real ACME in CI).
  **Updated after the initial design**: Caddy moved into its own standalone
  `docker-compose.caddy.yml`, started independently of `docker-compose.yml`
  (`docker network create caddy_net` once per host, then `docker compose -f
  docker-compose.caddy.yml up -d`) rather than as a `caddy` service embedded
  in the project's own compose file. This lets one Caddy instance front
  multiple projects generated from this template on the same host, sharing
  the external `caddy_net` network — the same "one shared instance per
  host" shape Vector already uses for VictoriaLogs shipping, documented
  with the same caveat (only start `docker-compose.caddy.yml` from *one*
  project if you deploy more than one on a host). `web` gets a fixed
  `container_name: {{ project_slug }}-web` and joins `caddy_net` (plus
  `default`, explicitly — Compose doesn't auto-attach a service to the
  implicit default network once any other top-level network is declared);
  the Caddyfile's `reverse_proxy` target changed to match, since the bare
  name `web` would collide with every other project's `web` service on a
  shared network. `web` still stops publishing `8000:8000` directly when
  `use_caddy` (`docker-compose.override.yml.example` republishes it for
  local dev instead, since Caddy's automatic HTTPS needs a real public
  domain and inbound 80/443 that don't exist on a dev machine — it just
  retries ACME harmlessly in the background there). New CI step validates
  both compose files via `docker compose config` (a gap that existed from
  the start — no matrix entry had ever actually resolved the generated
  project's own compose files; this is also where the missing explicit
  `default` network declaration was caught, via `docker compose config`
  actually failing before the fix). That new step also caught a second,
  genuinely pre-existing and unrelated bug once run against real Docker
  Compose V2 in CI (podman-compose, used for local verification, doesn't
  enforce this): `mailpit`'s healthcheck `test: ["/mailpit", "readyz"]` is
  missing the required `"CMD"` prefix — fixed to `["CMD", "/mailpit",
  "readyz"]`. This has nothing to do with Caddy; it's been wrong since
  `mailpit` was first added, just never caught because no CI step had ever
  resolved the generated project's own `docker-compose.yml` before now

- Add structured JSON logging to the generated full_project, via `structlog`
  (new unconditional dependency — no copier toggle, since it has no downside
  and later log-shipping/error-tracking steps assume JSON-on-stdout as their
  input). `config/logging.py` (new) provides `RequestContextMiddleware`
  (works under both WSGI and ASGI), which binds a `request_id` to
  structlog's context for the life of a request — honoring an incoming
  `X-Request-ID` header when it looks valid (e.g. set by a future reverse
  proxy), otherwise generating one, and echoing it back on the response.
  `config/settings/base.py` wires `structlog.configure(...)` plus a
  `LOGGING` dict so Django, gunicorn, and the RQ worker all emit the same
  JSON shape (new `LOG_LEVEL` env var, default `INFO`). `JWTAuth.authenticate`
  (when `use_shinobi`) binds `user_id` once a user's resolved. The example
  `django-tasks` job (`apps/<app>/tasks.py`) now accepts an optional
  `request_id` parameter and binds it before logging, demonstrating
  request-to-task log correlation; `api.py`'s example endpoint passes
  `request.request_id` through to it. This is a deliberate simplification
  of fully-automatic context propagation into task workers (which would
  need reaching into `django-tasks` internals to intercept `.enqueue()` the
  way a `django-huey` wrapper could) — callers pass `request_id` explicitly
  instead. First of four planned steps (structured logging, Caddy reverse
  proxy, Vector/VictoriaLogs log shipping, BugSink error tracking)
- Add djLint (`djlint/djLint` `v1.47.0`, `django` profile) to pre-commit in
  both this repo and the generated project, running `djlint-reformat-django`
  (formatter) and `djlint-django` (linter). The generated project gets
  `djlint` as a dev dependency and a `[tool.djlint]` section in
  `pyproject.toml` (`profile = "django"`, `indent = 4`); `make`/`just` `lint`
  now also runs `djlint . --lint` and `format` runs `djlint . --reformat`, for
  both project types. Generated HTML templates (`base.html`, `index.html`,
  reusable_app's `example.html`) are reformatted to djLint's 4-space output,
  and `base.html` gains a `<meta name="description">` to satisfy rule H030, so
  a freshly rendered project passes on its first commit. The root
  `.editorconfig` now uses 4-space indents for HTML (djLint honors
  `.editorconfig`, which previously forced 2 spaces). `test-template.yml` adds
  a djLint lint + format-check step to both matrix jobs. The nightly
  `pre-commit autoupdate` workflow keeps the djLint rev current. Verified by
  rendering five variants (defaults, vite+allauth, allauth+username+justfile,
  reusable_app with Makefile and Justfile) and running `pre-commit run
  --all-files`, `lint`, and `format` clean in each
- Rename the generated project's CI `pre-commit` step (both `ci.yml` variants)
  to `Run pre-commit (ruff + pyright + djlint)` now that djLint runs there
- Standardize YAML on double quotes (single quotes only where the string
  contains a double quote) for both this repo and generated projects: add the
  rule to `AGENTS.md` (which the generated project's `AGENTS.md` includes), add
  a `yamllint` (`v1.38.0`) pre-commit hook with a `.yamllint.yaml` that
  enables only the `quoted-strings` rule (`quote-type: double`,
  `check-keys: true`, `allow-quoted-quotes: true`), and convert `copier.yml`'s
  single-quoted keys and values to double quotes (parsed content unchanged).
  `.yml.jinja` sources aren't valid YAML until rendered, so yamllint checks
  them in the generated project. Verified across four rendered variants with
  `pre-commit run --all-files`
- Re-indent all YAML (this repo, `copier.yml`, and every YAML template the
  generated project receives) to 4 spaces, with keys inside a list item
  aligned 2 after the dash, and enforce it with yamllint's `indentation` rule
  (`spaces: 4`, `indent-sequences: true`). Block-scalar contents (`run: |`
  scripts, `>-` help text) keep their internal relative indentation. Parsed
  content is unchanged for every repo YAML file and for every YAML file
  rendered across six template variants; `pre-commit run --all-files` passes
  in the repo and in rendered projects
- Add a `task_backend` choice (`rq`, default; `huey`), asked only when
  `use_redis` is true, as the first step of adding `django-huey` as an
  alternative to `django-tasks`/`django-tasks-rq`. This step only wires up
  the new question and its dependency fork in `pyproject.toml`: `django-huey`
  is added alongside the existing `django-tasks`/`redis` dependencies (not
  instead of them) when `task_backend=huey`, since `apps/<app>/tasks.py` and
  `api.py` still use django-tasks' `@task()`/`.enqueue()` API until that fork
  lands in a later step; `django-tasks-rq` itself is still skipped since
  nothing imports it on the huey path. Settings, task/view code, the worker
  command, and CI coverage follow in later steps. Verified by rendering
  `task_backend=rq`, `task_backend=huey`, `use_redis=false`, and the
  all-defaults case, and confirming each `pyproject.toml` parses as valid
  TOML with the expected dependency set
- Fork `config/settings/base.py`'s `INSTALLED_APPS` and task-queue settings
  on `task_backend` (step 2 of django-huey support): `task_backend=huey`
  adds `django_huey` to `INSTALLED_APPS` alongside `django_tasks` (not
  instead of it, for the same preparatory reason as the `pyproject.toml`
  fork above — `django_tasks` harmlessly falls back to its default
  `ImmediateBackend` since no `TASKS` setting is defined on this path) and
  configures `DJANGO_HUEY` with a Redis-backed queue, explicitly pinning
  `"immediate": False` so dev/test/prod all queue through Redis rather than
  falling back to django-huey's `settings.DEBUG`-based default. `apps/<app>/
  tasks.py` and `api.py` are updated in the next step. Verified by rendering
  all four `task_backend`/`use_redis` combinations: `manage.py check` and
  `ruff check`/`ruff format --check` now pass clean for all four, including
  `huey` (previously a `ModuleNotFoundError` on `django_tasks`, caught after
  this PR had already been opened — fixed by keeping `django_tasks`/
  `django-tasks` installed in both this and the prior step rather than
  leaving a broken intermediate state); confirmed `DJANGO_HUEY` configures a
  real `huey.RedisHuey` instance via `django_huey.get_queue("default")`
- Fork `apps/<app>/tasks.py`, `api.py`, and the error-tracking test on
  `task_backend` (step 3 of django-huey support, closing the gap the prior
  two steps left open): `task_backend=huey` now uses `@db_task()`/direct-call
  enqueue from `django_huey` instead of `@task()`/`.enqueue()` from
  `django_tasks`, and `tasks.py` gains a second example,
  `example_periodic_task`, using `@db_periodic_task(crontab(minute="*/15"))`
  — Huey's built-in periodic/cron support, which django-tasks has no
  equivalent for (the design's agreed-on scope addition). The
  `test_error_tracking.py` test (`use_error_tracking=true`) now calls
  `.call_local()` instead of `.call()` to invoke the task function directly
  on the huey path. Since `tasks.py`/`api.py` no longer import `django_tasks`
  at all when `task_backend=huey`, this step also removes the "install both"
  shim from the `pyproject.toml`/`INSTALLED_APPS` forks added in steps 1–2 —
  `django-tasks`/`django_tasks` and `django-huey`/`django_huey` are an
  either/or choice again, as originally intended once this gap closed.
  Renamed `config/settings/test.py` to `test.py.jinja` and forked it too:
  it previously only overrode `TASKS` to force the immediate/no-Redis
  backend for tests, which does nothing for huey (which reads `DJANGO_HUEY`,
  not `TASKS`) — found by inspection, not a failing test, since no generated
  test exercised the real enqueue path. Fixed by overriding `DJANGO_HUEY`
  with `"immediate": True` on the huey path instead, and verified by
  stopping the real Redis service entirely and confirming
  `apps/<app>/tests/test_api.py` and `test_error_tracking.py` still pass.
  Also fixed a `pyright` `reportAttributeAccessIssue` on `api.py`'s huey
  branch: huey's direct-call `__call__` is typed `Result | None` (`None`
  only if results-storage were disabled, which `DJANGO_HUEY` never does
  here), so accessing `.id` needed an explicit `assert result is not None`.
  Verified by rendering `task_backend=huey` alone and combined with
  `use_error_tracking=true`/`use_shinobi=true` (and the existing `rq`/
  `use_redis=false`/defaults cases, to confirm no regression): `manage.py
  check`, `ruff check`/`ruff format --check`, `pyright`, and the full
  `pytest` suite (12 passed on the plain cases, 14 on the full combo) all
  pass clean on every variant; additionally proved the huey path end-to-end
  by hand — enqueuing `example_background_task` against the real Redis
  service, confirming `pending_count() == 1` before a manual dequeue+execute
  (matching what the `djangohuey` consumer does), and confirming
  `example_periodic_task` registers in Huey's task registry with a crontab
  schedule attached
- Fix a `request_id` leak in `example_background_task` found by GitHub
  Copilot's review of the step-3 PR above: `structlog.contextvars.
  bind_contextvars()` binds `request_id` but never unbinds it, and a worker
  handles many tasks in sequence over its lifetime (this is most visible on
  the huey path, where `example_periodic_task` passes no `request_id` at
  all and would log whatever ID a prior task on the same worker left
  behind). Fixed by switching to `structlog.contextvars.bound_contextvars()`
  — a context manager that unbinds (or restores the previous value) in a
  `finally` block, so it's correct even if the task raises — applied
  unconditionally, since the leak risk isn't actually backend-specific.
  Added a new, unconditional `test_tasks.py` asserting two sequential calls
  to `example_background_task` (the second with no `request_id`) leave no
  `request_id` in `structlog.contextvars.get_contextvars()` afterwards;
  confirmed this test fails against the old `bind_contextvars`-only pattern
  before passing against the fix. Verified by re-rendering and re-running
  `manage.py check`, `ruff`, `ruff format`, `pyright`, and the full `pytest`
  suite (now 13/13 and 15/15 respectively) across all four
  `task_backend`/`use_redis` combinations
- Fork the `worker` service's `command` in `docker-compose.yml` on
  `task_backend` (step 4 of django-huey support, the last of the originally
  planned steps): `huey` runs `manage.py djangohuey --queue default`
  instead of `rqworker`. `manage.py djangohuey` also runs Huey's scheduler
  (for `@db_periodic_task`) and autoloads `tasks.py` by default, so no extra
  flags are needed. Added CI matrix entries `with-huey` and
  `with-error-tracking-huey` (named to match the existing
  `with-error-tracking-*` prefix so the existing "Check prod settings" CI
  step, gated on that prefix, picks it up too) and updated
  `docs/architecture.md` to describe the huey backend, its periodic-task
  support, and its `HueyIntegration` (see next bullet) — and to skip the
  Django 6.1 `TASKS`-setting-collision caveat, which only applies to the
  `django-tasks`/RQ path (huey reads `DJANGO_HUEY`, not `TASKS`, so there's
  no collision with Django's own built-in `django.tasks` framework).
  Also fixed a double-space rendering artifact in the error-tracking
  bullet's `{% if %}` line split, pre-existing but touched by this change,
  by keeping the whole bullet on one source line like the rest of the file
  already does elsewhere.
- Fix a real crash found while adding the `with-error-tracking-huey` CI
  entry above: `config/settings/prod.py`'s `from sentry_sdk.integrations.rq
  import RqIntegration` was gated only on `use_redis`, not `task_backend`,
  but the `rq` package itself isn't installed on the huey path (only
  `redis`, `huey`, and `django-huey` are) — and `sentry_sdk.integrations.rq`
  raises `DidNotEnable` at *import time* if `rq` isn't installed, crashing
  `manage.py check`/startup under `config.settings.prod` for
  `task_backend=huey` + `use_error_tracking=true`. Reproduced the crash
  locally before fixing it. Fixed by forking the import and the
  `integrations=[...]` list on `task_backend`, using `HueyIntegration`
  instead (confirmed it exists in the installed `sentry-sdk` package).
  Verified by re-running `manage.py check` under `config.settings.prod`
  with realistic dummy env vars (the same check CI's "Check prod settings"
  step runs) for `huey`+error-tracking, `rq`+error-tracking, and
  `use_redis=false`+error-tracking — all pass clean, and the huey case no
  longer crashes
- Add a `use_strawberry` toggle (default `false`), asked only for
  `project_type == 'full_project'`, as the first step of adding Strawberry
  GraphQL as a sibling to django-shinobi (not a mutually-exclusive
  alternative — both can be enabled together, since they mount on separate
  URL paths and will share the same JWT auth). This step only wires up the
  new question and its `pyproject.toml` dependency fork
  (`strawberry-graphql[django]`); the `pyjwt` dependency, previously gated
  on `use_shinobi` alone, is now gated on `use_shinobi or use_strawberry`
  since Strawberry's auth will need it too once that fork lands.
  `auth.py`/`schema.py`/`urls.py`/CI/docs follow in later steps. Verified
  by rendering `use_strawberry=true` alone, combined with `use_shinobi`
  true and false, the all-defaults case, and `project_type=reusable_app`
  (confirming it's unaffected, since this feature is full_project-only),
  and confirming each `pyproject.toml` parses as valid TOML with the
  expected dependency set
- Refactor `apps/<app>/auth.py` to share JWT verification between
  django-shinobi and Strawberry (step 2 of Strawberry GraphQL support):
  extracted `_authenticate_bearer_token(request, token)` out of `JWTAuth`
  into its own function, and added `IsAuthenticated(BasePermission)` for
  Strawberry (attach with `@strawberry.field(permission_classes=
  [IsAuthenticated])`) that calls the same helper — so there's exactly one
  place that defines what a valid access token looks like, rather than two
  implementations that could drift apart once both frameworks are
  installable together. Renamed the file's own `{% if use_shinobi %}`
  filename guard to `{% if use_shinobi or use_strawberry %}` so it still
  generates when only `use_strawberry` is on.
  Also fixed three settings/infra gaps found while verifying a
  `use_strawberry`-only render actually boots: `config/settings/base.py`'s
  `JWT_SIGNING_KEY`/`JWT_ACCESS_TOKEN_LIFETIME_MIN`/
  `JWT_REFRESH_TOKEN_LIFETIME_DAYS` settings, `.env.example`'s JWT block,
  and the generated project's own `ci.yml`'s `JWT_SIGNING_KEY` env var were
  all still gated on `use_shinobi` alone — meaning `_make_token()` would
  raise `AttributeError` (no default, read via `config()` with no
  fallback) on a strawberry-only project before this fix. Reproduced the
  crash locally, then fixed all three gates to `use_shinobi or
  use_strawberry`.
  Verified by rendering all four `use_shinobi`/`use_strawberry`
  combinations plus `project_type=reusable_app` (confirmed unaffected):
  `manage.py check`, `ruff`, `ruff format`, `pyright`, and the full
  `pytest` suite all pass clean on every variant, and directly exercised
  `_authenticate_bearer_token`/`IsAuthenticated` against a real minted JWT
  (via `make_access_token`) and a real Postgres-backed user — valid token
  authenticates and sets `request.user`, a tampered token and a missing
  `Authorization` header are both correctly rejected
- Fix a case-sensitivity/whitespace bug in `IsAuthenticated` found by
  GitHub Copilot's review of the step-2 PR above:
  `auth_header.startswith("Bearer ")` rejected valid-but-differently-cased
  schemes (`bearer`/`BEARER`, both legal per RFC 7235 — scheme names are
  case-insensitive), and `removeprefix("Bearer ")` only ever stripped
  exactly one space, leaving a leading space in the token (and thus a
  decode failure) on a header like `Bearer  <token>` (two spaces) or with
  leading/trailing whitespace. Fixed by splitting the header with
  `.split()` (no args — collapses repeated whitespace and ignores
  leading/trailing spaces) into exactly two parts, comparing only the
  scheme name case-insensitively via `.lower()`. Verified by exercising
  all five cases directly (`bearer`, `BEARER`, normal `Bearer`, a double
  space, and leading/trailing whitespace) against a real minted JWT —
  all five now authenticate correctly; re-ran `ruff`, `ruff format`,
  `pyright`, `pytest`, and `manage.py check` to confirm no regression
- Add `apps/<app>/schema.py` (new, `use_strawberry`-only) and mount it in
  `config/urls.py` at `/graphql/` (step 3 of Strawberry GraphQL support):
  `Query`/`Mutation` types mirroring django-shinobi's health/token/me/
  example-task trio (`HealthType`, `TokenPairType`, `MeType`,
  `ExampleTaskType`), using the `IsAuthenticated` permission class and
  shared JWT helpers added in the previous step. The GraphiQL explorer is
  only served when `settings.DEBUG`, since it's a live query tool that
  shouldn't be reachable by default in prod; the view is wrapped in
  `csrf_exempt` since, unlike django-ninja's router, Strawberry's
  `GraphQLView` doesn't exempt itself from Django's CSRF checks (confirmed
  by inspecting both packages' source) — without it, every POST would get
  a 403 from `CsrfViewMiddleware`.
  Verified by rendering all `use_shinobi`/`use_strawberry` combinations
  (plus `task_backend=huey` and `user_identifier=username` with
  `use_strawberry`): `manage.py check`, `ruff`, `ruff format`, `pyright`,
  and the full `pytest` suite all pass clean on every variant. Went
  further and issued real HTTP requests via Django's test client with
  `enforce_csrf_checks=True` (replicating real CSRF middleware behavior)
  against the `use_shinobi`+`use_strawberry` combo: health query, token
  mutation, an authenticated `me` query, a correctly-rejected unauthenticated
  `me` query, a real task-triggering mutation, and correctly-rejected bad
  credentials, all over genuine HTTP — and specifically confirmed the
  "shared auth" design goal: a token minted via the REST endpoint works
  against GraphQL and vice versa. Also confirmed GraphiQL is reachable in
  dev and genuinely unreachable (404) under prod settings, while actual
  POST queries still work fine in prod
- Fix three issues in `schema.py`/`auth.py` found by GitHub Copilot's
  review of the step-3 PR above:
  - **(High) Password leak into logs.** Strawberry's default error logging
    logs `str(error)`, which embeds a snippet of the raw query source at
    the error location — including any argument inlined directly in the
    query, like `obtainToken`'s `password`. Reproduced it directly: a
    failed `obtainToken` call with an inline password landed that
    password, verbatim, in the `strawberry.execution` logger's output.
    Fixed with a `Schema.process_errors` override that logs only
    `error.message` (confirmed this never includes the source snippet,
    only whatever string the resolver/graphql-core actually raised).
  - **(Medium) N+1 bearer-token verification across aliased fields.** Each
    alias of a permission-gated field (e.g. `{ a: me { id } b: me { id } }`)
    re-ran `IsAuthenticated`, and the shared helper did a fresh
    `User.objects.get()` every time. Fixed by caching the verification
    result on the request, keyed by the exact token string (`request.
    _jwt_auth_cache`) — deliberately *not* keyed by whether `request.user`
    looks authenticated already, since some unrelated auth mechanism (a
    Django admin session cookie riding along on the same request) could
    have already set that without ever presenting a valid JWT. Verified
    with `CaptureQueriesContext`: 3 aliases of `me` now cost exactly 1
    user-table query (previously 3); separately confirmed a session-
    authenticated user with *no* `Authorization` header is still correctly
    rejected, proving the cache can't be used to bypass JWT verification.
  - **(Medium) Unexpected errors reaching clients unmasked in prod.**
    Strawberry's default behavior sends the raw exception message to
    clients even with `DEBUG=False` — e.g. a database outage during
    `obtainToken` would return the DB driver's own error, including
    host/port. Fixed using strawberry's built-in `MaskErrors` extension
    (only added when not `settings.DEBUG`, so local dev still shows full
    detail), with a `should_mask_error` predicate that leaves
    `GraphQLError`-derived errors unmasked (covers both GraphQL's own
    validation errors and `IsAuthenticated`'s permission-denied error,
    both expected-to-be-visible by design) plus a new `ExpectedError`
    exception (`obtain_token` now raises this instead of a bare
    `Exception`, for "Invalid credentials") — everything else gets
    replaced with a generic "Unexpected error." message. Also caught and
    fixed a `pyright` type error plus a real latent concurrency bug this
    surfaced: passing a pre-built `MaskErrors(...)` *instance* to
    `extensions=[...]` is deprecated in current strawberry (confirmed via
    source) specifically because `MaskErrors` holds per-request mutable
    state (`_stream_result_processed`) — sharing one instance across every
    request risks a race between concurrent requests. Fixed by passing a
    zero-arg factory (`lambda: MaskErrors(...)`) instead, so a fresh
    instance is built per request.
  Verified end-to-end: re-ran `manage.py check`, `ruff`, `ruff format`,
  `pyright`, and the full `pytest` suite (all clean) across the `use_
  shinobi`/`use_strawberry` combinations; directly confirmed all three
  fixes against the real schema (password absent from captured log
  output, query count via `CaptureQueriesContext`, and the `_should_mask_
  error`/`MaskErrors.anonymise_error` pipeline correctly passing through
  "Invalid credentials" while replacing a simulated `ValueError` with
  "Unexpected error.")
- Fix four more issues in `schema.py`/`auth.py` found by a second round of
  GitHub Copilot review on the step-3 PR, after the fixes above:
  - **(Medium) Disabled accounts kept access until token expiry.**
    `_authenticate_bearer_token` (shared by `JWTAuth` and `IsAuthenticated`)
    looked up the user by PK alone, never checking `is_active` — so an
    access token minted before an account was disabled kept working, on
    both the REST and GraphQL endpoints, until it naturally expired.
    Fixed with `User.objects.get(pk=..., is_active=True)` in the one
    shared helper, covering both auth paths at once. Verified directly:
    deactivated a user mid-test with a still-valid, unexpired token in
    hand — the next request now correctly gets "Authentication required"
    instead of succeeding.
  - **(High) Logging still wasn't fully safe, and was noisy.** The
    previous fix's `logger.error(error.message, ...)` isn't actually safe
    either — GraphQL's own input-coercion errors can echo the rejected
    value back in `.message` itself (confirmed: sending `password` as a
    non-string value produces `"Variable '$password' has invalid value:
    String cannot represent a non string value: ..."`, with the value
    inlined). Logging every expected failure at `ERROR` was also noisy:
    with `use_error_tracking` on, Sentry's logging integration would
    capture every ordinary failed login and malformed client query as an
    error-level event. Fixed by never logging `.message`/exception text
    for "safe" errors — only the exception's class name — at `INFO`, not
    `ERROR`; genuinely unexpected errors still log full `exc_info` at
    `ERROR`. Verified by capturing the logger's output directly: a wrong
    password never appears in any log record, and the record's level is
    `INFO`, not `ERROR`.
  - **(High) No cost limit on aliased/nested queries.** A single request
    could alias the same expensive field (or `obtainToken`, running many
    password hash checks) dozens of times, or nest selections deeply
    through fragments — including against introspection, which is just a
    regular query against `__schema` — doing far more work than the
    request count alone would suggest. Fixed with strawberry's built-in
    `MaxAliasesLimiter(max_alias_count=15)` and
    `QueryDepthLimiter(max_depth=10)` extensions (starting points, not
    tuned to this schema), applied in both dev and prod since this is a
    DoS protection, not a prod/dev detail difference. Verified directly: a
    query with 16 aliases is rejected ("16 aliases found. Allowed: 15"),
    while an ordinary single-field query still succeeds.
  - **(Medium) Validation errors with no underlying exception got masked
    anyway.** `_should_mask_error`'s `isinstance(error.original_error,
    ...)` check assumed `original_error` was always set for an error worth
    inspecting — but GraphQL's own validation/syntax errors (a missing
    required variable, a nonexistent field, a parse error) are raised
    *before* any resolver runs, so `original_error` is `None` by design
    (confirmed directly). Under the old predicate this meant `not
    isinstance(None, (...))` → `True` → masked, replacing a genuinely
    useful "missing required variable" message with "Unexpected error."
    in prod. Fixed by treating `original_error is None` as always safe —
    it can only mean a GraphQL-core-internal validation/parse error, never
    something that wrapped an actual exception from this project's own
    code. Verified directly under real prod settings (with `MaskErrors`
    genuinely active): a missing-variable error still returns its full,
    useful message, not the generic one.
  All four fixes share a single `_is_safe_error()` predicate now (used by
  both the client-facing masking and the log-sanitization above), so
  there's one definition of "safe to show/log" instead of two that could
  drift apart. Also caught and fixed the two new built-in extensions
  (`MaxAliasesLimiter`/`QueryDepthLimiter`) hitting the same "pass a
  factory, not an instance" requirement already applied to `MaskErrors`.
  Re-verified `manage.py check`, `ruff`, `ruff format`, `pyright`, and the
  full `pytest` suite all pass clean on every variant after these changes.
- Add `apps/<app>/tests/test_schema.py` (new, unconditional on
  `use_strawberry`), CI matrix coverage, and docs (step 4 of Strawberry
  GraphQL support — the last of the originally planned steps): health
  query, token mutation + authenticated `me` query, invalid-credentials
  rejection, unauthenticated-`me` rejection, and — only when `use_shinobi`
  is also on — a test proving a REST-minted token works against GraphQL
  (the "shared auth" design goal, previously only checked by hand). Uses
  `strawberry.django.test.GraphQLTestClient`; added a small `_query()`
  helper that `cast()`s its return to `Response` (not `Coroutine[...] |
  Response`), since `pyright` can't know Django's sync test client never
  actually returns a coroutine. Added CI matrix entries `with-strawberry`
  (both frameworks on, exercising the shared-auth test) and
  `with-strawberry-no-shinobi` (Strawberry alone). Updated
  `docs/architecture.md` and `README.md` to describe the GraphQL endpoint
  across all four `use_shinobi`/`use_strawberry` combinations (neither,
  either alone, or both) and to list `schema.py`/`auth.py` correctly in
  the repository-layout tree (`auth.py` is generated whenever either
  framework is on, not just `use_shinobi` — the tree diagram had drifted
  from that since an earlier step).
  Verified by rendering all four combinations: `manage.py check`, `ruff`,
  `ruff format`, `pyright`, and the full `pytest` suite all pass clean
  (including the new tests actually passing, not just importing cleanly)
  on every variant.
- Fix two CI coverage gaps in the Strawberry GraphQL matrix entries, found
  by a full-repository review: the "Check prod settings" step's `if:`
  condition didn't match `with-strawberry`/`with-strawberry-no-shinobi`,
  so `manage.py check` under `config.settings.prod` — the exact check
  that caught the huey/`RqIntegration` prod crash earlier this session —
  had never actually run for any Strawberry combination; and no matrix
  entry combined `task_backend=huey` with `use_strawberry=true`, leaving
  `schema.py`'s huey-specific `trigger_example_task` branch under
  Strawberry exercised only by hand, never in CI. Fixed by extending the
  "Check prod settings" `if:` to also match `with-strawberry` (so the new
  `with-strawberry-huey` entry below gets it too), and adding
  `with-strawberry-huey`. Verified all three affected combinations
  (`with-strawberry`, `with-strawberry-no-shinobi`, the new
  `with-strawberry-huey`) locally before pushing: `manage.py check`,
  `ruff`, `ruff format`, `pyright`, and `pytest` all pass clean under
  `config.settings.dev`, and `manage.py check` also passes clean under
  `config.settings.prod` with realistic dummy env vars for all three —
  confirming the newly-exercised prod-settings path doesn't hide a
  problem it would have caught.
- Fix stale documentation and a missing regression test, found by the same
  full-repository review: the root `README.md`'s options table was missing
  six questions added across this session (`task_backend`, `use_strawberry`,
  `use_caddy`/`domain_name`, `use_log_shipping`/`use_victorialogs`,
  `use_error_tracking`, `storage_backend`); its "What's been verified"
  section said "Postgres 17" (the default is now 18) and hand-duplicated an
  increasingly-incomplete list of CI combinations. Replaced that section
  with a pointer at `.github/workflows/test-template.yml` as the actual
  source of truth, rather than re-listing every combination by hand again
  (the exact kind of drift that caused the staleness in the first place).
  Also added `test_authenticated_user_reaches_captured_event` to
  `test_error_tracking.py` (generated whenever `use_error_tracking` and
  either `use_shinobi` or `use_strawberry` are on): the shared
  `_authenticate_bearer_token` helper's `sentry_sdk.set_user()` call had no
  regression test, unlike its `request_id` tagging, which already had two.
  Caught two real issues while writing it: the top-level `get_user_model`
  import was unused (and a `ruff` error) whenever neither `use_shinobi` nor
  `use_strawberry` is on, since the new test is conditional on that but the
  import wasn't; and calling `get_user_model().objects.create_user(...)`
  directly triggers a real `pyright` error (`Manager[_UserModel]` has no
  known `create_user`) — fixed both by switching to pytest-django's
  `django_user_model` fixture, matching the convention already used
  elsewhere in this exact codebase (`test_views.py`'s allauth tests) for
  this exact reason.
  Verified by rendering all four `use_error_tracking`/`use_shinobi`/
  `use_strawberry`-relevant combinations: `manage.py check`, `ruff`, `ruff
  format`, `pyright` (0 errors on every variant, including the two real
  issues above before they were fixed), and the full `pytest` suite all
  pass clean, with the new test genuinely executing (not just importing
  cleanly) wherever it's generated and correctly absent otherwise.
- Add a `use_cors` toggle (default `false`, `full_project`-only; closes
  issue #44), as the first step of adding CORS support via
  `django-cors-headers`. Independent of `use_shinobi`/`use_strawberry`,
  since CORS is a cross-cutting app concern, not tied to either API
  framework. This step wires up the full functional core: the question,
  the `pyproject.toml` dependency, `corsheaders` in `INSTALLED_APPS`,
  `CorsMiddleware` inserted right after `SecurityMiddleware` (before
  `CommonMiddleware`, per the package's own requirement — confirmed via
  its source, not assumed), and `CORS_ALLOWED_ORIGINS = config(...,
  default="", cast=Csv())` — secure by default, since `Csv()` on an empty
  string returns `[]` (confirmed directly) rather than e.g. `['']`, which
  would otherwise trip corsheaders' own origin-format validation. CI
  matrix coverage and docs follow in the next step.
  Verified by rendering `use_cors=true`/`false`, combined with
  `use_allauth=true` and `use_async=true`: `manage.py check`, `ruff`,
  `ruff format`, `pyright`, and the full `pytest` suite all pass clean on
  every variant, including under `config.settings.prod`. Went further and
  issued real HTTP requests: confirmed no `Access-Control-Allow-Origin`
  header is added for any cross-origin request when no origins are
  configured (the secure default), confirmed an explicitly-configured
  origin genuinely gets the header while any other origin doesn't, and
  confirmed corsheaders' own system check genuinely fires
  (`corsheaders.E013`) on a malformed `CORS_ALLOWED_ORIGINS` value via
  `manage.py check`.
- Add CI matrix coverage (`with-cors`) and docs for CORS support (step 2 of
  #44 — the last of the originally planned steps): `docs/architecture.md`
  documents the `CORS_ALLOWED_ORIGINS` env var and notes it applies in
  every environment, not just prod; the root `README.md`'s options table
  and "What's been verified" flag list both gained a `use_cors` mention.
  Verified by rendering `use_cors=true`/`false` and confirming
  `manage.py check`, `ruff`, `ruff format`, `pyright`, and `pytest` all
  pass clean.
- Add a `use_csp` toggle (default `false`, `full_project`-only; first of two
  steps closing issue #41's "HSTS, CSP, rate limiting" scope — HSTS was
  already fully in place in `prod.py`, nothing needed there). Adds a
  Content-Security-Policy header in production only: `default-src 'self'`,
  using Django's own CSP support on `django_version=6.1` (native since
  6.1; `django.middleware.csp.ContentSecurityPolicyMiddleware`,
  `SECURE_CSP` setting) or the third-party `django-csp` package on `5.2`
  (Django's own support doesn't exist before 6.1; `csp.middleware.
  CSPMiddleware`, `CONTENT_SECURITY_POLICY = {"DIRECTIVES": {...}}` — a
  genuinely different setting name and shape from Django's native one,
  confirmed by reading both packages' source rather than assumed).
  Only wired into `prod.py`, not `base.py` — deliberately, since both
  dev-only features that could otherwise need CSP carve-outs (Strawberry's
  GraphiQL explorer and Vite's HMR dev server, which runs on a different
  origin/port in dev) are already gated to `DEBUG`/dev-only from earlier
  work, so prod-only CSP sidesteps needing any carve-out for either.
  Audited for breakage risk before picking `default-src 'self'` as strict
  as it is: confirmed via source that Django's own admin templates (both
  5.2 and 6.1) have zero inline `<script>` bodies or `style="..."`
  attributes — everything is `src=`/`href=`-based and same-origin;
  django-vite's generated tags are always `<script src="...">`, never
  inline; and allauth's one inline `<script>` (`account/email.html`) is
  `type="application/json"` — a non-executable data island browsers don't
  subject to `script-src` at all. Went well beyond static reading: rendered
  real projects for both Django versions with `use_csp=true`, ran
  `collectstatic`, and issued genuine HTTP requests under real
  `config.settings.prod` settings — confirmed the exact header value
  (`default-src 'self'`) on both versions; confirmed the admin login page
  renders at 200 with the header present and, on inspection of the actual
  rendered HTML (not just source), zero inline `<script>` tags or `style=`
  attributes on either version; and specifically rendered the allauth
  email-management page (logged in) to confirm its one inline script is
  exactly the predicted non-executable JSON data island, with no other
  inline scripts anywhere on the page.
  Verified by rendering `use_csp=true`/`false` combined with
  `django_version=5.2`/`6.1` and `use_allauth=true`: `manage.py check`,
  `ruff`, `ruff format`, `pyright`, and the full `pytest` suite all pass
  clean on every variant, including under `config.settings.prod`.
  Added CI matrix entries `with-csp` and `with-csp-django-6.1` (one per
  `django_version` fork), and extended the "Check prod settings" step's
  `if:` condition to match `with-csp` — CSP lives exclusively in `prod.py`,
  the same situation `use_strawberry`/`use_error_tracking` were in, and
  the exact class of gap a full-repository review caught once before;
  fixed here before it could repeat.
  Rate limiting (the remaining item from #41's scope) follows in the next
  step.
- Add a `use_rate_limiting` toggle (default `false`, only offered `when:
  use_shinobi or use_strawberry`), the second and last step closing issue
  #41's scope. Adds `django-ratelimit` on the token-issuing endpoint(s) —
  REST `/auth/token` and/or GraphQL `obtainToken`, whichever are enabled —
  via an explicit `is_ratelimited(...)` call in the resolver body rather
  than stacking `@ratelimit` as a decorator: confirmed via
  `django-ninja`'s source that its route decorators return the view
  function unchanged (so stacking order wouldn't break registration), but
  decided against relying on `functools.wraps`' `__wrapped__`-following
  for ninja's own parameter/schema introspection to keep working
  correctly — not worth the risk for what an explicit call does just as
  well. Both endpoints share one `group="auth-token"` budget so switching
  API doesn't let an attacker dodge the limit; rate `5/m` per IP.
  Gets a real shared cache (`CACHES`, Django's built-in
  `django.core.cache.backends.redis.RedisCache` — no extra dependency
  beyond `redis`, already present whenever `use_redis` is on) when
  `use_redis` is also on, added in `base.py`; falls back to Django's
  default per-process cache otherwise (documented as less precise across
  multiple workers, but still better than no limit).
  Found and fixed a real correctness gap while designing the `use_caddy`
  interaction: `django-ratelimit`'s `key="ip"` reads `request.META
  ["REMOTE_ADDR"]` by default, which is Caddy's own address for every
  request once it's fronting the app — collapsing every real client onto
  one shared bucket. Reproduced this directly with two requests carrying
  different `X-Forwarded-For` values but the same simulated Caddy
  `REMOTE_ADDR`: without a fix, the second "client" was wrongly limited
  by the first's attempts. Fixed with a new `config/ratelimit.py`
  (generated only when `use_rate_limiting and use_caddy`) that reads the
  real client IP from `X-Forwarded-For`'s first entry, wired in via
  `RATELIMIT_IP_META_KEY` in `prod.py` — trusted for the same reason
  `SECURE_PROXY_SSL_HEADER` already is (Caddy is this deployment's sole
  public entry point). Re-ran the same two-request scenario after the fix
  and confirmed the second client is no longer wrongly limited.
  `config/settings/test.py` sets `RATELIMIT_ENABLE = False` and forces a
  local (non-Redis) cache by default, matching the existing precedent for
  `TASKS`/django-tasks in the same file — so unrelated tests can't trip
  each other's shared rate-limit budget and tests never depend on a real
  Redis connection; added regression tests
  (`test_obtain_token_rate_limited` in both `test_api.py` and
  `test_schema.py`, when generated) that explicitly
  `@override_settings(RATELIMIT_ENABLE=True)` and `cache.clear()` first,
  then confirm 5 attempts succeed and the 6th gets HTTP 429 (REST) or a
  "Too many requests" GraphQL error — verified these fail without the
  `RATELIMIT_ENABLE=True` override (proving they'd catch a regression)
  before confirming they pass with it.
  Added CI matrix entries `with-rate-limiting`, `with-rate-limiting-
  strawberry`, `with-rate-limiting-noredis`, and `with-rate-limiting-
  caddy` (named to end in "caddy" so the existing `endsWith(matrix.name,
  'caddy')` prod-settings check condition picks it up automatically, same
  precedent as `with-log-shipping-caddy`). Also caught and fixed two
  earlier gaps while writing this entry: `use_csp` was never added to
  `docs/architecture.md` or the root `README.md`'s options table/flag
  list during its own step — fixed both here alongside the new
  `use_rate_limiting` additions.
  Verified by rendering `use_rate_limiting=true` alone, combined with
  `use_strawberry=true`/`use_shinobi=false`, `use_redis=false`, and
  `use_caddy=true`: `manage.py check` (including under
  `config.settings.prod` for the caddy combination), `ruff`, `ruff
  format`, `pyright`, and the full `pytest` suite all pass clean on every
  variant, with the new regression tests genuinely executing (not just
  importing cleanly) wherever they're generated.
- Fix `.github/workflows/pre-commit-autoupdate.yml`'s "Create Pull Request"
  step, which had two separate problems: the default `GITHUB_TOKEN` can't
  push changes to files under `.github/workflows/` at all (a hardcoded
  GitHub restriction, independent of the `permissions:` block) — and this
  job's own `update_action_pins.py` step modifies exactly those files, so
  almost every real run hit that; and — confirmed from
  `peter-evans/create-pull-request`'s own docs — a PR opened with the
  default `GITHUB_TOKEN` can't trigger other workflows either (GitHub's
  own anti-recursion rule), so `test-template.yml`'s `pull_request:`
  trigger would never have run on these PRs regardless. A prior attempt at
  fixing the first problem (merged separately, introducing a
  `WORKFLOW_UPDATE_TOKEN` secret) addressed the right root cause but the
  secret was never actually created, so every scheduled run since then
  failed with `Input 'token' not supplied` — confirmed by inspecting the
  failed runs' logs before reusing the same approach. Fixed by switching
  to a `secrets.AUTOUPDATE_PAT` (a personal access token scoped to just
  this repo, Contents + Pull requests read/write) that was actually
  created this time, sidestepping both problems at once. Also dropped the
  job's now-unneeded `contents: write`/`pull-requests: write` permissions
  override — the default `GITHUB_TOKEN` no longer does anything requiring
  them, since the PAT isn't subject to that block at all.

## 2026-09-21: Release-2026.09.21.01

- Correct the root pre-commit configuration's `detect-private-key` hook and
  pyright hook source, and rewrite the repository's contributing and security
  policies to describe the actual Copier-template workflow and supported
  security-reporting scope
- Add a `pre-commit-autoupdate.yml` GitHub Actions workflow to the generated
  full_project template (`template/.github/workflows/{% if project_type ==
  'full_project' %}pre-commit-autoupdate.yml{% endif %}`) — the same nightly
  `pre-commit autoupdate` + `peter-evans/create-pull-request` mechanism this
  repo's own `.github/workflows/pre-commit-autoupdate.yml` uses, adapted for
  a generated project: no `--config` flag needed (the project's own
  `.pre-commit-config.yaml` is at its repo root), and no
  `github.repository_owner` guard (that's specific to gating forks of this
  template repo, not applicable to someone's own generated project). Not a
  `.jinja` file — its body needs no Copier variable substitution, and staying
  non-Jinja avoids GitHub Actions' `${{ }}` expressions colliding with
  Jinja's own `{{ }}` delimiters (same reasoning as the existing `build.yml`).
  reusable_app is not covered. No dedicated CI step needed — the generated
  project's own `pre-commit run --all-files` (`check-yaml`) already validates
  this file's syntax
- Update pinned pre-commit hook versions in the generated project's
  `.pre-commit-config.yaml` — `astral-sh/ruff-pre-commit` `v0.16.3` →
  `v0.16.8`, `RobertCraigie/pyright-python` `v1.1.411` → `v1.1.414`.
  `pre-commit/pre-commit-hooks` was already at its latest release (`v6.0.0`).
  Verified by rendering a project and running `pre-commit run --all-files`
  against the bumped revs
- Update pinned GitHub Actions versions across this repo's own
  `test-template.yml` and the four workflow templates it generates
  (`build.yml`, both `ci.yml` variants, `release.yml`) — `astral-sh/setup-uv`
  `v10.0.1` → `v10.1.0`, `docker/build-push-action` `v7.3.0` → `v7.4.0`,
  `actions/setup-node` `v4` → `v7.0.0`, and `extractions/setup-just` `v3` →
  `v4.0.0` (the latter two were previously pinned to unpinned major tags;
  now patch-pinned like the rest). `actions/checkout` and
  `docker/login-action` were already current. Closes #30
- Add a `storage_backend` question (full_project only, default `local`) wiring
  `django-storages` for user-uploaded media, alongside the existing static-file
  handling — choices are `local` (Django's built-in `FileSystemStorage`, no
  extra infra, the same package-free default full_project has always had),
  `s3` (`django-storages[s3]`, reading `AWS_STORAGE_BUCKET_NAME`; AWS
  credentials go through boto3's standard chain, mirroring how the SES email
  backend already handles them), and `azure` (`django-storages[azure]`,
  reading `AZURE_ACCOUNT_NAME`/`AZURE_ACCOUNT_KEY`/`AZURE_CONTAINER`).
  `config/settings/base.py` always defaults `STORAGES["default"]` to local
  `FileSystemStorage` regardless of the choice (so `manage.py migrate`/pytest
  need no cloud credentials in dev/test); `config/settings/prod.py` overrides
  it to S3/Azure when selected — the same split `EMAIL_BACKEND` already uses
  between base.py's mailpit default and prod.py's provider-specific override.
  New CI matrix entries `storage-s3`/`storage-azure` (`local` covered by
  `defaults`), and the existing "Check prod settings" step now also validates
  these. Closes #11
- Replace the README's placeholder Copier source with this repository's actual
  GitHub path, document `--vcs-ref=HEAD` for the latest template revision, and
  add a release-tag example for reproducible project creation
- Make `django_version` selectable between `5.2` (LTS, default) and `6.1` —
  parameterizes the hardcoded `django>=5.2,<5.3` dependency pin and
  `Framework :: Django :: 5.2` classifier in `pyproject.toml`, and the "Django
  5.2 LTS" mentions in the generated README/`docs/architecture.md`. Per issue
  #21, does NOT update the `django-tasks`/`django-tasks-rq` packages or touch
  `EMAIL_HOST` handling — Django 6.0+ ships its own built-in `django.tasks`
  framework that may overlap with the third-party packages this project uses,
  and email settings haven't been re-verified against Django 6's adoption of
  Python's modern email API. When `django_version == '6.1'`, the generated
  `docs/architecture.md` documents both as known, unaddressed caveats. Closes #21
- Make `postgres_version` selectable among `16`, `17`, and `18` (default `18`,
  full_project only) — parameterizes the hardcoded `postgres:17` image in
  `docker-compose.yml` and `ci.yml`, plus the Postgres mentions in the generated
  README and `docs/architecture.md`. New CI matrix entries `postgres-16`/
  `postgres-17` (18 covered by `defaults`) run the template's own `postgres`
  service container at the selected version, not just the rendered project's
  compose/CI config. Closes #13
- Make `python_version` selectable among `3.12`, `3.13`, and `3.14` (default
  `3.14`) — every template file already parameterized off this question
  (`pyproject.toml`'s `requires-python`/ruff/pyright config, the Dockerfile base
  image, both `ci.yml` variants), so this only widens `copier.yml`'s `choices`.
  New CI matrix entries `python-3.12`/`python-3.13` (full_project) and
  `app-python-3.12` (reusable_app) actually pin `uv sync --python` to the
  selected version rather than letting it silently resolve to whatever's already
  installed, so CI verifies the project really runs under the selected
  interpreter, not just that `requires-python`'s lower bound is satisfied
- Fix the `use_allauth` comment/doc wording (`config/settings/base.py`,
  `docs/architecture.md`) that referenced "the JWT API auth above" even when
  `use_shinobi=false`, when there's no JWT section to refer to — condition that
  clause on `use_shinobi` as well
- Fix `from django.urls import reverse` being imported unconditionally in
  `apps/<initial_app_name>/tests/test_views.py` — it's only used by the
  allauth-specific tests, so every non-allauth render failed `ruff check` with an
  unused-import (`F401`) error. Made the import conditional on `use_allauth`
- Add generated allauth view tests that exercise the real `/accounts/login/`,
  `/accounts/signup/`, and POST `/accounts/logout/` flows for both supported user
  identifier variants, so CI validates the allauth URL wiring and variant-specific
  account settings instead of only checking home-page markup after `force_login`
- Add a `use_allauth` question (full_project only, default `false`) wiring django-allauth's core account app (login/signup/logout, no social providers) at `/accounts/...`, entirely separate from the JWT API auth — `AUTHENTICATION_BACKENDS` must include both `django.contrib.auth.backends.ModelBackend` and `allauth.account.auth_backends.AuthenticationBackend` to keep Django admin permissions and allauth account auth working together. For the email identifier, also sets `ACCOUNT_LOGIN_METHODS`, `ACCOUNT_SIGNUP_FIELDS`, and `ACCOUNT_USER_MODEL_USERNAME_FIELD = None` (without it, allauth's signup form crashes looking for a `username` field that doesn't exist — found by testing the actual signup flow, not just reading docs); the username identifier needs no extra `ACCOUNT_*` settings since allauth's own defaults already match. No `django.contrib.sites`/`SITE_ID` needed for core functionality. Restructures the home page (`apps/<initial_app_name>/{views,urls}.py`, `templates/`, its test) to always exist instead of only under `use_vite` — `use_vite` and `use_allauth` now independently layer their own markup (Vite's `<head>` tags; a login/logout link and, when signed in, "Logged in user: ...") onto the same always-present page. New CI matrix entry `with-allauth`
- Add a `Ruff format` step to `test-template.yml` (both jobs) so CI validates that rendered projects are actually formatted, not just lint-clean — `ruff check` and `ruff format --check` catch different things, and only the former was checked before. Fixes two pre-existing formatting issues this surfaced: collapsed two over-wrapped calls in `apps/<initial_app_name>/auth.py`, and a missing blank line after the module docstring in the reusable_app's `example/manage.py`. Every *generated* project's own CI already covers this via `pre-commit run --all-files` (which includes the `ruff-format` hook); this only closes the gap in the template's own validation of its committed source files
- Add a `user_identifier` question (full_project only: `Email address` default or
  `Username`) that generates a custom `apps/accounts` user model
  (`AUTH_USER_MODEL = "accounts.User"`) from the start, since swapping the user
  model later is notoriously painful in Django. Email variant removes `username`
  entirely and makes `email` the `USERNAME_FIELD`, with its own admin
  create/change forms (Django's defaults reference `username`); username variant
  keeps `AbstractUser`'s fields as-is. Both ship a real, generated (not
  hand-guessed) `migrations/0001_initial.py`, verified against
  `manage.py makemigrations --check`. When `use_shinobi=true`, the JWT
  token/`/me` endpoints and schemas track whichever field was chosen.
  `initial_app_name` can no longer be `accounts` (a copier `validator:` rejects
  the collision). Also fixes `apps/<initial_app_name>/tests/test_smoke.py`,
  which previously hardcoded `username=` and would have broken for the email
  variant
- Add `mailpit` to the generated full-project `web` and Redis `worker`
  `depends_on` blocks, and pass `DJANGO_EMAIL_HOST=mailpit` through a
  compose-only env file, with a `readyz` healthcheck gating those
  dependencies, so Docker local email delivery does not race the SMTP
  container startup or clobber sibling service environment mappings
- Set a dummy `DJANGO_DEFAULT_FROM_EMAIL` in the template CI's `email-*`
 production-settings check so those jobs validate provider config with an
 explicit sender address
- Fix `pyproject.toml.jinja` referencing `django-anymail[postmark]`/`django-anymail[mailgun]` — extras that don't exist in the package (verified against its PyPI metadata; only `amazon-ses`, `postal`, `resend`, `sendgrid`, and `uts46` are real) — back to plain `django-anymail` for those two providers, drop the now-redundant standalone `boto3` dependency (already pulled in by the `amazon-ses` extra), and remove the `email_provider` "unsupported provider" guards added across `pyproject.toml.jinja`/`prod.py.jinja`/`architecture.md.jinja`, which were unreachable dead code since copier's own `choices:` validation already rejects an invalid `email_provider` before any template renders; also fix a README code span split across a line wrap (rendered as `config.settings. prod` with a stray space)
- Clarify the full-project generated README's non-Docker dev instructions so local
 `uv run ... runserver` users know to run `docker compose up mailpit`, which publishes
  Mailpit's SMTP listener on `localhost:1025` and its web UI on `localhost:8025`
- Make the full-project Mailpit SMTP defaults work for both documented local-dev paths by defaulting `DJANGO_EMAIL_HOST` to `localhost` for non-Docker runs, publishing Mailpit's SMTP port on `127.0.0.1:1025`, and overriding Docker `web`/`worker` services to use the `mailpit` hostname
- Add an `email_provider` question (full_project only: `Amazon SES` default, `Postmark`, `Mailgun`, or `SendGrid`) wiring production email through `django-anymail`. `config/settings/prod.py` (converted to `prod.py.jinja`) sets `EMAIL_BACKEND` to the chosen provider's anymail backend and, for Postmark/Mailgun/SendGrid, a required `ANYMAIL` dict sourced from env (`ANYMAIL_POSTMARK_SERVER_TOKEN`, `ANYMAIL_MAILGUN_API_KEY`/`ANYMAIL_MAILGUN_SENDER_DOMAIN`, or `ANYMAIL_SENDGRID_API_KEY`); SES needs no `ANYMAIL` setting since boto3 reads AWS credentials via its standard chain. `pyproject.toml` picks the right `django-anymail` extra (`amazon-ses`/`sendgrid`) per provider. Local dev (`mailpit`) and tests (`locmem`) are unaffected — this only changes `config.settings.prod`. CI gains `email-ses`/`email-postmark`/`email-mailgun`/`email-sendgrid` matrix entries running `manage.py check` under `config.settings.prod` with dummy provider secrets, since nothing previously exercised `prod.py` at all
- Add a `mailpit` service to every full_project's `docker-compose.yml` (dev-only SMTP catcher, web UI at `localhost:8025`) with `config/settings/base.py` pointing `EMAIL_HOST`/`EMAIL_PORT` at it by default (env-overridable for a real relay in prod); `config/settings/test.py` uses Django's `locmem` backend instead, so tests and CI never need a live SMTP server. Documented in `README.md` and `docs/architecture.md`, and covered by a new smoke test asserting mail lands in `mailoutbox` during tests
- Add a `task_runner` question (`Makefile`/`Justfile`, default `Makefile`) so generated projects can choose their dev-command runner. Both project types get a Justfile mirroring their Makefile's targets (full_project: Docker/Django/database/quality/document-first, plus `use_vite` frontend recipes when enabled; reusable_app: quality/Django/packaging/document-first, including the interactive `publish` confirmation), using `just`'s native doc-comments and `just --list` instead of `make help`'s hand-rolled parser. `README.md`, `docs/architecture.md`, `AGENTS.md`, the module-level `apps/<app>/AGENTS.md`/`src/<package>/AGENTS.md`, and the reusable_app's generated `README.md` reference whichever runner was chosen. CI gains `with-justfile`/`app-justfile` matrix entries that install `just` and run the rendered project's `migrate`/`collectstatic`/`test`/`lint`/`typecheck`/`build`/frontend recipes through it, rather than just checking that the Justfile renders
- Add a `use_vite` question (full_project only) for a Pico.css + Vite frontend build pipeline: django-vite settings wiring, a starter page (`apps/<initial_app_name>/views.py`, `templates/`), a Docker multi-stage frontend build, a `vite` docker-compose service for HMR in local dev, `make frontend-install`/`frontend-build` targets, and a CI matrix entry that builds assets and runs `collectstatic` against the real manifest
- Require every repo change to be recorded as a bullet under this "Next Release" heading before it's considered complete, per a new `AGENTS.md` guideline (inherited by generated projects via the existing `{% include "AGENTS.md" %}`)
- Make the django-shinobi API layer optional via a `use_shinobi` question (default yes); when disabled the project ships with no API layer (admin site only) — dropping django-shinobi/pyjwt, the JWT settings and env vars, the `api`/`auth`/`schemas` modules, and the API tests, with an always-present smoke test keeping the suite non-empty
- Add a document-first / AI-driven development scaffold to every generated project: `vision.md`, a Django-tailored `architecture.md`, an `apps/<app>/AGENTS.md` module doc, and a `features/` folder (each feature has `feature.md` for current state, `history.md` for the append-only prompt log, `SKILL.md`, and `adr/`). Feature skills are discoverable by both Codex (`.agents/skills/`) and Claude Code (`.claude/skills/`) via symlinks; the workflow and a source-of-truth order are merged into `AGENTS.md`, and `make new-feature name=<slug>` scaffolds a feature with both symlinks
- Add a `project_type` question so the template can produce either a full Django project (unchanged default) or a pip-installable reusable Django app. The reusable app uses a `src/<package_name>/` hatchling package (models/admin/migrations/`py.typed`, plus a shinobi `Router` when enabled, and `templates/`+`static/`), ships `pytest-django` tests on sqlite, a runnable `example/` project, a uv-based Makefile (build/publish), an install-oriented README, a postgres-free CI plus a PyPI `release.yml`, and the shared docs/quality/document-first core. Project-only questions (`initial_app_name`, `use_redis`, `use_async`) are hidden for the app type

## 2026-08-06: Release-2026.08.06.01

- Add project license selection (MIT, BSD-3-Clause, Apache-2.0, GNU GPLv3, GNU AGPLv3, Proprietary, or None): renders a matching LICENSE from `template/licenses/`, sets pyproject license metadata, adds a README license section, and covers a licensed render in CI
- Ship the repo's AGENTS.md coding standards to generated projects, single-sourced from the root AGENTS.md via a Jinja `{% include %}`
- Add CLAUDE.md to generated projects, importing AGENTS.md via `@AGENTS.md`
- Add a generic CHANGELOG.md to generated projects, titled from the project name
- Add a generic Makefile to generated projects wrapping `docker compose` and `manage.py` (build/up/down, runserver, migrations, superuser, psql, tests, lint, typecheck, help)
- Add CLAUDE.md and CHANGELOG.md for the template repo itself, and remove the example root Makefile
