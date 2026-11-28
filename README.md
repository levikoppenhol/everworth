# everworth

The Everworth website, live at https://everworth.org.

- `public/index.html` is the page Netlify serves. It's one self-contained file.
- `src/` holds the template and the build script that produce it. Netlify doesn't publish this folder.
- `netlify.toml` tells Netlify to publish `public/`, with no build step.
