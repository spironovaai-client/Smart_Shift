import os
from pathlib import Path
import socket
from threading import Thread
from time import monotonic, sleep
from urllib.parse import parse_qs, urlsplit

import pytest
import uvicorn
from playwright.sync_api import expect, sync_playwright

from app.config import SERVICES
from app.main import app
from app.routers.pages import PAGES
from app.utils.validators import local_today

pytestmark = pytest.mark.browser
SCREENSHOTS = Path(__file__).resolve().parents[1] / "screenshots"


@pytest.fixture(scope="module")
def site():
    with socket.socket() as bound:
        bound.bind(("127.0.0.1", 0))
        addr, port = bound.getsockname()
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", access_log=False))
        thread = Thread(target=server.run, kwargs={"sockets": [bound]}, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 10
            while not server.started and thread.is_alive() and monotonic() < deadline:
                sleep(.01)
            assert server.started
            yield f"http://{addr}:{port}"
        finally:
            server.should_exit = True
            thread.join(timeout=5)


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        channel = os.getenv("PLAYWRIGHT_CHANNEL")
        instance = playwright.chromium.launch(**({"channel": channel} if channel else {}))
        yield instance
        instance.close()


@pytest.fixture
def clean_page(browser):
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    problems = []
    page.on("pageerror", lambda error: problems.append(str(error)))
    page.on("console", lambda message: problems.append(message.text) if message.type == "error" else None)
    page.on("response", lambda response: problems.append(f"{response.status} {response.url}") if response.status >= 400 else None)
    yield page
    context.close()
    assert not problems


def test_all_pages_links_and_resources(clean_page, site):
    page = clean_page
    for route in ["/", "/services", *PAGES]:
        page.goto(site + route, wait_until="networkidle")
        assert page.locator("h1").count() == 1
        assert page.locator("meta[name=description]").get_attribute("content")
        assert page.locator("footer a[href='tel:+919345765925']").count() == 1
        page.evaluate("""() => {
          document.querySelectorAll('img[loading=lazy]').forEach(image => image.loading='eager');
        }""")
        page.wait_for_function("""() =>
          [...document.querySelectorAll('img[src]')].every(image => image.complete && image.naturalWidth)
        """)
    page.goto(site)
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Skip to content")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()
    services = page.get_by_role("navigation", name="Main navigation").locator(".service-nav")
    services.get_by_text("Services", exact=True).click()
    expect(page).to_have_url(site + "/#main")
    expect(services.get_by_role("link", name="All moving services")).to_be_visible()
    page.keyboard.press("Escape")
    expect(services.get_by_role("link", name="All moving services")).to_be_hidden()
    services.locator("summary").press("Enter")
    services.get_by_role("link", name="Moving checklist", exact=True).click()
    expect(page).to_have_url(site + "/moving-checklist")
    page.go_back()
    expect(page).to_have_url(site + "/#main")
    page.go_forward()
    expect(page).to_have_url(site + "/moving-checklist")


@pytest.mark.parametrize("width", [320, 360, 390, 430, 768, 1024, 1440, 1920])
def test_responsive_and_mobile_navigation(browser, site, width):
    context = browser.new_context(viewport={"width": width, "height": 900}, reduced_motion="reduce", is_mobile=width < 751, has_touch=width < 751)
    page = context.new_page()
    for route in ["/", "/get-quote", "/services", "/gallery", "/contact"]:
        page.goto(site + route)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (route, width)
    page.goto(site)
    actions = page.get_by_role("navigation", name="Moving enquiry actions")
    if width <= 750:
        expect(actions.get_by_role("link", name="Call Now")).to_have_attribute("href", "tel:+919345765925")
        expect(actions.get_by_role("link", name="Get Quote")).to_be_visible()
    else:
        expect(actions).to_be_hidden()
    if width <= 1080:
        toggle = page.get_by_role("button", name="Open navigation menu")
        toggle.click()
        dialog = page.get_by_role("dialog", name="Explore SmartShift")
        expect(dialog).to_be_visible()
        page.keyboard.press("Escape")
        expect(toggle).to_be_focused()
        toggle.click()
        services = dialog.locator(".service-nav")
        services.get_by_text("Services", exact=True).click()
        expect(page).to_have_url(site + "/")
        expect(services.get_by_role("link", name="All moving services")).to_be_visible()
        services.get_by_role("link", name="Part Load Transfers").click()
        expect(page).to_have_url(site + "/services/part-load-transfers")
        toggle.click()
        dialog.get_by_role("link", name="Contact Us").click()
        expect(page).to_have_url(site + "/contact")
    context.close()


@pytest.mark.parametrize("width,height,text_scale", [(1510, 775, 1), (1024, 690, 1.25), (390, 844, 1)])
def test_home_hero_copy_stays_clear_of_header_and_quote(browser, site, width, height, text_scale):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
    try:
        page.goto(site, wait_until="networkidle")
        page.evaluate("(scale) => document.documentElement.style.fontSize = scale * 100 + '%'", text_scale)
        page.evaluate("document.fonts.ready")
        expect(page.locator(".intro")).to_be_hidden(timeout=6500)
        expect(page.locator(".hero .eyebrow")).to_have_text("YOUR TRUSTED MOVING PARTNER")
        expect(page.locator("#hero-title")).to_have_text("We Don't Just Move Things. We Relocate Your Life with Care.")
        expect(page.locator(".hero-actions a")).to_have_count(4)
        bounds = {
            selector: page.locator(selector).bounding_box()
            for selector in (".site-header", ".hero .eyebrow", "#hero-title", ".hero-copy", ".hero-utilities", "#quick-quote")
        }
        header, eyebrow, heading, copy, utilities, quote = bounds.values()
        assert eyebrow["y"] >= header["y"] + header["height"] + 12
        assert heading["y"] >= eyebrow["y"] + eyebrow["height"]
        assert utilities["y"] >= copy["y"] + copy["height"]
        assert quote["y"] >= utilities["y"] + utilities["height"]
        assert page.evaluate("""() => [...document.querySelectorAll('#hero-title span')]
            .every(line => line.firstElementChild.getBoundingClientRect().bottom <= line.getBoundingClientRect().bottom)
        """)
    finally:
        page.close()


def test_quote_wizard_and_contact_review(clean_page, site):
    page = clean_page
    page.goto(site)
    page.locator("#quick-pickup").fill("Vellore & அருகில்")
    page.locator("#quick-destination").fill("Katpadi")
    page.locator("#quick-moving_date").fill(local_today().isoformat())
    page.locator("#quick-moving_type").select_option("Home Shifting")
    page.get_by_role("button", name="Get My Free Quote").click()
    expect(page.locator("[data-marker]").first).to_have_attribute("aria-current", "step")
    page.get_by_role("button", name="Continue").click()
    expect(page.locator("#name")).to_be_focused()
    page.locator("#name").fill("Asha Test")
    page.locator("#phone").fill("042")
    page.get_by_role("button", name="Continue").click()
    expect(page.locator("#phone")).to_be_focused()
    page.locator("#phone").fill("93457 60000")
    page.get_by_role("button", name="Continue").click()
    expect(page.locator("#pickup")).to_have_value("Vellore & அருகில்")
    expect(page.locator("#destination")).to_have_value("Katpadi")
    page.get_by_role("button", name="Continue").click()
    expect(page.locator("#moving_type")).to_have_value("Home Shifting")
    page.locator("#property_size").select_option("2 BHK")
    page.locator("#pickup_floor").fill("2")
    page.locator("#packing_assistance").select_option("Yes")
    page.locator("#notes").fill("Two chairs & a table")
    page.get_by_role("button", name="Previous").click()
    expect(page.locator("#pickup")).to_have_value("Vellore & அருகில்")
    page.get_by_role("button", name="Continue").click()
    expect(page.locator("#pickup_floor")).to_have_value("2")
    page.get_by_role("button", name="Review Enquiry").click()
    expect(page.get_by_role("heading", name="Review Your Requirements")).to_be_focused()
    target = page.get_by_role("link", name="Open WhatsApp").get_attribute("href")
    message = parse_qs(urlsplit(target).query)["text"][0]
    assert "Two chairs & a table" in message and "Packing Assistance Required: Yes" in message
    page.get_by_text("Edit your details", exact=True).click()
    expect(page.locator("#name")).to_have_value("Asha Test")
    assert "Asha" not in page.url and "042" not in page.url
    assert page.evaluate("JSON.stringify(localStorage)") == "{}"

    page.goto(site + "/contact")
    page.locator("#name").fill("Asha Test")
    page.locator("#phone").fill("9345760000")
    page.locator("#message").fill("Can I enquire about a move?")
    page.get_by_role("button", name="Review My Enquiry").click()
    expect(page.get_by_role("heading", name="Review Your Requirements")).to_be_visible()


def test_mobile_quote_switches_service_and_excludes_previous_answers(browser, site):
    context = browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", is_mobile=True, has_touch=True)
    try:
        page = context.new_page()
        page.goto(site + "/get-quote?type=car-transportation")
        page.locator("#name").fill("Asha Test")
        page.locator("#phone").fill("9345760000")
        page.get_by_role("button", name="Continue").click()
        page.locator("#pickup").fill("Katpadi")
        page.locator("#destination").fill("Coimbatore")
        page.get_by_role("button", name="Continue").click()
        expect(page.locator("#moving_type")).to_have_value("Car Transportation")
        page.locator("#car_make_model").fill("Toyota Glanza")
        page.get_by_label("Flexible", exact=True).check()
        expect(page.locator("#moving_date")).to_be_disabled()
        page.locator("#moving_type").select_option("Pan India Relocation")
        expect(page.locator("#car_make_model")).to_be_hidden()
        expect(page.locator("#car_make_model")).to_be_disabled()
        page.locator("#load_type").select_option("Bike Transportation")
        page.get_by_role("button", name="Review Enquiry").click()
        expect(page.locator("#two_wheeler_type")).to_be_focused()
        page.locator("#two_wheeler_type").select_option("Scooter")
        page.locator("#bike_make_model").fill("Honda Activa")
        page.get_by_role("button", name="Review Enquiry").click()
        target = page.get_by_role("link", name="Open WhatsApp").get_attribute("href")
        message = parse_qs(urlsplit(target).query)["text"][0]
        assert "Load Type: Bike Transportation" in message and "Preferred Moving Date: Flexible" in message
        assert "Make and Model: Honda Activa" in message and "Toyota Glanza" not in message
        page.get_by_text("Edit your details", exact=True).click()
        page.get_by_role("button", name="Continue").click()
        page.get_by_role("button", name="Continue").click()
        expect(page.locator("#bike_make_model")).to_have_value("Honda Activa")
    finally:
        context.close()


def test_checklist_gallery_faq_and_reduced_motion(clean_page, site):
    page = clean_page
    page.goto(site)
    expect(page.locator(".intro")).to_be_hidden()
    assert not page.evaluate("!!window.Lenis")
    page.goto(site + "/moving-checklist")
    item = page.get_by_label("Decide your preferred moving date")
    page.evaluate("localStorage.setItem('smartshift-checklist-v1', '[\"1-1\"]')")
    page.reload()
    expect(item).to_be_checked()
    item.uncheck()
    item.check()
    page.reload()
    expect(item).to_be_checked()
    expect(page.get_by_role("status")).to_have_text("1 of 19 complete")
    page.goto(site + "/gallery")
    first = page.get_by_role("link", name="View household packing image")
    first.press("Enter")
    expect(page.get_by_role("dialog")).to_be_visible()
    page.keyboard.press("ArrowRight")
    expect(page.locator(".lightbox figcaption")).to_contain_text("Furniture Packing")
    page.keyboard.press("Escape")
    expect(first).to_be_focused()
    page.goto(site + "/faq")
    question = page.get_by_role("button", name="How can I request a quotation?")
    question.press("Enter")
    expect(question).to_have_attribute("aria-expanded", "true")


def test_journey_motion_and_home_intro(browser, site):
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    issues = []
    page.on("pageerror", lambda error: issues.append(str(error)))
    page.on("console", lambda message: issues.append(message.text) if message.type == "error" else None)
    page.goto(site)
    intro = page.get_by_role("dialog", name="SmartShift introduction")
    expect(intro).to_be_visible()
    page.wait_for_function("""() => {
        const dialog = document.querySelector('.intro');
        return dialog.open && dialog.getAnimations().some(animation =>
            animation.effect.getTiming().duration === 4500 && animation.currentTime >= 4000
        );
    }""", timeout=6500)
    expect(intro).to_be_hidden(timeout=2500)
    page.wait_for_function("!!window.ScrollTrigger && !!window.Lenis")
    page.locator(".chapter").nth(3).scroll_into_view_if_needed()
    expect(page.locator(".journey-truck")).not_to_have_attribute("transform", "translate(111 301)")
    page.reload(wait_until="domcontentloaded")
    expect(intro).to_be_visible()
    intro.get_by_role("button", name="Skip intro").click()
    expect(intro).to_be_hidden()
    page.goto(site + "/?direct=1#quick-quote")
    expect(intro).to_be_hidden()
    assert not issues
    context.close()


def test_reference_screenshots(browser, site):
    SCREENSHOTS.mkdir(exist_ok=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()

    def capture(route, name, full=True):
        page.goto(site + route, wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=SCREENSHOTS / f"{name}.png", full_page=full, animations="disabled")

    capture("/", "home-desktop", full=False)
    capture("/services", "services")
    capture("/get-quote", "quote")
    capture("/contact", "contact")
    capture("/recent-moves", "recent-moves")
    page.goto(site + "/how-we-work", wait_until="networkidle")
    page.locator(".journey").screenshot(path=SCREENSHOTS / "journey.png", animations="disabled")
    service = SERVICES[0]
    capture(f"/services/{service['slug']}", "service-detail-preview")
    context.close()

    mobile = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, reduced_motion="reduce")
    page = mobile.new_page()
    capture("/", "home-mobile", full=False)
    mobile.close()
