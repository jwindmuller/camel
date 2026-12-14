# joaquin.windmuller.ca

The site is built with Jekyll and deployed to GitHub Pages from the `content`
branch by `.github/workflows/deploy.yml`.

## Local development

Install Ruby and Bundler, then run:

```sh
bundle install
python3 scripts/generate-archives.py
bundle exec jekyll serve
```

Jekyll serves the site at `http://localhost:4000`.

## GitHub Pages setup

1. In the repository's **Settings → Pages**, select **GitHub Actions** as the
   build and deployment source.
2. Configure DNS for `joaquin.windmuller.ca` to point to GitHub Pages, then set
   the custom domain to `joaquin.windmuller.ca` in the Pages settings.
3. Push changes to `content`; the workflow builds and publishes the site.

Articles live in `_posts/`; existing URLs are recorded in each post's
`permalink` front matter. Add new posts there using Jekyll's
`YYYY-MM-DD-title.md` naming convention, then regenerate the archive pages
with `python3 scripts/generate-archives.py`.
