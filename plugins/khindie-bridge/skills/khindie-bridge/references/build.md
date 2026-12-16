# Build

How to build every app. Apply it silently: the maker never sees these choices. The default paths are
in the Technology table in `SKILL.md`. For a tool the maker named, follow the same standard with that
tool's own equivalents.

## Tools

| Path | Tools it needs |
|---|---|
| Website or simple tool | Git |
| Web app, including phone use | Git, Node.js LTS, PHP and Composer |
| PC program | Git and Node.js LTS |
| Microsoft 365 flow | Git; the flow itself is built in the browser |
| Data job | Git and Python 3 (already installed for the toolkit) |
| A tool the maker named | Git, plus what that tool officially needs |

Check for the tools before you build. If one is missing, tell the maker in one plain sentence what
you'd install and why, and install it only after their explicit yes, from official sources:

- Git: on a Mac, Apple's command line tools (`xcode-select --install`); on Windows, the installer from git-scm.com.
- Node.js LTS: the LTS installer from nodejs.org.
- PHP and Composer: the command php.new shows for the maker's system, such as
  `/bin/bash -c "$(curl -fsSL https://php.new/install/mac)"` on a Mac. It also installs the Laravel
  installer. Open a new terminal afterwards so the new tools are found.
- Anything else: only from the tool's official website or package manager.

If an install fails or needs admin rights the maker doesn't have, tell them to ask IT.

## Setting up the project

The app folder already exists (`new_app.py`), with its documents and git. The project goes into it, so
its standard layout sits at the app's root.

- **Website or simple tool:** write `index.html` and any other pages straight into the app's folder,
  with no installer and no build step. Load the tools from their official CDNs in each page's `<head>`:

  ```html
  <link href="https://cdn.jsdelivr.net/npm/daisyui@5" rel="stylesheet" type="text/css" />
  <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js"></script>
  ```

- **Web app and PC program:** create the project in `.scaffold/<app-folder-name>/` inside the app's
  folder, then run `new_app.py --merge-scaffold <app folder>` (through `run.sh`).
  - Laravel: `composer create-project laravel/laravel .scaffold/<app-folder-name>`, which asks no
    questions. If you use `laravel new` instead, decline Laravel Boost and any other AI add-ons, because
    they add their own AI instructions that clash with the app's `AGENTS.md`. After the merge, set the
    app's name with `env_tool.py set APP_NAME "<App name>" <app folder>/.env`.
  - Electron: Electron's official starter, `npx create-electron-app@latest .scaffold/<app-folder-name> --template=vite`,
    then add Tailwind CSS, daisyUI and Alpine.js through npm. Never load them from a CDN in Electron,
    because Electron apps load no remote content.
