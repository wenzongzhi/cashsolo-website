# CashSolo website

This repository contains the static website for CashSolo. English is the default language. German, Japanese, French and Simplified Chinese have their own URLs and work without JavaScript.

- [CashSolo mining software and documentation](https://github.com/wenzongzhi/cashsolo/tree/codex/product-v1)
- [Software releases](https://github.com/wenzongzhi/cashsolo/releases)
- [Website maintenance and GitHub Pages deployment](docs/website-maintenance.md)
- [Website verification](docs/website-verification.md)

## Build and preview

Use Python 3.10 or later from the root of this repository. The generator and tests use only the standard library.

```sh
python -m unittest discover -s tests
python build.py --output dist
python build.py --output dist --check
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open [the local preview](http://127.0.0.1:8080/). Stop the server with Ctrl+C. Edit the shared template, CSS and locale files, then rebuild. Keep generated files out of Git.

## Publishing

The configured Pages URL is `https://wenzongzhi.github.io/cashsolo-website/`. The [Pages workflow](.github/workflows/pages.yml) publishes only the verified `dist/` directory from `main`. A maintainer must first select GitHub Actions as the Pages source. Check the deployment result and all five public URLs before announcing availability.

[Apache License 2.0](LICENSE)
