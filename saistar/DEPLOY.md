# Putting SaiStar online at saistars.com

## Step 1: Get the website files

Do not copy the code out of the Claude artifact. The artifact's main page is a
preview fragment that the Claude viewer wraps in its own page, so on its own it
is not a complete web page.

Use the ready-made folder instead. It holds the complete pages, the images and
the files search engines need:

- **Easiest:** download `saistars-site.zip`, unzip it, and you have a folder
  with everything.
- **From GitHub:** the same files are in `saistar/site/` on the branch
  `claude/admiring-wozniak-wxawpi`.

What is inside:

```
saistars-site/
├── index.html          home page
├── industrial.html     Industrial projects
├── academic.html       Academic projects
├── capability.html     Capability statement (printable)
├── assets/             logo, favicon and founder photos
├── robots.txt          tells search engines they may index the site
├── sitemap.xml         list of pages for Google and Bing
└── CNAME               domain name (used by GitHub Pages; harmless elsewhere)
```

Check it: double-click `index.html`. It opens in your browser, and every link
and image should work. No build step, framework or server code is needed; it is
a plain static site.

## Step 2: Choose a host (free options)

Any static host works. Two good choices:

- **Cloudflare Pages:** create a project, then "Upload assets" and drop the
  unzipped folder.
- **Netlify:** sign in, open "Add new site", choose "Deploy manually", and drag
  the folder onto the page.

GitHub Pages also works if you put the folder's files in a repository.

## Step 3: Connect saistars.com

In the host's "Custom domain" settings, add `saistars.com` and
`www.saistars.com`. Then, at the company where you registered the domain,
create the DNS records the host shows you. These are usually:

- an A, ALIAS or CNAME record for `saistars.com`
- a CNAME record for `www`

HTTPS turns on automatically once DNS works. This takes minutes to a few hours.

## Step 4: Email

The site shows **contact@saistars.com**. Create that mailbox, or an alias that
forwards to your existing inbox:

- Cloudflare Email Routing (free) or your registrar's forwarding service
- Google Workspace or Microsoft 365 for a full mailbox

The contact form opens the visitor's email app, already addressed to
contact@saistars.com, so it needs no server.

## Updating the site later

Edit the files in `src/`, run `python3 build.py` from the `saistar/` folder,
then upload the new `site/` folder (or `saistars-site.zip`) again.
