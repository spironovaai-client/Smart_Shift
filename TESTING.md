# Verification

Tested on 11 December 2026 with Python 3.12, Pytest and Playwright using installed Chrome.

- 55 backend cases cover page routes, the nine service entries and their publication controls, the recent move, area coverage, metadata, sitemap and robots, original logo integrity, custom errors, Cloudflare static export, stylesheet versioning, service-specific enquiry validation, flexible dates and WhatsApp encoding.
- 17 browser cases cover navigation and history, quote and contact review, changing services during a quote, checklist persistence, gallery keyboard controls, FAQs, reduced motion, journey animation and hero text positioning on desktop and mobile. Layouts were checked at 320, 360, 390, 430, 768, 1024, 1440 and 1920 pixels. The browser suite also captures the screenshots in this project.
- WhatsApp was verified through its generated destination URL and decoded draft text. The tests did not send a message or place a call.

## Cloudflare preview

Wrangler 4.173.1 served the static build locally as Workers Static Assets and as Pages. The Pages preview returned all 22 public pages, the JSON health endpoint and the branded 404. Chrome checks covered quick-quote prefill and reset, Pan India load selection, date validation, contact validation and WhatsApp draft encoding. Those enquiry flows made zero POST requests. The Workers deployment dry run succeeded.

## Lighthouse homepage lab results

Before the hero layout fix, Lighthouse 13 ran against the local server with a test HTTPS canonical domain and indexing enabled for the audit. The delivered default configuration keeps indexing disabled.

| Profile | Performance | Accessibility | Best practices | SEO | LCP | CLS | Total blocking time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mobile | 100 | 100 | 100 | 100 | 1.6 s | 0.002 | 0 ms |
| Desktop | 100 | 100 | 100 | 100 | 0.4 s | 0.001 | 0 ms |

The audit did not measure field INP. Audit the live site after deployment to measure production performance.

The development machine had Docker CLI installed with its daemon stopped, so the container build was not executed. The production Uvicorn command was exercised locally with the shipped Python dependencies.
