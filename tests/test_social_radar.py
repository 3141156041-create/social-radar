# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""核心测试：平台目录、公开检测分级、提及、报告、窗口、10 语。"""
import base64
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from social_radar import engine, platforms as pf, report as report_mod
from social_radar import webui
from social_radar.i18n import LANGS, UI


def fake_fetch_factory(mapping):
    def fake(url, timeout=9, headers=None, data=None):
        for needle, value in mapping.items():
            if needle in url:
                return value
        return 404, url, "<title>Not Found</title>"
    return fake


class TestPlatforms(unittest.TestCase):
    def test_directory_is_global_and_large(self):
        self.assertGreaterEqual(len(pf.PLATFORMS), 300)
        regions = {p["region"] for p in pf.PLATFORMS}
        for region in ("global", "china", "japan", "korea", "europe",
                       "russia"):
            self.assertIn(region, regions)
        ids = [p["id"] for p in pf.PLATFORMS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_urls_are_encoded(self):
        github = [p for p in pf.PLATFORMS if p["id"] == "github"][0]
        self.assertEqual(pf.profile_url(github, "octo cat"),
                         "https://github.com/octo%20cat")
        self.assertIn("a+b", pf.search_url(github, "a b"))

    def test_scope_filters(self):
        china = pf.select("china")
        self.assertTrue(any(p["id"] == "weibo" for p in china))
        self.assertTrue(any(p["id"] == "github" for p in china))
        dev = pf.select("dev")
        self.assertTrue(all(p["category"] == "dev" for p in dev))


class TestCheck(unittest.TestCase):
    def test_api_found_and_not_found(self):
        mapping = {
            "api.github.com/users/octocat": (
                200, "x", json.dumps({"login": "octocat",
                                      "name": "The Octocat",
                                      "followers": 12000,
                                      "public_repos": 8})),
            "api.github.com/users/nope": (404, "x", "{}"),
        }
        github = [p for p in pf.PLATFORMS if p["id"] == "github"][0]
        with mock.patch.object(engine, "fetch",
                               fake_fetch_factory(mapping)):
            found = engine.check_platform(github, "octocat")
            missing = engine.check_platform(github, "nope")
        self.assertEqual(found["status"], "found")
        self.assertGreaterEqual(found["confidence"], 95)
        self.assertIn("followers", found["detail"])
        self.assertEqual(missing["status"], "not_found")

    def test_login_wall_is_unknown_not_forced(self):
        instagram = [p for p in pf.PLATFORMS
                     if p["id"] == "instagram"][0]
        with mock.patch.object(
                engine, "fetch",
                fake_fetch_factory({"instagram.com": (
                    200, "https://www.instagram.com/octocat/",
                    "<title>octocat</title>")})):
            result = engine.check_platform(instagram, "octocat")
        self.assertEqual(result["status"], "unknown")

    def test_page_found_soft404_and_blocked(self):
        youtube = [p for p in pf.PLATFORMS if p["id"] == "youtube"][0]
        cases = [
            ((200, "u", "<title>octocat - YouTube</title>"), "found"),
            ((200, "u", "<title>404 Not Found</title>"), "not_found"),
            ((403, "u", "blocked"), "unknown"),
            ((0, "u", "timeout"), "unknown"),
            ((404, "u", ""), "not_found"),
        ]
        for response, expected in cases:
            with mock.patch.object(
                    engine, "fetch",
                    fake_fetch_factory({"youtube.com": response})):
                result = engine.check_platform(youtube, "octocat")
            self.assertEqual(result["status"], expected, response)

    def test_check_username_sorts_found_first(self):
        targets = [p for p in pf.PLATFORMS
                   if p["id"] in ("github", "gitlab", "gitee",
                                  "codeberg")]
        with mock.patch.object(
                engine, "fetch",
                fake_fetch_factory({"api.github.com": (
                    200, "x", json.dumps({"login": "octocat"}))})):
            results = engine.check_username("octocat",
                                            platforms=targets)
        self.assertEqual(len(results), 4)
        self.assertEqual(results[0]["status"], "found")


class TestMentionsAndReport(unittest.TestCase):
    def test_sentiment_and_variants(self):
        self.assertEqual(engine.sentiment("great popular growth"),
                         "positive")
        self.assertEqual(engine.sentiment("scam fraud fail"),
                         "negative")
        self.assertIn("octocat_official",
                      engine.username_variants("octocat"))

    def test_demo_report_exports_all_formats(self):
        rep = engine.demo_report()
        self.assertGreaterEqual(rep["summary"]["found"], 3)
        md, ext = report_mod.export(rep, "md")
        self.assertEqual(ext, "md")
        self.assertIn("octocat", md)
        self.assertIn("Public profiles", md)
        html_text, _ = report_mod.export(rep, "html")
        self.assertIn("<table>", html_text)
        self.assertNotIn("linear-gradient", html_text)
        data = json.loads(report_mod.export(rep, "json")[0])
        self.assertEqual(data["query"], "octocat")
        csv_text = report_mod.export(rep, "csv")[0]
        self.assertIn("platform,name", csv_text)
        with self.assertRaises(ValueError):
            report_mod.export(rep, "pdf")

    def test_mentions_dedup_and_sources(self):
        rss = ("<rss><channel><item><title>Brand news</title>"
               "<link>https://example.com/a</link>"
               "<description>great growth</description>"
               "<pubDate>2026-12-01</pubDate></item></channel></rss>")
        with mock.patch.object(
                engine, "fetch",
                fake_fetch_factory({"bing.com": (200, "u", rss)})):
            mentions, ok, failed = engine.gather_mentions("brand")
        self.assertEqual(len(mentions), 1)
        self.assertIn("bing", ok)
        self.assertTrue(failed)


class TestWindowAndI18n(unittest.TestCase):
    def test_ten_languages_complete(self):
        self.assertEqual(len(LANGS), 10)
        key_sets = [set(UI[lang]) for lang in LANGS]
        self.assertTrue(all(keys == key_sets[0] for keys in key_sets))

    def test_window_api_demo_export(self):
        html_text = webui.render_html()
        self.assertIn("Social Radar", html_text)
        self.assertNotIn("__UI_JSON__", html_text)
        # 简约风格：无渐变/毛玻璃/发光
        for bad in ("linear-gradient", "backdrop-filter", "blur("):
            self.assertNotIn(bad, html_text)
        status, payload = webui.handle_api("/api/state", {})
        self.assertEqual(status, 200)
        self.assertGreaterEqual(payload["platforms"], 300)
        status, demo = webui.handle_api("/api/demo", {})
        self.assertEqual(status, 200)
        status, exported = webui.handle_api(
            "/api/export", {"report": demo, "format": "html"})
        self.assertEqual(status, 200)
        text = base64.b64decode(exported["data_b64"]).decode()
        self.assertIn("octocat", text)


class TestChinaForumsAndIdentifiers(unittest.TestCase):
    def test_china_and_forum_coverage(self):
        china = [p for p in pf.PLATFORMS if p["region"] == "china"]
        forums = [p for p in pf.PLATFORMS
                  if p["category"] == "forum"]
        self.assertGreaterEqual(len(china), 60)
        self.assertGreaterEqual(len(forums), 180)
        ids = {p["id"] for p in pf.PLATFORMS}
        for pid in ("weibo", "zhihu", "bilibili", "xiaohongshu",
                    "douyin", "kuaishou", "toutiao", "qzone",
                    "weixin_sogou", "v2ex", "taobao", "jd",
                    "pinduoduo", "xianyu", "fanqie", "taptap",
                    "stackoverflow", "discourse_meta", "resetera",
                    "macrumors", "xda", "lemmy_world", "ao3",
                    "hardwarezone", "lowyat", "kaskus", "pantip",
                    "bahamut", "lihkg", "habr", "nairaland",
                    "whirlpool", "boards_ie", "computerbase"):
            self.assertIn(pid, ids)
        china_only = pf.select("china-only")
        self.assertTrue(china_only)
        self.assertTrue(all(p["region"] == "china"
                            for p in china_only))
        forum_scope = pf.select("forum")
        self.assertTrue(all(p["category"] == "forum"
                            for p in forum_scope))
        self.assertGreaterEqual(len(forum_scope), 180)

    def test_search_only_platform_is_honest_unknown(self):
        taobao = [p for p in pf.PLATFORMS if p["id"] == "taobao"][0]
        with mock.patch.object(engine, "fetch",
                               side_effect=AssertionError("no fetch")):
            result = engine.check_platform(taobao, "octocat")
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["method"], "search")
        self.assertIn("taobao.com", result["url"])

    def test_detect_and_mask_identifiers(self):
        self.assertEqual(engine.detect_identifier("a.b@qq.com"),
                         "email")
        self.assertEqual(engine.detect_identifier("13812345678"),
                         "phone")
        self.assertEqual(engine.detect_identifier("+86 139-1234-5678"),
                         "phone")
        self.assertEqual(engine.detect_identifier("+14155552671"),
                         "phone")
        self.assertEqual(engine.detect_identifier("octocat"),
                         "username")
        self.assertEqual(engine.mask_email("alice@qq.com"),
                         "a***@qq.com")
        self.assertEqual(engine.mask_phone("13812345678"),
                         "138****5678")
        info = engine.phone_info("13812345678")
        self.assertTrue(info["valid"])
        self.assertIn("中国移动", info["carrier_segment"])
        self.assertEqual(engine.email_info("x@163.com")["provider"],
                         "free mailbox")
        scrubbed = engine.scrub_identifiers(
            "mail alice@qq.com tel 13812345678")
        self.assertNotIn("alice@qq.com", scrubbed)
        self.assertNotIn("13812345678", scrubbed)
        self.assertIn("a***@qq.com", scrubbed)
        self.assertIn("138****5678", scrubbed)

    def test_email_report_masked_and_checked(self):
        mapping = {
            "gravatar.com": (200, "u", json.dumps({"entry": [{
                "displayName": "Alice",
                "profileUrl": "https://gravatar.com/alice",
                "accounts": [{"shortname": "github"}]}]})),
            "api.github.com/search/users": (200, "u", json.dumps(
                {"items": [{"login": "alice",
                            "html_url": "https://github.com/alice"}]})),
            "keybase.io": (200, "u", json.dumps({"them": []})),
            "keys.openpgp.org": (404, "u", ""),
            "dns.google": (200, "u", json.dumps({"Answer": [
                {"data": "10 mx.qq.com."}]})),
            "api.github.com/users/alice": (200, "u", json.dumps(
                {"login": "alice"})),
        }
        targets = [p for p in pf.PLATFORMS if p["id"] == "github"]
        with mock.patch.object(engine, "fetch",
                               fake_fetch_factory(mapping)), \
                mock.patch.object(engine, "gather_mentions",
                                  return_value=([], [], [])):
            rep = engine.build_report("alice@qq.com", mode="auto",
                                      platforms=targets)
        self.assertEqual(rep["mode"], "email")
        self.assertEqual(rep["query"], "a***@qq.com")
        self.assertEqual(len(rep["identifier_checks"]), 5)
        found = {c["name"] for c in rep["identifier_checks"]
                 if c["status"] == "found"}
        self.assertTrue(any("Gravatar" in n for n in found))
        self.assertTrue(any("GitHub" in n for n in found))
        self.assertTrue(any("MX" in n for n in found))
        for fmt in ("md", "html", "json", "csv"):
            text, _ext = report_mod.export(rep, fmt)
            self.assertNotIn("alice@qq.com", text, fmt)
            self.assertIn("a***@qq.com", text, fmt)

    def test_phone_report_masked_no_login_lookup(self):
        with mock.patch.object(
                engine, "gather_mentions",
                return_value=([engine._mention(
                    "Web", "call 13812345678 now",
                    "https://example.com/?q=13812345678",
                    "phone 13812345678")], ["bing"], [])):
            rep = engine.build_report("13812345678", mode="auto",
                                      platforms=[])
        self.assertEqual(rep["mode"], "phone")
        self.assertEqual(rep["query"], "138****5678")
        self.assertIn("中国移动",
                      rep["identifier"]["carrier_segment"])
        names = [c["name"] for c in rep["identifier_checks"]]
        self.assertTrue(any("微信" in n for n in names))
        for fmt in ("md", "html", "json", "csv"):
            text, _ext = report_mod.export(rep, fmt)
            self.assertNotIn("13812345678", text, fmt)
        with self.assertRaises(ValueError):
            engine.build_report("12345", mode="phone", platforms=[])
        with self.assertRaises(ValueError):
            engine.build_report("not-an-email", mode="email",
                                platforms=[])

    def test_window_has_email_phone_modes(self):
        html_text = webui.render_html()
        for needle in ('data-mode="email"', 'data-mode="phone"',
                       'value="china-only"', 'value="forum"',
                       "idchecks"):
            self.assertIn(needle, html_text)



