# Worked example: Laravel + PostgreSQL on company infrastructure

Apps that will be hosted on Group IT's PHP infrastructure use Laravel and PostgreSQL. This is how
the eight rules apply.

## Secrets and configuration
- All settings live in `.env` on each server. `.env` is in `.gitignore` (Laravel's default).
- Only call `env()` inside `config/*.php`. Everywhere else use `config('services.x.key')`, so
  `php artisan config:cache` works in production.
- `APP_KEY` is generated per environment with `php artisan key:generate` on the server. Never commit it.
- Production uses `APP_ENV=production` and `APP_DEBUG=false` (debug pages leak secrets and data).
- Add new settings to `.env.example` with placeholders every time you add them to `config/`.

## Database
- Connection settings: `DB_CONNECTION=pgsql`, `DB_HOST`, `DB_PORT=5432`, `DB_DATABASE`,
  `DB_USERNAME`, `DB_PASSWORD`, and `DB_SSLMODE=require` when the database is on another host.
  Set `'sslmode' => env('DB_SSLMODE', 'prefer')` in `config/database.php`.
- Ask Group IT for an app-specific database user with only the rights the app needs.
- Use Eloquent or the query builder. With raw SQL, always bind values:
  `DB::select('select * from orders where customer_id = ?', [$id]);`
  Never: `DB::select("select * from orders where customer_id = $id");`
- Guard mass assignment with `$fillable` on models.
- Schema changes go through migrations, committed to git. `migrate:fresh`, `db:wipe` and
  `migrate:reset` only on a local database.

## Access
- Protect routes with the `auth` middleware. Prefer Microsoft Entra ID sign-in (for example via
  Laravel Socialite with the Microsoft provider) so staff use their company accounts.
- Use policies or gates for authorisation checks on the server side.
- Keep CSRF protection on for web forms (Laravel default). Escape output with `{{ }}`, not `{!! !!}`.

## Logging
- Use `Log::info()`, `Log::error()` with context arrays, for example
  `Log::error('Order sync failed', ['order_id' => $id, 'run_id' => $runId]);`
- In `config/logging.php`, use the `daily` channel (14 days) or `stderr` with a JSON formatter
  if Group IT collects logs centrally:
  ```php
  'json' => [
      'driver' => 'monolog',
      'handler' => Monolog\Handler\StreamHandler::class,
      'with' => ['stream' => 'php://stderr'],
      'formatter' => Monolog\Formatter\JsonFormatter::class,
  ],
  ```
- Laravel 11+ has a built-in health route at `/up`. Document it in `RUNBOOK.md`.

## Dependencies and deployment
- Commit `composer.lock`. Run `composer audit` before deployment.
- Deployment steps for the runbook: `composer install --no-dev --optimize-autoloader`,
  `php artisan migrate --force`, `php artisan config:cache`, `php artisan route:cache`,
  `php artisan view:cache`, restart PHP-FPM / queue workers.
- Queue workers and scheduled jobs (`schedule:run` cron) must be listed in `RUNBOOK.md`.

## Starter files
While prototyping, the web app runs on SQLite and switches to PostgreSQL by changing `.env` only; the review team does the switch after the gate.
