# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""公开搜索与报告引擎 · Public search & report engine.

Better than a plain username checker:
- username mode checks public profiles across global platforms and
  grades each hit (found / unknown / not found + confidence), using
  official public APIs where available;
- keyword / brand mode also gathers public mentions (news RSS, web
  RSS, Hacker News, Bluesky, GitHub, Wikipedia) with sentiment and
  timeline summaries;
- everything is public-only: no login, no private data, no bypassing
  access controls.  A login wall or bot check is reported as
  "unknown", never forced.  One polite request per platform.
"""
import collections
import hashlib
import concurrent.futures
import datetime
import email.utils
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import platforms as pf

UA = {"User-Agent": "SocialRadar/0.2 (+public-profile-check; "
                    "github.com/3141156041-create/social-radar)",
      "Accept": "text/html,application/json,*/*"}
TIMEOUT = 9
MAX_WORKERS = 24

_SOFT_404 = (
    "page not found", "user not found", "account not found",
    "doesn't exist", "does not exist", "no longer exists",
    "this page isn't available", "sorry, this page",
    "profile not found", "not found", "404",
    "页面不存在", "用户不存在", "账号不存在", "找不到", "已注销",
    "ページが見つかりません", "사용자를 찾을 수 없",
)
_LOGIN_MARKERS = ("log in", "sign in", "login", "登录", "登入",
                  "ログイン", "로그인")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds")


def fetch(url, timeout=TIMEOUT, headers=None, data=None):
    """One polite GET. Returns (status, final_url, text). Never raises."""
    req = urllib.request.Request(url, headers={**UA, **(headers or {})},
                                 data=data)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(300_000)
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.status, resp.geturl(), raw.decode(
                charset, "replace")
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read(60_000).decode("utf-8", "replace")
        except Exception:
            body = ""
        return exc.code, url, body
    except Exception as exc:  # DNS, timeout, TLS ...
        return 0, url, str(exc)


def _title(text):
    m = re.search(r"<title[^>]*>(.*?)</title>", text or "",
                  re.I | re.S)
    if not m:
        return ""
    return html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()[:160]


def _api_profile(platform, username):
    """Official public API check. Returns result dict or None."""
    url = pf.api_url(platform, username)
    if not url:
        return None
    if platform["id"] == "roblox":  # POST usernames lookup
        status, _, text = fetch(
            url, headers={"Content-Type": "application/json"},
            data=json.dumps({"usernames": [username],
                             "excludeBannedUsers": False}).encode())
    else:
        status, _, text = fetch(url)
    base = {"platform": platform["id"], "name": platform["name"],
            "category": platform["category"],
            "region": platform["region"],
            "url": pf.profile_url(platform, username),
            "search_url": pf.search_url(platform, username),
            "method": "api", "title": "", "detail": ""}
    if status == 0:
        return {**base, "status": "unknown", "confidence": 0,
                "detail": "network error"}
    if status in (404, 410):
        return {**base, "status": "not_found", "confidence": 92,
                "detail": "API: no such user"}
    if status in (401, 403, 429):
        return None  # fall back to the public page check
    if status != 200:
        return {**base, "status": "unknown", "confidence": 10,
                "detail": "API HTTP %d" % status}
    try:
        data = json.loads(text)
    except Exception:
        return None
    # Empty result shapes mean "no such user".
    if data in (None, [], {}, {"data": []}):
        return {**base, "status": "not_found", "confidence": 90,
                "detail": "API: empty result"}
    if isinstance(data, list):
        data = data[0] if data else {}
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        if not data["data"]:
            return {**base, "status": "not_found", "confidence": 90,
                    "detail": "API: empty result"}
        data = data["data"][0]
    if isinstance(data, dict) and data.get("them"):
        data = data["them"][0] if data["them"] else {}
    if isinstance(data, dict) and data.get("entry"):
        data = data["entry"] or {}
    if not data:
        return {**base, "status": "not_found", "confidence": 85,
                "detail": "API: empty result"}
    name = ""
    detail_bits = []
    if isinstance(data, dict):
        for key in ("name", "displayName", "display_name", "login",
                    "username", "handle", "acct", "id"):
            if data.get(key):
                name = str(data[key])[:80]
                break
        for key, label in (("followers_count", "followers"),
                           ("followers", "followers"),
                           ("public_repos", "repos"),
                           ("karma", "karma"),
                           ("statuses_count", "posts"),
                           ("posts_count", "posts")):
            if isinstance(data.get(key), (int, float)):
                detail_bits.append("%s %s" % (label, data[key]))
                break
        bio = data.get("bio") or data.get("description") or ""
        if bio:
            detail_bits.append(re.sub(r"\s+", " ", str(bio))[:120])
    return {**base, "status": "found", "confidence": 97,
            "title": name, "detail": " · ".join(detail_bits)}


def check_platform(platform, username):
    """Check one public profile. Returns a result dict."""
    username = str(username).strip().lstrip("@")
    if platform["api"]:
        result = _api_profile(platform, username)
        if result is not None:
            return result
    if platform["id"] in pf.SEARCH_ONLY:
        return {"platform": platform["id"], "name": platform["name"],
                "category": platform["category"],
                "region": platform["region"],
                "url": pf.search_url(platform, username),
                "search_url": pf.search_url(platform, username),
                "method": "search", "title": "",
                "detail": "no public profile URL; use the search link",
                "status": "unknown", "confidence": 10}
    url = pf.profile_url(platform, username)
    base = {"platform": platform["id"], "name": platform["name"],
            "category": platform["category"],
            "region": platform["region"], "url": url,
            "search_url": pf.search_url(platform, username),
            "method": "page", "title": "", "detail": ""}
    status, final_url, text = fetch(url)
    low = (text or "").lower()
    title = _title(text)
    base["title"] = title
    if status == 0:
        return {**base, "status": "unknown", "confidence": 0,
                "detail": "network error / timeout"}
    if status in (404, 410):
        return {**base, "status": "not_found", "confidence": 88,
                "detail": "HTTP %d" % status}
    if status in (401, 403, 429, 999):
        return {**base, "status": "unknown", "confidence": 5,
                "detail": "blocked or login required (HTTP %d); "
                          "open the link to check manually" % status}
    if status >= 400:
        return {**base, "status": "unknown", "confidence": 10,
                "detail": "HTTP %d" % status}
    # Redirected to a login page -> cannot tell anonymously.
    if re.search(r"/(login|signin|sign-in|accounts/login)\b",
                 final_url or ""):
        return {**base, "status": "unknown", "confidence": 5,
                "detail": "login wall"}
    if platform["id"] in pf.LOGIN_WALL:
        return {**base, "status": "unknown", "confidence": 20,
                "detail": "platform usually requires login; "
                          "open the link to check manually"}
    title_low = title.lower()
    if any(marker in title_low for marker in _SOFT_404):
        return {**base, "status": "not_found", "confidence": 80,
                "detail": "page says not found"}
    if username.lower() in low or username.lower() in title_low:
        conf = 82 if username.lower() in title_low else 68
        return {**base, "status": "found", "confidence": conf,
                "detail": "public page mentions the username"}
    if any(marker in title_low for marker in _LOGIN_MARKERS):
        return {**base, "status": "unknown", "confidence": 10,
                "detail": "login wall"}
    return {**base, "status": "unknown", "confidence": 30,
            "detail": "page loaded but username not visible "
                      "(JS-rendered or generic page)"}


def check_username(username, scope="all", platforms=None,
                   max_workers=MAX_WORKERS):
    username = str(username).strip().lstrip("@")
    if not username:
        raise ValueError("empty username")
    targets = platforms if platforms is not None else pf.select(scope)
    results = []
    with concurrent.futures.ThreadPoolExecutor(
            max_workers=max(1, min(max_workers, len(targets)))) as pool:
        futures = [pool.submit(check_platform, p, username)
                   for p in targets]
        for fut in concurrent.futures.as_completed(futures):
            try:
                results.append(fut.result())
            except Exception as exc:  # never lose a platform row
                results.append({"platform": "?", "name": "?",
                                "category": "", "region": "",
                                "url": "", "search_url": "",
                                "method": "page", "title": "",
                                "detail": str(exc),
                                "status": "unknown", "confidence": 0})
    order = {"found": 0, "unknown": 1, "not_found": 2}
    results.sort(key=lambda r: (order.get(r["status"], 3),
                                -r["confidence"], r["name"]))
    return results



# ---------------- email / phone public checks ----------------
# Privacy rule: the raw email / phone is used only as the search
# query the user typed.  Reports, history and exports store only a
# masked form (a***@example.com / 138****1234).  No login lookup
# (WeChat / QQ / Alipay phone search needs an account: not done),
# no breach dumps, no private data.

_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+"
    r"(\.[A-Za-z0-9-]+)+$")
_CN_MOBILE_RE = re.compile(r"^(?:\+?86[- ]?)?(1[3-9]\d{9})$")
_INTL_PHONE_RE = re.compile(r"^\+(\d{1,3})[- ]?(\d{6,14})$")
_CN_LANDLINE_RE = re.compile(r"^(0\d{2,3})[- ]?(\d{7,8})$")

_FREE_MAIL = {"qq.com", "foxmail.com", "163.com", "126.com",
              "yeah.net", "sina.com", "sohu.com", "139.com",
              "189.cn", "aliyun.com", "gmail.com", "googlemail.com",
              "outlook.com", "hotmail.com", "live.com", "yahoo.com",
              "icloud.com", "me.com", "proton.me", "protonmail.com"}
_DISPOSABLE_MAIL = {"mailinator.com", "tempmail.com", "10minutemail.com",
                    "guerrillamail.com", "yopmail.com", "throwaway.email",
                    "sharklasers.com", "getnada.com", "temp-mail.org"}
_ROLE_LOCAL = {"admin", "info", "support", "sales", "contact", "hr",
               "service", "office", "mail", "webmaster", "postmaster"}

# Mainland mobile prefix -> carrier (number portability means this is
# the original segment owner, not a guarantee of the current carrier).
_CN_CARRIER = {}
for _name, _prefixes in (
        ("中国移动 China Mobile",
         "134 135 136 137 138 139 147 150 151 152 157 158 159 172 "
         "178 182 183 184 187 188 195 197 198"),
        ("中国联通 China Unicom",
         "130 131 132 145 146 155 156 166 167 175 176 185 186 196"),
        ("中国电信 China Telecom",
         "133 149 153 173 174 177 180 181 189 190 191 193 199"),
        ("中国广电 China Broadnet", "192"),
        ("虚拟运营商 MVNO", "162 165 170 171")):
    for _pre in _prefixes.split():
        _CN_CARRIER[_pre] = _name


def normalize_phone(query):
    """Return (kind, digits) or (None, ''). kind: cn_mobile/intl/landline."""
    text = re.sub(r"[\s().-]", "", str(query).strip())
    m = _CN_MOBILE_RE.match(text)
    if m:
        return "cn_mobile", m.group(1)
    m = _CN_LANDLINE_RE.match(str(query).strip())
    if m:
        return "cn_landline", m.group(1) + m.group(2)
    m = _INTL_PHONE_RE.match(text)
    if m and 8 <= len(m.group(1) + m.group(2)) <= 15:
        return "intl", "+" + m.group(1) + m.group(2)
    return None, ""


def detect_identifier(query):
    """'email' / 'phone' / 'username' for a raw query string."""
    text = str(query).strip()
    if _EMAIL_RE.match(text):
        return "email"
    kind, _digits = normalize_phone(text)
    if kind:
        return "phone"
    return "username"


def mask_email(email):
    local, _, domain = str(email).strip().partition("@")
    if not domain:
        return "***"
    head = local[:1] if local else ""
    return "%s***@%s" % (head, domain.lower())


def mask_phone(query):
    kind, digits = normalize_phone(query)
    if kind == "cn_mobile":
        return digits[:3] + "****" + digits[-4:]
    if kind == "cn_landline":
        return digits[:4] + "****" + digits[-3:]
    if kind == "intl":
        return digits[:4] + "****" + digits[-3:]
    return "***"


def scrub_identifiers(text, raw=""):
    """Mask any email / CN mobile appearing in text (for storage)."""
    out = str(text or "")
    if raw:
        out = out.replace(raw, mask_email(raw) if "@" in raw
                          else mask_phone(raw))
        out = out.replace(urllib.parse.quote_plus(raw), "***")
        out = out.replace(urllib.parse.quote(raw, safe=""), "***")
    out = re.sub(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
                 r"[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+",
                 lambda m: mask_email(m.group(0)), out)
    out = re.sub(r"(?<!\d)(1[3-9]\d)\d{4}(\d{4})(?!\d)",
                 r"\1****\2", out)
    return out


def _check_row(name, status, detail, url="", confidence=0):
    return {"name": name, "status": status, "detail": detail,
            "url": url, "confidence": confidence}


def email_info(email):
    local, _, domain = str(email).strip().partition("@")
    domain = domain.lower()
    return {
        "type": "email", "masked": mask_email(email),
        "valid": bool(_EMAIL_RE.match(str(email).strip())),
        "domain": domain,
        "provider": ("free mailbox" if domain in _FREE_MAIL else
                     "disposable mailbox" if domain in _DISPOSABLE_MAIL
                     else "custom / company domain"),
        "role_account": local.lower().split("+")[0] in _ROLE_LOCAL,
        "username_candidate": local.split("+")[0],
    }


def phone_info(query):
    kind, digits = normalize_phone(query)
    info = {"type": "phone", "masked": mask_phone(query),
            "valid": bool(kind), "kind": kind or "unknown",
            "carrier_segment": "", "note": ""}
    if kind == "cn_mobile":
        info["carrier_segment"] = _CN_CARRIER.get(digits[:3], "未知号段")
        info["note"] = ("号段为原始分配运营商，携号转网后可能不同；"
                        "不查询归属地与机主信息")
    elif kind == "cn_landline":
        info["note"] = "国内固定电话格式"
    elif kind == "intl":
        info["note"] = "国际号码格式（E.164）"
    return info


def _email_checks(email):
    """Public, no-login checks for an email address (parallel)."""
    email = str(email).strip().lower()
    local, _, domain = email.partition("@")

    def gravatar():
        digest = hashlib.md5(email.encode("utf-8")).hexdigest()
        status, _, text = fetch("https://en.gravatar.com/%s.json"
                                % digest)
        if status == 404:
            return _check_row("Gravatar 公开头像", "not_found",
                              "该邮箱未注册公开 Gravatar", "", 90)
        if status != 200:
            return _check_row("Gravatar 公开头像", "unknown",
                              "HTTP %d" % status, "", 10)
        try:
            entry = (json.loads(text).get("entry") or [{}])[0]
        except Exception:
            entry = {}
        services = [a.get("shortname", "") for a in
                    entry.get("accounts") or [] if a.get("shortname")]
        detail = "公开资料：%s" % (entry.get("displayName") or "已注册")
        if services:
            detail += " · 公开绑定服务：" + ", ".join(services[:6])
        return _check_row("Gravatar 公开头像", "found",
                          scrub_identifiers(detail, email),
                          entry.get("profileUrl", ""), 95)

    def github():
        q = urllib.parse.quote_plus(email + " in:email")
        status, _, text = fetch(
            "https://api.github.com/search/users?q=" + q)
        if status != 200:
            return _check_row("GitHub 公开邮箱", "unknown",
                              "HTTP %d" % status, "", 10)
        try:
            items = json.loads(text).get("items") or []
        except Exception:
            items = []
        if not items:
            return _check_row("GitHub 公开邮箱", "not_found",
                              "没有公开绑定该邮箱的 GitHub 账号", "", 85)
        logins = ", ".join(i.get("login", "") for i in items[:5])
        return _check_row("GitHub 公开邮箱", "found",
                          "公开账号：" + logins,
                          items[0].get("html_url", ""), 95)

    def keybase():
        status, _, text = fetch(
            "https://keybase.io/_/api/1.0/user/lookup.json?email="
            + urllib.parse.quote_plus(email))
        if status != 200:
            return _check_row("Keybase 公开身份", "unknown",
                              "HTTP %d" % status, "", 10)
        try:
            them = json.loads(text).get("them") or []
        except Exception:
            them = []
        names = [((t or {}).get("basics") or {}).get("username", "")
                 for t in them]
        names = [n for n in names if n]
        if not names:
            return _check_row("Keybase 公开身份", "not_found",
                              "未找到公开 Keybase 身份", "", 85)
        return _check_row("Keybase 公开身份", "found",
                          "公开账号：" + ", ".join(names[:5]),
                          "https://keybase.io/" + names[0], 95)

    def openpgp():
        status, _, _text = fetch(
            "https://keys.openpgp.org/vks/v1/by-email/"
            + urllib.parse.quote(email, safe="@."))
        if status == 200:
            return _check_row("OpenPGP 公开密钥", "found",
                              "keys.openpgp.org 有该邮箱的已验证公钥",
                              "https://keys.openpgp.org/search?q="
                              + urllib.parse.quote_plus(email), 95)
        if status == 404:
            return _check_row("OpenPGP 公开密钥", "not_found",
                              "无已验证公开密钥", "", 85)
        return _check_row("OpenPGP 公开密钥", "unknown",
                          "HTTP %d" % status, "", 10)

    def mx():
        status, _, text = fetch(
            "https://dns.google/resolve?name="
            + urllib.parse.quote_plus(domain) + "&type=MX")
        if status != 200:
            return _check_row("域名邮件服务器 (MX)", "unknown",
                              "DNS 查询失败 HTTP %d" % status, "", 10)
        try:
            answers = json.loads(text).get("Answer") or []
        except Exception:
            answers = []
        hosts = []
        for ans in answers:
            parts = str(ans.get("data", "")).split()
            if parts:
                hosts.append(parts[-1].rstrip("."))
        if not hosts:
            return _check_row("域名邮件服务器 (MX)", "not_found",
                              "域名 %s 无 MX 记录，可能无法收信" % domain,
                              "", 80)
        return _check_row("域名邮件服务器 (MX)", "found",
                          "MX：" + ", ".join(hosts[:4]), "", 95)

    jobs = [gravatar, github, keybase, openpgp, mx]
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for fut in concurrent.futures.as_completed(
                [pool.submit(fn) for fn in jobs]):
            try:
                rows.append(fut.result())
            except Exception as exc:
                rows.append(_check_row("公开核对", "unknown",
                                       str(exc)[:120], "", 0))
    order = {"found": 0, "unknown": 1, "not_found": 2}
    rows.sort(key=lambda r: (order.get(r["status"], 3), r["name"]))
    return rows


def _phone_checks(query):
    info = phone_info(query)
    rows = [_check_row(
        "号码格式", "found" if info["valid"] else "not_found",
        ("有效号码格式" if info["valid"] else "号码格式不合法")
        + (" · " + info["carrier_segment"]
           if info["carrier_segment"] else ""),
        "", 95 if info["valid"] else 90)]
    rows.append(_check_row(
        "微信 / QQ / 支付宝按手机号查找", "unknown",
        "需登录本人账号才能查找，本软件不登录、不代查；"
        "请在对应 App 内手动核对", "", 0))
    rows.append(_check_row(
        "公开网页提及", "unknown",
        "下方「公开提及」为公开网页中出现该号码的结果；"
        "未出现不代表号码未注册", "", 0))
    return rows



# ---------------- public mentions (keyword / brand) ----------------

_POS = ("great", "love", "best", "amazing", "excellent", "win",
        "growth", "popular", "好", "棒", "喜欢", "优秀", "增长",
        "热门", "成功", "推荐")
_NEG = ("bad", "hate", "worst", "scam", "fraud", "fail", "lawsuit",
        "outage", "breach", "差", "骗", "失败", "投诉", "故障",
        "泄露", "维权", "翻车")


def sentiment(text):
    low = (text or "").lower()
    pos = sum(low.count(w) for w in _POS)
    neg = sum(low.count(w) for w in _NEG)
    if pos > neg:
        return "positive"
    if neg > pos:
        return "negative"
    return "neutral"


def _mention(source, title, url, snippet="", date=""):
    title = html.unescape(re.sub(r"\s+", " ", str(title or ""))).strip()
    snippet = html.unescape(
        re.sub(r"<[^>]+>", " ", str(snippet or "")))
    snippet = re.sub(r"\s+", " ", snippet).strip()[:280]
    date = str(date or "").strip()
    if date and not re.match(r"\d{4}-\d{2}-\d{2}", date):
        try:
            parsed = email.utils.parsedate_to_datetime(date)
            if parsed is not None:
                date = parsed.isoformat(timespec="seconds")
        except Exception:
            pass
    return {"source": source, "title": title[:200], "url": url,
            "snippet": snippet, "date": date[:40],
            "sentiment": sentiment(title + " " + snippet)}


def _rss_mentions(source, url, limit=12):
    status, _, text = fetch(url)
    if status != 200 or "<" not in text:
        return []
    try:
        root = ET.fromstring(text)
    except Exception:
        return []
    out = []
    for item in root.iter("item"):
        def _get(tag):
            el = item.find(tag)
            return el.text if el is not None and el.text else ""
        out.append(_mention(source, _get("title"), _get("link"),
                            _get("description"), _get("pubDate")))
        if len(out) >= limit:
            break
    return out


def _json_mentions(source, url, extract, headers=None):
    status, _, text = fetch(url, headers=headers)
    if status != 200:
        return []
    try:
        return extract(json.loads(text))
    except Exception:
        return []


def gather_mentions(query, limit_per_source=12):
    """Public mentions from open sources. Each source is best-effort."""
    q = urllib.parse.quote_plus(str(query).strip())
    jobs = {}

    def bing():
        return _rss_mentions(
            "Web (Bing RSS)",
            "https://www.bing.com/search?format=rss&q=" + q,
            limit_per_source)

    def gnews():
        return _rss_mentions(
            "Google News RSS",
            "https://news.google.com/rss/search?q=" + q +
            "&hl=en-US&gl=US&ceid=US:en", limit_per_source)

    def hackernews():
        def extract(data):
            return [_mention(
                "Hacker News", h.get("title") or h.get("story_title"),
                h.get("url") or ("https://news.ycombinator.com/item?id="
                                 + str(h.get("objectID", ""))),
                h.get("comment_text") or "", h.get("created_at", ""))
                for h in data.get("hits", [])[:limit_per_source]]
        return _json_mentions(
            "Hacker News",
            "https://hn.algolia.com/api/v1/search?query=" + q +
            "&hitsPerPage=%d" % limit_per_source, extract)

    def bluesky():
        def extract(data):
            out = []
            for post in data.get("posts", [])[:limit_per_source]:
                author = (post.get("author") or {}).get("handle", "")
                uri = post.get("uri", "")
                rkey = uri.rsplit("/", 1)[-1]
                out.append(_mention(
                    "Bluesky",
                    "@" + author if author else "Bluesky post",
                    "https://bsky.app/profile/%s/post/%s"
                    % (author, rkey),
                    (post.get("record") or {}).get("text", ""),
                    (post.get("record") or {}).get("createdAt", "")))
            return out
        return _json_mentions(
            "Bluesky",
            "https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts"
            "?q=" + q + "&limit=%d" % limit_per_source, extract)

    def github():
        def extract(data):
            return [_mention(
                "GitHub", item.get("full_name") or item.get("login"),
                item.get("html_url", ""),
                item.get("description") or "",
                item.get("updated_at", ""))
                for item in data.get("items", [])[:limit_per_source]]
        return _json_mentions(
            "GitHub",
            "https://api.github.com/search/repositories?q=" + q +
            "&per_page=%d" % limit_per_source, extract)

    def wikipedia():
        def extract(data):
            # [query, [titles], [descriptions], [urls]]
            out = []
            for title, desc, url in zip(data[1], data[2], data[3]):
                out.append(_mention("Wikipedia", title, url, desc))
            return out[:limit_per_source]
        return _json_mentions(
            "Wikipedia",
            "https://en.wikipedia.org/w/api.php?action=opensearch"
            "&search=" + q + "&limit=%d&format=json"
            % limit_per_source, extract)

    def bing_cn():
        return _rss_mentions(
            "必应中文 (Bing RSS)",
            "https://www.bing.com/search?format=rss&cc=CN"
            "&setlang=zh-Hans&q=" + q, limit_per_source)

    def gnews_zh():
        return _rss_mentions(
            "Google 新闻中文 RSS",
            "https://news.google.com/rss/search?q=" + q +
            "&hl=zh-CN&gl=CN&ceid=CN:zh-Hans", limit_per_source)

    def bilibili():
        def extract(data):
            out = []
            for group in ((data.get("data") or {}).get("result")
                          or []):
                for item in group.get("data") or []:
                    title = re.sub(r"<[^>]+>", "",
                                   item.get("title") or "")
                    url = item.get("arcurl") or ""
                    if title and url:
                        out.append(_mention(
                            "哔哩哔哩 Bilibili", title, url,
                            re.sub(r"<[^>]+>", "",
                                   item.get("description") or ""),
                            ""))
                    if len(out) >= limit_per_source:
                        return out
            return out
        return _json_mentions(
            "哔哩哔哩 Bilibili",
            "https://api.bilibili.com/x/web-interface/search/all/v2"
            "?keyword=" + q, extract)

    def wikipedia_zh():
        def extract(data):
            out = []
            for title, desc, url in zip(data[1], data[2], data[3]):
                out.append(_mention("中文维基百科", title, url, desc))
            return out[:limit_per_source]
        return _json_mentions(
            "中文维基百科",
            "https://zh.wikipedia.org/w/api.php?action=opensearch"
            "&search=" + q + "&limit=%d&format=json"
            % limit_per_source, extract)

    def gitee():
        def extract(data):
            return [_mention(
                "Gitee", item.get("full_name") or item.get("name"),
                item.get("html_url", ""),
                item.get("description") or "",
                item.get("updated_at", ""))
                for item in (data if isinstance(data, list) else [])
                [:limit_per_source]]
        return _json_mentions(
            "Gitee",
            "https://gitee.com/api/v5/search/repositories?q=" + q +
            "&per_page=%d" % limit_per_source, extract)

    def reddit():
        def extract(data):
            out = []
            children = ((data.get("data") or {}).get("children") or [])
            for child in children[:limit_per_source]:
                d = child.get("data") or {}
                out.append(_mention(
                    "Reddit", d.get("title"),
                    "https://www.reddit.com" + (d.get("permalink") or ""),
                    d.get("selftext") or "",
                    datetime.datetime.fromtimestamp(
                        d["created_utc"], datetime.timezone.utc
                    ).isoformat() if d.get("created_utc") else ""))
            return out
        return _json_mentions(
            "Reddit",
            "https://www.reddit.com/search.json?q=" + q +
            "&sort=new&limit=%d" % limit_per_source, extract)

    for name, fn in (("bing", bing), ("gnews", gnews),
                     ("bing_cn", bing_cn), ("gnews_zh", gnews_zh),
                     ("bilibili", bilibili),
                     ("wikipedia_zh", wikipedia_zh), ("gitee", gitee),
                     ("hackernews", hackernews), ("bluesky", bluesky),
                     ("github", github), ("wikipedia", wikipedia),
                     ("reddit", reddit)):
        jobs[name] = fn
    mentions, sources_ok, sources_failed = [], [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        future_map = {pool.submit(fn): name
                      for name, fn in jobs.items()}
        for fut in concurrent.futures.as_completed(future_map):
            name = future_map[fut]
            try:
                got = fut.result()
            except Exception:
                got = []
            if got:
                sources_ok.append(name)
                mentions.extend(got)
            else:
                sources_failed.append(name)
    # De-duplicate by URL, keep the longest snippet.
    by_url = {}
    for m in mentions:
        if not m["url"]:
            continue
        old = by_url.get(m["url"])
        if old is None or len(m["snippet"]) > len(old["snippet"]):
            by_url[m["url"]] = m
    mentions = sorted(by_url.values(),
                      key=lambda m: m["date"], reverse=True)
    return mentions, sorted(sources_ok), sorted(sources_failed)


def username_variants(username):
    """Common variants worth checking manually (links, not auto-hit)."""
    u = str(username).strip().lstrip("@")
    variants = []
    for cand in (u.replace("_", "."), u.replace(".", "_"),
                 u.replace("-", "_"), u + "_official", "real" + u,
                 u + "official", u + "_", "_" + u, u + "1", u + "2026"):
        if cand and cand != u and cand not in variants:
            variants.append(cand)
    return variants[:8]


def summarize(results, mentions):
    counts = collections.Counter(r["status"] for r in results)
    by_category = collections.Counter(
        r["category"] for r in results if r["status"] == "found")
    by_region = collections.Counter(
        r["region"] for r in results if r["status"] == "found")
    sentiments = collections.Counter(m["sentiment"] for m in mentions)
    months = collections.Counter()
    for m in mentions:
        match = re.match(r"(\d{4})-(\d{2})", m.get("date") or "")
        if match:
            months["%s-%s" % match.groups()] += 1
    words = collections.Counter()
    for m in mentions:
        for word in re.findall(r"[A-Za-z]{4,}|[\u4e00-\u9fff]{2,4}",
                               (m["title"] + " " + m["snippet"])):
            words[word.lower()] += 1
    return {
        "checked": len(results),
        "found": counts.get("found", 0),
        "unknown": counts.get("unknown", 0),
        "not_found": counts.get("not_found", 0),
        "found_categories": dict(by_category.most_common()),
        "found_regions": dict(by_region.most_common()),
        "mentions": len(mentions),
        "sentiment": dict(sentiments),
        "timeline": dict(sorted(months.items())),
        "top_words": [w for w, _ in words.most_common(12)],
    }


def build_report(query, mode="auto", scope="all",
                 with_mentions=True, platforms=None):
    """Full report dict: profiles + mentions + summary + search links.

    mode: auto (detect username/email/phone), username, email,
    phone, keyword, brand.  Email/phone reports store only the
    masked identifier; the raw value is only the search query.
    """
    raw = str(query).strip()
    if not raw:
        raise ValueError("empty query")
    if mode not in ("auto", "username", "email", "phone",
                    "keyword", "brand"):
        mode = "auto"
    if mode == "auto":
        mode = detect_identifier(raw)
    targets = platforms if platforms is not None else pf.select(scope)
    results, identifier, identifier_checks = [], None, []
    display = raw
    if mode == "username":
        results = check_username(raw, platforms=targets)
    elif mode == "email":
        if detect_identifier(raw) != "email":
            raise ValueError("invalid email address")
        identifier = email_info(raw)
        display = identifier["masked"]
        identifier_checks = _email_checks(raw)
        candidate = identifier["username_candidate"]
        if candidate and not identifier["role_account"]:
            results = check_username(candidate, platforms=targets)
    elif mode == "phone":
        if detect_identifier(raw) != "phone":
            raise ValueError("invalid phone number")
        identifier = phone_info(raw)
        display = identifier["masked"]
        identifier_checks = _phone_checks(raw)
    mentions, ok_sources, failed_sources = [], [], []
    if with_mentions:
        mention_query = ('"%s"' % raw) if mode in ("email", "phone") \
            else raw
        mentions, ok_sources, failed_sources = gather_mentions(
            mention_query)
    if mode in ("email", "phone"):
        for m in mentions:
            for key in ("title", "snippet", "url"):
                m[key] = scrub_identifiers(m[key], raw)
        for r in results:
            for key in ("title", "detail"):
                r[key] = scrub_identifiers(r[key], raw)
    search_links = [{"platform": p["id"], "name": p["name"],
                     "category": p["category"], "region": p["region"],
                     "url": pf.search_url(p, raw)}
                    for p in targets if p["search"]]
    notes = [
        "Public information only: no login, no private data, "
        "no bypassing access controls.",
        "The same username on different platforms is not proof "
        "of the same person; verify identity before acting.",
        "Unknown usually means a login wall, bot check or "
        "JS-rendered page; open the link to check manually.",
    ]
    if mode == "email":
        notes.append(
            "Email is stored masked (%s) in reports/history; "
            "platform rows check the mailbox name as a username "
            "candidate, not proof of ownership." % display)
    if mode == "phone":
        notes.append(
            "Phone is stored masked (%s) in reports/history; "
            "no owner, location or login-based lookup is done."
            % display)
    report = {
        "query": display, "mode": mode, "scope": scope,
        "generated_at": _now(),
        "platforms_total": len(pf.PLATFORMS),
        "identifier": identifier,
        "identifier_checks": identifier_checks,
        "results": results,
        "mentions": mentions,
        "mention_sources_ok": ok_sources,
        "mention_sources_failed": failed_sources,
        "search_links": search_links,
        "variants": username_variants(raw) if mode == "username"
        else [],
        "summary": summarize(results, mentions),
        "notes": notes,
    }
    return report


def demo_report():
    """Offline sample report for screenshots / self-test (no network)."""
    sample = [
        ("github", "GitHub", "dev", "global", "found", 97,
         "octocat", "followers 12000 · repos 8"),
        ("x", "X (Twitter)", "social", "global", "unknown", 20,
         "", "login wall"),
        ("youtube", "YouTube", "video", "global", "found", 82,
         "octocat - YouTube", "public page mentions the username"),
        ("reddit", "Reddit", "forum", "global", "found", 97,
         "octocat", "karma 4321"),
        ("instagram", "Instagram", "photo", "global", "unknown", 20,
         "", "platform usually requires login"),
        ("weibo", "微博 Weibo", "social", "china", "unknown", 20,
         "", "platform usually requires login"),
        ("bilibili", "哔哩哔哩 Bilibili", "video", "china",
         "found", 68, "", "public page mentions the username"),
        ("douyin", "抖音 Douyin", "video", "china",
         "unknown", 20, "", "platform usually requires login"),
        ("zhihu", "知乎 Zhihu", "forum", "china",
         "unknown", 20, "", "platform usually requires login"),
        ("xiaohongshu", "小红书 RED", "photo", "china",
         "unknown", 20, "", "platform usually requires login"),
        ("gitee", "Gitee", "dev", "china",
         "found", 97, "octocat", "followers 42"),
        ("bluesky", "Bluesky", "social", "global", "found", 97,
         "octocat", "followers 890"),
        ("twitch", "Twitch", "video", "global", "not_found", 80,
         "", "page says not found"),
        ("medium", "Medium", "blog", "global", "found", 68,
         "", "public page mentions the username"),
    ]
    by_id = {p["id"]: p for p in pf.PLATFORMS}
    results = []
    for pid, name, cat, region, status, conf, title, detail in sample:
        p = by_id[pid]
        results.append({
            "platform": pid, "name": name, "category": cat,
            "region": region, "url": pf.profile_url(p, "octocat"),
            "search_url": pf.search_url(p, "octocat"),
            "method": "api" if conf == 97 else "page",
            "title": title, "detail": detail,
            "status": status, "confidence": conf})
    mentions = [
        _mention("Google News RSS", "Octocat becomes a global mascot",
                 "https://example.com/news/octocat",
                 "The popular mascot keeps growing worldwide.",
                 "2026-12-20T08:00:00+00:00"),
        _mention("Hacker News", "Show HN: octocat tools",
                 "https://news.ycombinator.com/item?id=1",
                 "A great open source toolkit.", "2026-12-18"),
        _mention("Bluesky", "@octocat", "https://bsky.app/profile/octocat",
                 "Hello world, new post today.", "2026-12-15"),
    ]
    return {
        "query": "octocat", "mode": "username", "scope": "all",
        "identifier": None, "identifier_checks": [],
        "generated_at": _now(), "platforms_total": len(pf.PLATFORMS),
        "results": results, "mentions": mentions,
        "mention_sources_ok": ["bluesky", "gnews", "hackernews"],
        "mention_sources_failed": [],
        "search_links": [{"platform": p["id"], "name": p["name"],
                          "category": p["category"],
                          "region": p["region"],
                          "url": pf.search_url(p, "octocat")}
                         for p in pf.PLATFORMS if p["search"]],
        "variants": username_variants("octocat"),
        "summary": summarize(results, mentions),
        "notes": ["Demo data (offline sample)."],
        "demo": True,
    }
