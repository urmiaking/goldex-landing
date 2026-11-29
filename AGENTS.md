# Qirato landing agent guide

Read the [README](README.md) and check the branch before editing. This checkout serves `qirato.ir` from `master` in `urmiaking/goldex-landing`. The same repository's `main` branch serves the separate GoldEx site.

- [index.html](index.html) owns Persian RTL content, FAQ, structured data and sale/activation links. Keep HTML and JSON-LD consistent. Current package pricing is by sales enquiry. Preserve `#activation-guide`, which the Windows app opens from the licence lock and settings.
- [css/main.css](css/main.css) owns style tokens. `platforms.css` and `sales.css` own device, package and enquiry layouts. Preserve Vazirmatn, keyboard/focus behaviour, reduced motion, mobile layout and the credits in the [device asset guide](docs/device-assets.md).
- [js/downloads.js](js/downloads.js) selects published Android and Windows assets independently from GoldEx Companion release metadata. Keep the Android direct-APK and Windows releases-page fallbacks and keep QR aligned with the official Android fallback. [js/ticker.js](js/ticker.js) uses sample data.
- [The Qirato workflow](.github/workflows/deploy-qirato-landing.yml) sends a static archive to the installed [deployment command](deployment/deploy_qirato.py). Keep the archive scope and Qirato-only service target. Markdown outside deployment paths does not trigger publication. Use `[skip ci]` when publishing a documentation-only commit with Actions explicitly disabled for the task.
- For site code changes, use the [local checks](README.md#بررسی) and review any touched viewport, RTL text or contact link. For Markdown-only edits, validate links and the final diff. Historical records in [docs/deployments](docs/deployments/) describe their dates and deployment method.
