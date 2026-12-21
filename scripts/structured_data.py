"""Public Schema.org entities for the TOLF Network Suite homepages."""
import json

BASE = "https://tolf.is/"
ORG_ID = BASE + "#organization"
WEBSITE_ID = BASE + "#website"
CONTEXT = "https://schema.org"

# Corporate details are published at https://vpn.tolf.is/en/contact.html.
SERVICES = (
    ("vpn", "TOLF VPN", "https://vpn.tolf.is/en/", "VPN"),
    ("smart-dns", "TOLF Smart DNS", "https://smartdns.tolf.is/", "Encrypted DNS"),
    ("configurator", "TOLF Configurator", "https://configurator.tolf.is/", "VPN and DNS profile configuration"),
)


def homepage_entities(language, title, description):
    canonical = f"{BASE}{language}/"
    organization = {
        "@context": CONTEXT,
        "@type": "Organization",
        "@id": ORG_ID,
        "name": "TOLF",
        "legalName": "SIA TOLF",
        "alternateName": "TOLF Network Suite",
        "url": BASE,
        "description": description,
        "logo": BASE + "tolf-logo-star.svg",
        "identifier": {"@type": "PropertyValue", "propertyID": "Latvian company registration number", "value": "40203551237"},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Brīvības iela 101–6",
            "addressLocality": "Rīga",
            "postalCode": "LV-1001",
            "addressCountry": "LV",
        },
        "email": "support@tolf.is",
        "telephone": "+372 698 0470",
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "support@tolf.is",
            "telephone": "+372 698 0470",
            "url": "https://vpn.tolf.is/en/contact.html",
        },
    }
    services = [
        {"@context": CONTEXT, "@type": "Service", "@id": BASE + "#" + slug,
         "name": name, "url": url, "serviceType": kind, "provider": {"@id": ORG_ID}}
        for slug, name, url, kind in SERVICES
    ]
    webpage = {
        "@context": CONTEXT,
        "@type": "WebPage",
        "@id": canonical + "#webpage",
        "url": canonical,
        "name": title,
        "description": description,
        "inLanguage": language,
        "isPartOf": {"@type": "WebSite", "@id": WEBSITE_ID, "url": BASE,
                     "name": "TOLF Network Suite", "publisher": {"@id": ORG_ID},
                     "inLanguage": ["en", "ru", "lv"]},
        "about": [{"@id": ORG_ID}] + [{"@id": service["@id"]} for service in services],
    }
    return [webpage, organization, *services]


def homepage_jsonld(language, title, description):
    return "\n".join(
        '<script type="application/ld+json">' +
        json.dumps(entity, ensure_ascii=False).replace("<", "\\u003c") + '</script>'
        for entity in homepage_entities(language, title, description)
    )