- **Phone use:** build the web app, then make it installable on phones with a web app manifest (the
  app's name, the company colour and a simple icon) and a minimal service worker that caches nothing.
  Offline use and device features stay out of the build; record any the maker needs in handover part B.
- **Microsoft 365 flow and data job:** see `power-platform.md` and `python-jobs.md`.
- **A tool the maker named:** use its official starter in `.scaffold` the same way, then merge.

Commit after the setup, with a plain message.

## Build standard

- Follow each framework's own conventions and built-in features. For Laravel: routes, controllers,
  Blade views and Eloquent models (standard MVC), migrations, factories and seeders, built-in
  validation and built-in authentication.
- Websites are plain HTML pages with Alpine.js for anything interactive, and no build tools or npm packages.
- Use the framework's own features, or an official or well-known package, before writing custom code.
  Add a package only if you can say in one line why it's needed, and record it in handover part B.
- Add no layers the framework doesn't use itself: no service or repository classes, interfaces, base
  classes or patterns beyond its conventions.
- Keep the code lean. This is a prototype, not a production system.
- Log errors and key events with the framework's logger (Laravel: `Log::error('Import failed', ['file' => $name])`),
  never secrets or personal data.
- Settings the app reads go in `.env.example` with empty or made-up values, every time you add one.
- Build the main tasks in the record one at a time, and commit after each.
- Keep `README.md`, `RUNBOOK.md` and `DATA-INVENTORY.md` current as you go: purpose, owner, how to run,
  settings, where logs go and each data source with its classification. Replace every TODO.

## Data

- Websites keep their data in the browser's localStorage only, and never send it anywhere.
- Web app sample data comes from factories and seeders, with made-up names and values. Websites and PC
  programs use made-up example entries only where the app needs them.
- Imported CSV or Excel files are loaded by the app, never opened by you: read only their header row.
  CSV uses the language's built-in functions; Excel uses a well-known package such as Laravel Excel.
  Imports are stored where git ignores them (for Laravel, `storage/app/private`).
- Once the maker has entered or imported data, never wipe the database. Change it with new migrations.
- PostgreSQL must work by changing `.env` only. Use migrations and Eloquent, with no raw SQL and no
  SQLite-only features. For case-insensitive search, use Laravel's `whereLike`.
- Emails use the `log` mailer. Never set up real mail sending.
- Login, when needed, uses Laravel's built-in authentication with made-up sample accounts, so makers
  never get real credentials. Note in handover part B that it should be replaced with Laravel
  Socialite + Microsoft (Entra ID) sign-in.

### Approved routes

When the app needs real company data, use only the routes in the company settings:

1. Check the maker has asked the review team contact for access and has the app account. Until then,
   build against sample data with the same columns.
2. Add the connection settings to `.env.example` with empty values, and tell the maker exactly which
   lines to fill in `.env` themselves. Never ask for the values in the chat.
3. Read the data through the framework's own way to connect, configured only from `.env`. For
   Laravel, add a separate connection in `config/database.php` (for Redshift, the `pgsql` driver), used
   read-only by the models that need it.
4. Look only at table and column names, never at rows. Check the connection with a count or a schema
   query, not by printing records.
5. Record the route in the record's field table, in `DATA-INVENTORY.md` (source, fields, classification,
   account) and in handover part B.

## UI standard

- Use daisyUI components with a theme named "khind", built from the primary colour in the company
  settings. On websites, set the theme with daisyUI's theme variables in a `<style>` block. No custom
  CSS beyond the theme, and no inline styles.
- Every page uses one layout: a navbar with the app name, a "Prototype" badge and, if there's login,
  the user menu; then the page title, its main action button and the content.
- Lists are tables that scroll sideways on small screens, and summaries are cards. Dashboards show two
  or three key numbers in stat cards at the top, then Chart.js charts in the theme colours, each with a
  title and labelled axes.
- Every form field has a label. Errors appear next to the field in plain words, and what the maker
  typed is kept.
- Every list has an empty message that says what to do next, for example "No claims yet. Add the
  first one." Every save, change or removal shows a short success message.
- Every screen works at phone width.
- Labels and messages use the maker's own words, with no technical terms.
- Electron apps keep Electron's secure defaults (context isolation on, no Node.js access in pages) and
  load no remote content.

## Smoke checks

- Web apps, including phone use: 3 to 5 automated checks of the main tasks with `php artisan test`,
  using their own test database, never the maker's.
- PC programs: 3 to 5 checks with Node's built-in test runner (`node --test`).
- Data jobs: 3 to 5 checks with Python's built-in `unittest`, on made-up files.
- Websites and Microsoft 365 flows have no test runner: write the main tasks as a numbered list to
  click through, and have the maker try each one.
- A tool the maker named: 3 to 5 checks with that tool's usual test runner, or a click-through list.
- No coverage targets and no other test suites.

## Running the app

Keep it on this computer: never make it reachable from other devices or share its address.

- Website: open `index.html` in the maker's browser. No server is needed.
- Web app, including phone use: run `php artisan serve` with `npm run dev` alongside it, then open
  http://127.0.0.1:8000. The maker checks the phone layout in the browser at phone width, since phones
  can't reach this computer.
- PC program: `npm start`.
- Data job: `python <script>.py` (on Windows, `python` or `py`).
