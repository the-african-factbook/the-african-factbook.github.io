# The African Factbook — website

Static site for GitHub Pages: history and economics of Africa, told with real data.

| Step | Command |
|---|---|
| Brand kit (logo, profile pictures, covers, favicon) | `..\history_econ_channel\.venv\Scripts\python.exe tools/01_make_logo.py` |
| Story content from the video project | `..\history_econ_channel\.venv\Scripts\python.exe tools/00_collect_content.py` |
| Build pages | `..\history_econ_channel\.venv\Scripts\python.exe tools/02_build_site.py` |

- Site settings and social links: `content/site.json`.
- Stories: `content/stories/<slug>.json` plus images in `assets/img/<slug>/`. When a video is on YouTube, put its ID in `youtube_id` and rebuild; the page then embeds it and the chapter list links to timestamps.
- Brand files for Facebook, YouTube and X: `assets/brand/` (`profile_*.png`, `cover_facebook_1640x624.png`, `banner_youtube_2560x1440.png`, `header_x_1500x500.png`).
- The logo is drawn in code from vector shapes and the Natural Earth Africa outline.
