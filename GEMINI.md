# Website Post-Change Verification Rule (`D:\mulesoft-hub`)

After finishing any edits to this website (or its companion sites `D:\niranjanpotter.github.io` and `D:\enterprise-integration-hub`):

1. Run `python D:\mulesoft-hub\scripts\verify_all_sites_post_change.py --fix` to sync counts, cross-site numbering, `llms.txt`, `llms-full.txt`, `feed.xml`, `sitemap.xml`, and `index.html` schema.
2. Run `python D:\mulesoft-hub\scripts\verify_all_sites_post_change.py --check` and ensure exit code `0`.
3. Stage explicit changed files only (never `git add -A`; leave pre-existing untracked `assets/img/cover-cloudhub-dlb-502.png` untouched unless asked) and push with `$env:GIT_TERMINAL_PROMPT="0"`.
4. After deployment propagates, run `python D:\mulesoft-hub\scripts\verify_all_sites_post_change.py --check --live` and ensure exit code `0`.
5. Submit any new/updated URLs to IndexNow (`key: b5905247b3806be94ce3724e080dbc15`) and keep all hosting/CDN configs on **\$0 free** tiers. Do not modify `assets/css/blog-portal*.css` or `assets/js/blog-portal*.js` unless explicitly asked.
