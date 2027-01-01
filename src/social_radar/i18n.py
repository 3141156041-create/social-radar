# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""10 大语言界面文案 · UI strings in 10 languages."""

_KEYS = ["title", "subtitle", "search", "username", "keyword", "brand",
         "scope_all", "scope_global", "scope_china", "placeholder",
         "run", "demo", "found", "unknown", "not_found", "mentions",
         "checked", "download", "platforms", "public_only", "running",
         "history", "update", "variants", "sentiment", "open",
         "email", "phone", "id_checks", "scope_china_only"]

_ROWS = {
    "zh-CN": ["全球社交雷达", "一次搜索全球公开社交平台，生成报告",
              "搜索", "用户名", "关键词", "品牌", "全部平台", "全球",
              "中国 + 全球", "输入用户名、邮箱、手机号、关键词或品牌名",
              "开始搜索", "看示例", "已找到", "不确定", "未找到",
              "公开提及", "已检查", "下载报告", "平台目录",
              "只查公开内容，不登录、不扒隐私；邮箱/手机号脱敏保存",
              "搜索中，正在逐个平台核对公开页面…",
              "历史报告", "检查更新", "用户名变体", "舆情倾向", "打开", "邮箱", "手机号", "公开核对", "只看国内"],
    "en": ["Social Radar", "Search public social platforms worldwide, "
           "get a report", "Search", "Username", "Keyword", "Brand",
           "All platforms", "Global", "China + global",
           "Enter a username, email, phone, keyword or brand", "Search", "Demo",
           "Found", "Unknown", "Not found", "Public mentions",
           "Checked", "Download report", "Platforms",
           "Public content only — no login; email/phone stored masked",
           "Searching public pages platform by platform…",
           "History", "Check updates", "Username variants",
           "Sentiment", "Open", "Email", "Phone", "Public checks", "China only"],
    "ja": ["ソーシャルレーダー", "世界の公開SNSを一括検索してレポート生成",
           "検索", "ユーザー名", "キーワード", "ブランド",
           "全プラットフォーム", "グローバル", "中国＋グローバル",
           "ユーザー名・メール・電話番号・キーワードを入力", "検索開始",
           "デモ", "見つかった", "不明", "見つからない", "公開メンション",
           "確認済み", "レポート保存", "プラットフォーム",
           "公開情報のみ・ログイン不要・個人情報は取得しません",
           "各プラットフォームの公開ページを確認中…",
           "履歴", "更新確認", "ユーザー名の候補", "感情傾向", "開く", "メール", "電話番号", "公開チェック", "中国のみ"],
    "ko": ["소셜 레이더", "전 세계 공개 소셜 플랫폼을 한 번에 검색해 보고서 생성",
           "검색", "사용자명", "키워드", "브랜드", "모든 플랫폼",
           "글로벌", "중국 + 글로벌", "사용자명, 이메일, 전화번호, 키워드 입력",
           "검색 시작", "데모", "찾음", "알 수 없음", "없음",
           "공개 언급", "확인함", "보고서 다운로드", "플랫폼",
           "공개 콘텐츠만 조회 · 로그인 없음 · 개인정보 수집 없음",
           "플랫폼별 공개 페이지를 확인 중…", "기록", "업데이트 확인",
           "사용자명 변형", "감성", "열기", "이메일", "전화번호", "공개 확인", "중국만"],
    "es": ["Social Radar", "Busca en redes públicas de todo el mundo "
           "y genera un informe", "Buscar", "Usuario", "Palabra clave",
           "Marca", "Todas las plataformas", "Global", "China + global",
           "Escribe usuario, correo, teléfono o marca", "Buscar",
           "Ejemplo", "Encontrado", "Desconocido", "No encontrado",
           "Menciones públicas", "Revisado", "Descargar informe",
           "Plataformas",
           "Solo contenido público: sin inicio de sesión ni datos privados",
           "Revisando páginas públicas plataforma por plataforma…",
           "Historial", "Buscar actualizaciones",
           "Variantes de usuario", "Sentimiento", "Abrir", "Correo", "Teléfono", "Comprobaciones públicas", "Solo China"],
    "fr": ["Social Radar", "Recherchez les réseaux publics du monde "
           "entier et générez un rapport", "Recherche",
           "Nom d'utilisateur", "Mot-clé", "Marque",
           "Toutes les plateformes", "Mondial", "Chine + mondial",
           "Utilisateur, e-mail, téléphone ou marque",
           "Rechercher", "Démo", "Trouvé", "Inconnu", "Introuvable",
           "Mentions publiques", "Vérifié", "Télécharger le rapport",
           "Plateformes",
           "Contenu public uniquement — sans connexion ni données privées",
           "Vérification des pages publiques plateforme par plateforme…",
           "Historique", "Vérifier les mises à jour",
           "Variantes du nom", "Sentiment", "Ouvrir", "E-mail", "Téléphone", "Vérifications publiques", "Chine uniquement"],
    "de": ["Social Radar", "Öffentliche Social-Media-Plattformen "
           "weltweit durchsuchen und Bericht erstellen", "Suche",
           "Benutzername", "Stichwort", "Marke", "Alle Plattformen",
           "Global", "China + global",
           "Benutzername, E-Mail, Telefon oder Marke eingeben", "Suchen",
           "Demo", "Gefunden", "Unbekannt", "Nicht gefunden",
           "Öffentliche Erwähnungen", "Geprüft", "Bericht herunterladen",
           "Plattformen",
           "Nur öffentliche Inhalte — kein Login, keine privaten Daten",
           "Öffentliche Seiten werden Plattform für Plattform geprüft…",
           "Verlauf", "Updates prüfen", "Namensvarianten",
           "Stimmung", "Öffnen", "E-Mail", "Telefon", "Öffentliche Prüfungen", "Nur China"],
    "pt": ["Social Radar", "Pesquise redes públicas do mundo todo e "
           "gere um relatório", "Pesquisa", "Usuário", "Palavra-chave",
           "Marca", "Todas as plataformas", "Global", "China + global",
           "Digite usuário, e-mail, telefone ou marca", "Pesquisar",
           "Exemplo", "Encontrado", "Desconhecido", "Não encontrado",
           "Menções públicas", "Verificado", "Baixar relatório",
           "Plataformas",
           "Somente conteúdo público — sem login nem dados privados",
           "Verificando páginas públicas plataforma por plataforma…",
           "Histórico", "Verificar atualizações",
           "Variações do usuário", "Sentimento", "Abrir", "E-mail", "Telefone", "Verificações públicas", "Só China"],
    "ru": ["Social Radar", "Поиск по публичным соцсетям всего мира "
           "и готовый отчёт", "Поиск", "Имя пользователя",
           "Ключевое слово", "Бренд", "Все платформы", "Глобально",
           "Китай + глобально",
           "Имя пользователя, почта, телефон или бренд", "Найти",
           "Пример", "Найдено", "Неизвестно", "Не найдено",
           "Публичные упоминания", "Проверено", "Скачать отчёт",
           "Платформы",
           "Только публичный контент — без входа и личных данных",
           "Проверяем публичные страницы по платформам…",
           "История", "Проверить обновления", "Варианты имени",
           "Тональность", "Открыть", "Почта", "Телефон", "Публичные проверки", "Только Китай"],
    "ar": ["رادار التواصل", "ابحث في منصات التواصل العامة حول العالم "
           "وأنشئ تقريرًا", "بحث", "اسم المستخدم", "كلمة مفتاحية",
           "علامة تجارية", "كل المنصات", "عالمي", "الصين + عالمي",
           "أدخل اسم مستخدم أو بريدًا أو هاتفًا أو علامة", "ابدأ البحث", "مثال",
           "تم العثور", "غير مؤكد", "غير موجود", "إشارات عامة",
           "تم الفحص", "تنزيل التقرير", "المنصات",
           "محتوى عام فقط — دون تسجيل دخول أو بيانات خاصة",
           "جارٍ فحص الصفحات العامة منصة تلو الأخرى…",
           "السجل", "التحقق من التحديثات", "صيغ الاسم",
           "المشاعر", "فتح", "البريد", "الهاتف", "فحوص عامة", "الصين فقط"],
}

LANGS = list(_ROWS)
UI = {lang: dict(zip(_KEYS, values)) for lang, values in _ROWS.items()}
RTL = {"ar"}

# 应用名（与 LANGS 同序：zh-CN, en, ja, ko, es, fr, de, pt, ru, ar）
APP_NAMES = ("全球社交雷达", "Social Radar", "グローバルSNSレーダー", "글로벌 소셜 레이더", "Radar social global", "Radar social mondial", "Globales Social-Radar", "Radar social global", "Глобальный социальный радар", "الرادار الاجتماعي العالمي")


def app_name(lang=None):
    """应用名随语言切换；未知语言回退中文名。"""
    if lang:
        key = str(lang).strip().lower().replace("_", "-")
        for code, name in zip(LANGS, APP_NAMES):
            if key == code.lower() or key.startswith(code.lower() + "-"):
                return name
        if key.startswith("zh"):
            return APP_NAMES[0]
    return APP_NAMES[0]

for _lang, _name in zip(LANGS, APP_NAMES):
    UI[_lang]["title"] = _name
del _lang, _name
