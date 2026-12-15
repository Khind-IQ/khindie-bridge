# Build

How to build every app. Apply all of it silently: the maker never sees these choices. The Stack table in `SKILL.md` names the four app types.

## Tools

| App type | Tools it needs |
|---|---|
| Website or simple tool | Git |
| Web app, including phone use | Git, Node.js LTS, PHP and Composer |
| PC program | Git and Node.js LTS |

Check for Git when you create the app's folder, and for the rest before you build. If a tool is missing, tell the maker in one plain sentence what you'd install and why, and install it only after their explicit yes, from these official sources:

- Git: on a Mac, Apple's command line tools (`xcode-select --install`); on Windows, the installer from git-scm.com; on Linux, the system's package manager.
- Node.js LTS: the LTS installer from nodejs.org.
- PHP and Composer: the command php.new shows for the maker's system, such as `/bin/bash -c "$(curl -fsSL https://php.new/install/mac)"` on a Mac. It also installs the Laravel installer. Open a new terminal afterwards so the new tools are found.

Install nothing else. If an install fails or needs admin rights the maker doesn't have, tell them to ask IT.

## App folder

Once the interview gives the app a name:

1. Make its folder in the Apps folder, named in lowercase words joined by hyphens, for example `expense-claims`.
2. Add `docs/decision-record.md` from `assets/decision-record.md` with the status Draft, and `AGENTS.md` from `assets/pointer-agents.md`.
3. Start a git repository in the app's folder. If git has no name or email set, set them for this repository only: the maker's name and `maker@example.invalid`. Don't ask the maker for an email. Never add a remote: the app stays in local Git.
4. Commit straight away, so the app's git history starts with its first files.

## Setting up the project

The project goes into the app's folder, so its standard layout sits at the app's root.

- **Website or simple tool:** write `index.html` and any other pages straight into the app's folder, with no installer and no build step. Load the tools from their official CDNs in each page's `<head>`:

  ```html
  <link href="https://cdn.jsdelivr.net/npm/daisyui@5" rel="stylesheet" type="text/css" />
  <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js"></script>
  ```

- **Web app and PC program:** installers usually need an empty folder, and the app's folder already holds `docs/` and `AGENTS.md`. Create the project in `.scaffold/<app-folder-name>/` inside the app's folder, move everything from there into the app's folder (including hidden files such as `.gitignore` and `.env.example`), then remove `.scaffold`.
  - Create a Laravel project with `composer create-project laravel/laravel`, which asks no questions. If you use `laravel new` instead, decline Laravel Boost and any other AI add-ons, because they add their own AI instructions that clash with the app's `AGENTS.md`.
  - Create an Electron project with Electron's official starter, `npx create-electron-app@latest` with `--template=vite`, and add Tailwind CSS, daisyUI and Alpine.js through npm. Never load them from a CDN in Electron, because Electron apps load no remote content.
- **Phone use:** build the web app, then make it installable on phones with a web app manifest (the app's name, the company colour and a simple icon) and a minimal service worker that caches nothing. Use a well-known package only if it saves real work. Offline use and device features stay out of the build; record any the maker needs in handover part B for the review team to decide.

## Build standard

- Follow each framework's own conventions and built-in features. For Laravel: routes, controllers, Blade views and Eloquent models (standard MVC), migrations, factories and seeders, built-in validation and built-in authentication.
- Websites are plain HTML pages with Alpine.js for anything interactive, and no build tools or npm packages.
- Use the framework's own features, or an official or well-known package, before writing custom code. Add a package only if you can say in one line why it's needed, and record it in handover part B.
- Add no layers the framework doesn't use itself: no service or repository classes, interfaces, base classes or patterns beyond its conventions.
- Keep the code lean. This is a prototype, not a production system.
- Build the main tasks in the record one at a time, and commit after each.

## Data

- Websites keep their data in the browser's localStorage only, and never send it anywhere.
- Web app sample data comes from factories and seeders, with made-up names and values. Websites and PC programs use made-up example entries only where the app needs them.
- Imported CSV or Excel files are loaded by the app, never opened by you: read only their column headings. CSV uses PHP's built-in functions; Excel uses a well-known package such as Laravel Excel. Imports are stored where git ignores them (for Laravel, `storage/app/private`).
- Once the maker has entered or imported data, never wipe the database. Change it with new migrations.
- PostgreSQL must work by changing `.env` only. Use migrations and Eloquent, with no raw SQL and no SQLite-only features. For case-insensitive search, use Laravel's `whereLike`.
- Emails use the `log` mailer. Never set up real mail sending.
- Login, when needed, uses Laravel's built-in authentication with made-up sample accounts, so makers never get real credentials. Note in handover part B that it should be replaced with Laravel Socialite + Microsoft (Entra ID) sign-in.

## UI standard

- Use daisyUI components with a theme named "khind", built from the primary colour in the company settings. On websites, set the theme with daisyUI's theme variables in a `<style>` block. No custom CSS beyond the theme, and no inline styles.
- Every page uses one layout: a navbar with the app name, a "Prototype" badge and, if there's login, the user menu; then the page title, its main action button and the content.
- Lists are tables that scroll sideways on small screens, and summaries are cards. Dashboards show two or three key numbers in stat cards at the top, then Chart.js charts in the theme colours, each with a title and labelled axes.
- Every form field has a label. Errors appear next to the field in plain words, and what the maker typed is kept.
- Every list has an empty message that says what to do next, for example "No claims yet. Add the first one." Every save, change or removal shows a short success message.
- Every screen works at phone width.
- Labels and messages use the maker's own words, with no technical terms.
- Electron apps keep Electron's secure defaults (context isolation on, no Node.js access in pages) and load no remote content.

## Smoke checks

- Web apps, including phone use: 3 to 5 automated checks of the main tasks in the record with `php artisan test`, using their own test database, never the maker's.
- PC programs: 3 to 5 checks of the main tasks with Node's built-in test runner (`node --test`).
- Websites have no test runner: write the main tasks as a numbered list to click through, and have the maker try each one.
- No coverage targets and no other test suites.

## Checks

Run these before telling the maker the app is ready, and again before the handover:

1. Run the smoke checks fresh and read the result; for a website, that's the click-through list. Tell the maker in plain words which tasks passed.
2. Search the app's files for secrets: passwords, keys, tokens and connection strings. Only empty placeholders and made-up passwords for sample accounts are allowed.
3. Confirm that git ignores `.env`, database files and imported files where the app has them, and that none of them are tracked.
4. Confirm that sample data is made up and that you read no real records.
5. Check the UI standard: the Prototype badge, empty and success messages, phone width. For phone use, also check that the browser offers to install the app.
6. Start the app, give the maker the link, and ask them to try each main task. Note what they say.

Record the date and the result of each check in the decision record.

## Running the app

Keep it on this computer: never make it reachable from other devices or share its address.

- Website: open `index.html` in the maker's browser. No server is needed.
- Web app, including phone use: run `php artisan serve` with `npm run dev` alongside it, then open http://127.0.0.1:8000. The maker checks the phone layout in the browser at phone width, since phones can't reach this computer.
- PC program: `npm start`.