class TestAppNames(unittest.TestCase):
    EXPECTED = ('全球社交雷达', 'Social Radar', 'グローバルSNSレーダー', '글로벌 소셜 레이더', 'Radar social global', 'Radar social mondial', 'Globales Social-Radar', 'Radar social global', 'Глобальный социальный радар', 'الرادار الاجتماعي العالمي')

    def test_app_names_10_langs(self):
        from social_radar.i18n import APP_NAMES, LANGS, app_name
        self.assertEqual(len(APP_NAMES), 10)
        self.assertEqual(tuple(APP_NAMES), self.EXPECTED)
        self.assertEqual(len(LANGS), 10)
        for lang, name in zip(LANGS, self.EXPECTED):
            self.assertEqual(app_name(lang), name, lang)
        self.assertEqual(app_name("zh-CN"), self.EXPECTED[0])
        self.assertEqual(app_name("en-US"), self.EXPECTED[1])
        self.assertEqual(app_name("xx-unknown"), self.EXPECTED[0])
        self.assertEqual(app_name(None), self.EXPECTED[0])
        self.assertEqual(app_name(""), self.EXPECTED[0])

    def test_ui_title_follows_language(self):
        from social_radar.i18n import LANGS, UI
        for lang, name in zip(LANGS, self.EXPECTED):
            self.assertEqual(UI[lang]["title"], name, lang)
        self.assertNotEqual(UI["zh-CN"]["title"], UI["en"]["title"])

    def test_html_and_window_title_chinese(self):
        from social_radar.app_html import HTML
        from social_radar.webui import TITLE
        self.assertIn("<title>全球社交雷达</title>", HTML)
        self.assertIn('document.title=t("title")', HTML)
        self.assertEqual(TITLE, "全球社交雷达")

if __name__ == "__main__":
    unittest.main()
