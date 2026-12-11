from ..config import AREAS, COMPANY, SITE_URL, active


def structured_data(path, title, service=None):
    if not SITE_URL:
        return None
    business = {
        "@type": "MovingCompany", "@id": f"{SITE_URL}/#smartshift", "url": SITE_URL,
        "name": COMPANY["name"], "telephone": COMPANY["phone"],
        "logo": f"{SITE_URL}/static/images/logos/smartshift-original.png",
        "image": f"{SITE_URL}/static/images/common/smartshift-promotion.webp",
        "areaServed": [
            *({"@type": "Place", "name": item["name"]} for item in active(AREAS)),
            {"@type": "AdministrativeArea", "name": COMPANY["region"]},
            {"@type": "Country", "name": "India"},
        ],
        "address": {
            "@type": "PostalAddress", "streetAddress": COMPANY["street"],
            "addressLocality": COMPANY["city"], "addressRegion": COMPANY["region"],
            "postalCode": COMPANY["postal_code"], "addressCountry": COMPANY["country"],
        },
    }
    graph = [business]
    if path != "/":
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"}]
        if service:
            crumbs.append({"@type": "ListItem", "position": 2, "name": "Services", "item": f"{SITE_URL}/services"})
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": service["title"] if service else title.split(" | ")[0], "item": SITE_URL + path})
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if service:
        graph.append({
            "@type": "Service", "name": service["title"], "description": service["description"],
            "url": SITE_URL + path, "provider": {"@id": business["@id"]},
        })
    return {"@context": "https://schema.org", "@graph": graph}
