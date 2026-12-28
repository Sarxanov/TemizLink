#!/usr/bin/env python3
"""TəmizLink: linklərdəki izləmə hissələrini lokal olaraq təmizləyir."""
import argparse
import re
import sys
from urllib.parse import parse_qs, unquote_plus, urlsplit, urlunsplit

__version__ = "1.0.0"

def _group(reason, keys):
    return dict.fromkeys(keys.lower().split(), reason)

# Bütün saytlarda silinənlər (müqayisə böyük/kiçik hərfə baxmır)
GLOBAL = {
    **_group("Google reklam izləməsi", "gclid dclid gbraid wbraid gclsrc gad_source gad_campaignid"),
    **_group("reklam klik ID-si", "fbclid msclkid twclid ttclid yclid li_fat_id rdt_cid epik"),
    **_group("email izləməsi", "mc_cid mc_eid mkt_tok _hsenc _hsmi vero_id oly_enc_id oly_anon_id"),
    **_group("analitika ID-si", "_ga _gl"),
    **_group("Instagram paylaşım kodu", "igsh igshid"),
}

# Yalnız göstərilən saytda (və subdomenlərində) silinənlər
AMAZON = ("amazon.com", "amazon.de", "amazon.co.uk", "amazon.com.tr",
          "amazon.fr", "amazon.it", "amazon.es", "amazon.ae")
_X = _group("X paylaşım izləməsi", "s t")
SITE = {
    "youtube.com": _group("YouTube paylaşım izləməsi", "si feature pp"),
    "youtu.be": _group("YouTube paylaşım izləməsi", "si feature pp"),
    "spotify.com": _group("Spotify paylaşım kodu", "si"),
    "tiktok.com": _group("TikTok paylaşım izləməsi",
                         "_t _r is_from_webapp sender_device share_app_id share_link_id"),
    "x.com": _X,
    "twitter.com": _X,
    "linkedin.com": _group("LinkedIn izləməsi", "trackingId refId trk rcm"),
    "reddit.com": _group("Reddit paylaşım izləməsi", "share_id rdt"),
    **{d: _group("Amazon izləməsi", "tag ref ref_ qid sr crid sprefix linkCode") for d in AMAZON},
}

# Başqa linki içinə bükən yönləndiricilər: (host, yol) -> parametr
WRAPPERS = {
    ("google.com", "/url"): ("q", "url"),
    ("google.az", "/url"): ("q", "url"),
    ("l.facebook.com", "/l.php"): ("u",),
    ("lm.facebook.com", "/l.php"): ("u",),
    ("l.instagram.com", "/"): ("u",),
    ("youtube.com", "/redirect"): ("q",),
    ("out.reddit.com", "/"): ("url",),
    ("vk.com", "/away.php"): ("to",),
    ("steamcommunity.com", "/linkfilter/"): ("u", "url"),
}

# Bu parametrlər varsa link imzalanıb: dəyişsək, işləməyə bilər
SIGNATURES = {"x-amz-signature", "x-goog-signature", "signature", "sig", "hmac"}

URL_RE = re.compile(r"""https?://[^\s<>"'`]+""", re.I)

def _matches(host, domain):
    return host == domain or host.endswith("." + domain)

def _key(pair):
    return unquote_plus(pair.split("=", 1)[0]).lower()

def unwrap(url):
    """Bükülmüş linkdən əsl ünvanı şəbəkəyə çıxmadan götürür."""
    parts = urlsplit(url)
    host = (parts.hostname or "").removeprefix("www.")
    query = parse_qs(parts.query)
    for name in WRAPPERS.get((host, parts.path or "/"), ()):
        target = query.get(name, [""])[0]
        if target.lower().startswith(("http://", "https://")):
            return target
    return url

def clean(url):
    """(təmiz_link, [(nə, niyə), ...]) qaytarır."""
    parts = urlsplit(url)
    host = (parts.hostname or "").rstrip(".")
    pairs = [p for p in parts.query.split("&") if p]
    if any(_key(p) in SIGNATURES for p in pairs):
        return url, [("imzalı link", "xarab olmasın deyə toxunulmadı")]

    rules = dict(GLOBAL)
    for domain, extra in SITE.items():
        if _matches(host, domain):
            rules.update(extra)

    kept, removed = [], []
    for pair in pairs:
        key = _key(pair)
        if key.startswith("utm_"):
            removed.append((key, "kampaniya izləməsi"))
        elif key in rules:
            removed.append((key, rules[key]))
        else:
            kept.append(pair)

    path = parts.path
    if any(_matches(host, d) for d in AMAZON):
        product = re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})(?=/|$)", path)
        if product and path != "/dp/" + product[1]:
            path = "/dp/" + product[1]
            removed.append(("yol", "Amazon linkindəki artıq hissə"))

    pieces = parts.fragment.split("&")
    fragment = "&".join(p for p in pieces if not p.lower().startswith("utm_"))
    if fragment != parts.fragment:
        removed.append(("#utm", "fragment-dəki kampaniya izləməsi"))

    if not removed:
        return url, []
    return urlunsplit(parts._replace(path=path, query="&".join(kept), fragment=fragment)), removed

def process(url):
    """Əvvəl yönləndiriciləri açır (maksimum 5 qat), sonra təmizləyir."""
    url, report = url.strip(), []
    for _ in range(5):
        inner = unwrap(url)
        if inner == url:
            break
        report.append(("yönləndirici", "əsl link çıxarıldı"))
        url = inner
    result, removed = clean(url)
    return result, report + removed

def _trim(url):
    """Cümlənin durğu işarələrini ayırır, linkin öz mötərizəsini saxlayır."""
    pairs = {")": "(", "]": "[", "}": "{"}
    while url:
        last = url[-1]
        if last in ".,;:!?" or (last in pairs and url.count(last) > url.count(pairs[last])):
            url = url[:-1]
        else:
            break
    return url

def process_text(text):
    """Mətndəki bütün linkləri təmizləyir, qalan mətnə toxunmur."""
    findings = []

    def replace(match):
        raw = match[0]
        url = _trim(raw)
        try:
            result, report = process(url)
        except ValueError:  # pozuq link olduğu kimi qalır
            return raw
        if report:
            findings.append({"before": url, "after": result, "changes": report})
        return result + raw[len(url):]

    return URL_RE.sub(replace, text), findings

def main():
    parser = argparse.ArgumentParser(prog="temizlink", description=__doc__)
    parser.add_argument("text", nargs="*", help="link və ya mətn (boşdursa stdin oxunur)")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args()
    result, findings = process_text(" ".join(args.text) or sys.stdin.read())
    for item in findings:
        for what, why in item["changes"]:
            print(f"  - {what}: {why}", file=sys.stderr)
    print(result.rstrip("\n"))

if __name__ == "__main__":
    main()
