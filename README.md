# SmartShift Packers and Movers

A FastAPI and Jinja2 website for SmartShift Packers and Movers in Vellore, Tamil Nadu. It includes an animated moving journey, a four-step quote wizard, a printable moving checklist, a gallery and direct WhatsApp and phone links.

## Run locally

Use Python 3.12. From this folder, run:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --no-access-log
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell. Open [the local site](http://127.0.0.1:8000/).

## Update business information

| File | What it controls |
| --- | --- |
| `app/data/company.json` | Official contact details, moving types, optional business details, developer credit, positioning and testimonials |
| `app/data/services.json` | Nine moving services and the content of each dedicated service page |
| `app/data/service_areas.json` | Local and regional coverage enquiry locations |
| `app/data/recent_moves.json` | Reported completed moves and any approved project photos |
| `app/data/faqs.json` | Moving questions and answers |
| `app/config.py` | Navigation, gallery captions, checklist and journey stages |

The nine services and named coverage locations are enabled based on the supplied content brief. Set both `enabled` and `confirmed` to `true` for any future addition and restart the app. Disabled service detail routes return 404. Coverage enquiries remain subject to route and service availability. The office address is in Vellore.

A testimonial requires both `verified` and `consent`, plus approved `text` and `attribution`. Positioning statements can be disabled with `positioning_approved`.

### Owner confirmations before launch

- Verify the office address, exact Google Maps listing and WhatsApp account for `+91 93457 65925`.
- Approve the Vellore CMC to Veerakeralampudur, Tenkasi, project description and provide genuine images if publishing project photography.
- Review the privacy notice and terms before setting `LEGAL_APPROVED=true`.
- Supply the production domain and any official email, opening hours or developer URL intended for publication.

## Enquiry and privacy behaviour

Service links preselect the service in the quote wizard. The requirements step shows the relevant questions, and Pan India Relocation uses the selected load type to show its questions. The field definitions are maintained in `app/quote_fields.py`. Customers can select Flexible for their moving date. The server validates the selected service and includes only its submitted answers in the review and WhatsApp draft.

On Cloudflare, the browser validates and reviews the details locally. When using the FastAPI server, it validates those details in a same-origin request. On both versions, the WhatsApp action opens a draft. The visitor sends it from WhatsApp. [WhatsApp Help Center](https://faq.whatsapp.com/5913398998672934/).

The website stores no enquiry database. Cloudflare receives only requests for the published pages and assets. The FastAPI server marks the private enquiry responses with `Cache-Control: no-store`. Moving addresses and other personal form answers stay out of the site's query strings.

The checklist stores only task identifiers on the device. The homepage intro plays for 4.5 seconds on a normal page load, with a Skip intro button and support for reduced-motion preferences. Bootstrap, motion libraries, fonts and images are hosted by this application. Analytics, tracking and embedded maps are absent in the default configuration. If you enable a Google Maps embed, review the privacy notice for the embedded service.

Security headers are set by the application and include a content security policy, referrer policy and framing restrictions. The Cloudflare export applies security headers through `_headers` and blocks native form submissions with its Content Security Policy. On the FastAPI server, POST bodies are capped, and Jinja escapes submitted values. Keep access logs and request-body capture disabled for any server-hosted enquiry routes. Reference: [OWASP Secure Headers Project](https://secure-headers-project.owasp.org/response-headers/).

## Deploy to Cloudflare Free

The build renders the homepage, service pages, sitemap, and branded error page into `dist`. Cloudflare serves the result as static assets. The quote wizard, contact review, and WhatsApp drafts run in the browser. A phone link and general WhatsApp enquiry are available when JavaScript is disabled. [Cloudflare Static Assets](https://developers.cloudflare.com/workers/static-assets/).

### Build the deployable folder

Run these commands from the `smartshift-website` directory with a Python 3.12 environment activated. The complete output goes into `dist`.

```sh
python -m pip install -r requirements.txt
python -m scripts.build_cloudflare
```

For production, set `SITE_URL` to the exact public HTTPS origin in `.env` or your build variables. Set `HTTPS_ONLY=true` when serving over HTTPS. Set `ALLOW_INDEXING=true` for the approved production deployment, and set `LEGAL_APPROVED=true` after the owner reviews the legal pages. Without `SITE_URL`, the build leaves indexing disabled and the sitemap empty. Rebuild after changing settings or content.

### Workers Static Assets

The supplied `wrangler.jsonc` configures an assets-only Worker and runs `python3 -m scripts.build_cloudflare` before Wrangler serves or uploads assets. After installing `requirements.txt` into your Python environment, preview it with Node.js and Wrangler:

```sh
npx wrangler dev --port 8787
```

Open [the Cloudflare preview](http://127.0.0.1:8787/). To deploy from your own Cloudflare account, set `name` in `wrangler.jsonc` to your existing Worker name if applicable, set your production build variables, then run:

```sh
npx wrangler login
npx wrangler deploy
```

For a Git-connected Workers build, set the root directory to `/` for this repository, allow the automatic dependency install, leave the dashboard build command empty, and use `npx wrangler deploy` as the deploy command. Wrangler creates `dist` during deployment, including from a fresh checkout. Set production build variables in the Worker’s **Settings → Build**. [Workers Builds settings](https://developers.cloudflare.com/workers/ci-cd/builds/configuration/) · [Wrangler custom builds](https://developers.cloudflare.com/workers/wrangler/custom-builds/).

### Existing Cloudflare Pages project

- For Direct Upload, upload the contents of `dist` to your Pages project. With Wrangler, use `npx wrangler pages deploy dist --project-name YOUR_PAGES_PROJECT`.
- For Git integration, use framework preset **None**, build command `python -m pip install -r requirements.txt && python -m scripts.build_cloudflare`, and build output directory `dist`. Set the root directory to `smartshift-website` if your Git repository starts in its parent folder. Configure the production build variables in Pages settings.

[Pages static HTML guide](https://developers.cloudflare.com/pages/framework-guides/deploy-anything/) · [Pages build settings](https://developers.cloudflare.com/pages/configuration/build-configuration/).

## Deploy to a Python server

1. Build for Python 3.12 on an ASGI host or use the supplied Dockerfile. Configure the hosting platform to check `/health`.
2. Bind the custom domain with the host’s DNS and TLS instructions. Confirm HTTPS and redirect HTTP at the ingress. Supply the exact HTTPS origin using `SITE_URL`; it enables canonical metadata, Open Graph URLs, structured data and sitemap URLs.
3. Set `HTTPS_ONLY=true` after HTTPS is in place. It enables HSTS. Set `ALLOW_INDEXING=true` on approved production deployments. Keep indexing disabled while reviewing a preview. If a preview must be private, use access control provided by the host.
4. Apply the approved business settings and verify the domain, directions, calling and WhatsApp flows on a mobile device. Check the sitemap and robots file through the deployed domain.

With a managed Python host:

```sh
python -m pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --no-access-log
```

With Docker:

```sh
docker build -t smartshift-website .
docker run --rm --env-file .env -p 8000:8000 smartshift-website
```

Copy `.env.example` to `.env` and fill it in for the Docker example. Set the container port to match `PORT` if your host assigns a different value.

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -m "not browser"
python -m playwright install chromium
python -m pytest -m browser
```

Set `PLAYWRIGHT_CHANNEL=chrome` to test with a local Chrome installation. Browser tests start a loopback server and cover public pages, validation, the moving journey, reduced motion, eight viewport widths, lightbox, mobile controls, FAQ, browser history, persistence and asset loading. The tests use sample enquiry data and inspect WhatsApp URLs without sending messages.

See [verification results](TESTING.md). Reference screenshots are under [screenshots](screenshots/). The service-detail screenshot shows the Home Shifting page. The Recent Moves screenshot shows the Vellore CMC–Tenkasi case study.

## Visual assets

The original logo is preserved byte-for-byte at `app/static/images/logos/smartshift-original.png`. Small WebP copies of the logo are used for responsive delivery. The supplied SmartShift promotional artwork was converted to WebP. The branded hero and gallery are generated illustrations, with the exact logo image composited onto them. They are not photographs of SmartShift’s actual people, vehicles or projects. See [the visual asset notes](ASSETS.md) for paths and ImageGen prompts. Local library and font terms are included alongside the bundled files.
