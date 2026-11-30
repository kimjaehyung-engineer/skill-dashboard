"""
스킬 대시보드 데이터 갱신 스크립트
실행: python refresh_skills.py
설치된 스킬 폴더(~/.gemini/config/skills, ~/.agents/skills, ~/.gemini/config/plugins)를 다시 스캔하여 skills-data.js를 최신화합니다.
"""
import json
import re
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EXISTING_JS = BASE_DIR / "skills-data.js"

# 기존 한국어 요약 사전 유지
existing_ko = {
    "hyperframes": "HTML/CSS 애니메이션을 MP4 비디오로 정밀 렌더링하는 HyperFrames 영상 제작 코어 스킬입니다.",
    "hyperframes-cli": "HyperFrames 프로젝트 스캐폴딩, 프레임 점검, 타임라인 편집, 프리뷰 및 렌더링 CLI 도구입니다.",
    "hyperframes-registry": "편집 가능한 소스 형태로 바로 가져다 쓸 수 있는 약 450개 HyperFrames 비디오 블록·컴포넌트 레지스트리입니다.",
    "suno-engineer": "Suno AI 최신 모델(v6 계열) 스타일 프롬프트 설계, 보컬·구조 태그([Verse], [Chorus], Performance Cues) 및 음원 품질 최적화 전문 스킬입니다.",
    "suno_daily_english_mv": "영어 신곡 작곡(남성·여성·혼성 듀엣 자동 로테이션)부터 Suno 브라우저 음원 자동 생성, 한·영 이중 자막 MV 렌더링, 유튜브 일일 업로드까지 실행하는 자동화 스킬입니다.",
}
if EXISTING_JS.exists():
    raw = EXISTING_JS.read_text(encoding="utf-8")
    prefix = "window.SKILLS_DATA = "
    if raw.startswith(prefix):
        try:
            items = json.loads(raw[len(prefix):].rstrip().rstrip(";"))
            for it in items:
                if it.get("folder") and it.get("summaryKo") and it["folder"] not in existing_ko:
                    existing_ko[it["folder"]] = it["summaryKo"]
        except Exception:
            pass

HOME = Path.home()
SOURCES = [
    ("custom", HOME / ".gemini" / "config" / "skills"),
    ("agents", HOME / ".agents" / "skills"),
    ("plugin", HOME / ".gemini" / "config" / "plugins"),
]

CUSTOM_CATEGORIES = {
    "civil_pmo_multiagent_team": "건설·토목·소방",
    "dongtan_intersection_traffic_sim_rules": "건설·토목·소방",
    "dongtan_ontology_rules": "건설·토목·소방",
    "dongtan_tram_checklist_updater": "건설·토목·소방",
    "intersection_traffic_control": "건설·토목·소방",
    "jecheon_yeongwol_risk_analysis": "건설·토목·소방",
    "tunnel_checklist_db": "건설·토목·소방",
    "ro_analysis": "건설·토목·소방",
    "strut_anchor_app_principles": "건설·토목·소방",
    "xslope": "건설·토목·소방",
    "geotechnical_manual_builder": "건설·토목·소방",
    "manual_authoring_guidelines": "건설·토목·소방",
    "civil_architecture_shorts_builder": "건설·토목·소방",
    "fire_safety_shorts_builder": "건설·토목·소방",
    "blogger_post_converter": "건설·토목·소방",
    "hwp_processing": "문서·파일·미디어",
    "pdf_processing": "문서·파일·미디어",
    "docx": "문서·파일·미디어",
    "pptx": "문서·파일·미디어",
    "excel_csv_processing": "문서·파일·미디어",
    "checklist_markdown": "문서·파일·미디어",
    "premium_html_manual_builder": "문서·파일·미디어",
    "math_formula_inspector": "문서·파일·미디어",
    "humanizer": "문서·파일·미디어",
    "file_automation": "문서·파일·미디어",
    "date_naming_convention": "문서·파일·미디어",
    "folder_sync_backup": "문서·파일·미디어",
    "archive_management": "문서·파일·미디어",
    "document_search": "문서·파일·미디어",
    "report_generator": "문서·파일·미디어",
    "daily_work_journal": "문서·파일·미디어",
    "image_processing": "문서·파일·미디어",
    "audio_processing": "문서·파일·미디어",
    "ai_music_video_pipeline": "문서·파일·미디어",
    "suno-engineer": "문서·파일·미디어",
    "suno_daily_english_mv": "문서·파일·미디어",
    "hyperframes": "문서·파일·미디어",
    "hyperframes-cli": "문서·파일·미디어",
    "hyperframes-registry": "문서·파일·미디어",
    "web_scraping": "문서·파일·미디어",
    "upbit_crypto_bot_manager": "문서·파일·미디어",
    "computer-repair-skill": "문서·파일·미디어",
    "general_utilities": "문서·파일·미디어",
    "document_prep_nlm": "NotebookLM·리서치",
    "notebook_source_manager": "NotebookLM·리서치",
    "notebooklm_query_builder": "NotebookLM·리서치",
    "knowledge_extraction": "NotebookLM·리서치",
    "research_to_action": "NotebookLM·리서치",
    "ui-ux-pro-max": "웹·UI·개발도구",
    "impeccable": "웹·UI·개발도구",
    "taste-skill": "웹·UI·개발도구",
    "process_map_custom_node_builder": "웹·UI·개발도구",
    "webapp_testing": "웹·UI·개발도구",
    "archify": "웹·UI·개발도구",
    "graphify": "웹·UI·개발도구",
    "brainstorming": "웹·UI·개발도구",
    "herdr": "웹·UI·개발도구",
    "skill-repair": "웹·UI·개발도구",
    "managing-python-dependencies": "웹·UI·개발도구",
    "ml-best-practices": "웹·UI·개발도구",
    "developing-with-streamlit": "웹·UI·개발도구",
}

PLUGIN_GROUPS = {
    "superpowers": "에이전트·개발 워크플로우",
    "google-antigravity-sdk": "에이전트·개발 워크플로우",
    "gdocs": "Google Workspace",
    "gsheets": "Google Workspace",
    "gslides": "Google Workspace",
    "gdrive": "Google Workspace",
    "gcalendar": "Google Workspace",
    "data-agent-kit-plugin": "GCP·데이터·AI",
    "firebase": "GCP·데이터·AI",
    "google-cloud-developer": "GCP·데이터·AI",
    "gemini-api": "GCP·데이터·AI",
    "google-developer-knowledge": "GCP·데이터·AI",
    "chrome-devtools-plugin": "웹·모바일·문서참조",
    "android-cli-plugin": "웹·모바일·문서참조",
    "modern-web-guidance-plugin": "웹·모바일·문서참조",
    "context7": "웹·모바일·문서참조",
    "genomics": "과학·바이오·문헌연구",
    "structural-biology": "과학·바이오·문헌연구",
    "chemistry": "과학·바이오·문헌연구",
    "scientific-literature": "과학·바이오·문헌연구",
    "science-overview": "과학·바이오·문헌연구",
}

def parse_frontmatter(text):
    text_clean = text.lstrip("\ufeff")
    if not text_clean.startswith("---"):
        return None, text_clean
    parts = re.split(r"^---\s*$", text_clean, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return None, text_clean
    fm_raw, body = parts[1], parts[2]
    data = {}
    m_name = re.search(r"^name:\s*(.+)$", fm_raw, flags=re.MULTILINE)
    if m_name:
        data["name"] = m_name.group(1).strip().strip('"').strip("'")
    lines = fm_raw.splitlines()
    desc_lines, in_desc = [], False
    for line in lines:
        if re.match(r"^description:\s*", line):
            val = re.sub(r"^description:\s*", "", line).strip()
            if val in (">-", ">", "|", "|-", ""):
                in_desc = True
            else:
                if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                    val = val[1:-1]
                desc_lines.append(val)
                in_desc = True
        elif in_desc:
            if line.startswith("  ") or line.startswith("\t"):
                desc_lines.append(line.strip())
            else:
                in_desc = False
    if desc_lines:
        data["description"] = " ".join(desc_lines).strip()
    return data, body

def fallback_summary(body):
    lines = [l.strip() for l in body.splitlines() if l.strip()]
    title, desc = "", ""
    for l in lines:
        if l.startswith("# ") and not title:
            title = l[2:].strip()
        elif not l.startswith("#") and not l.startswith("---") and not desc:
            desc = re.sub(r"\*\*(.+?)\*\*", r"\1", l)
            break
    return title, desc

skills = []
for src_type, base_dir in SOURCES:
    if not base_dir.exists():
        continue
    for skill_md in sorted(base_dir.rglob("SKILL.md")):
        rel_parts = skill_md.relative_to(base_dir).parts
        if any(p.startswith(".") or p == "node_modules" for p in rel_parts):
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm, body = parse_frontmatter(text)
        folder_dir = skill_md.parent
        folder_name = folder_dir.name
        plugin_name = None
        if src_type == "plugin":
            plugin_name = rel_parts[0]
            if folder_name == "skills":
                folder_name = plugin_name
        has_frontmatter = fm is not None and bool(fm.get("name"))
        fb_title, fb_desc = fallback_summary(body)
        name = (fm.get("name") if fm else None) or fb_title or folder_name
        desc = (fm.get("description") if fm else None) or fb_desc or ""
        category = (
            CUSTOM_CATEGORIES.get(folder_name, "GCP·BigQuery·데이터")
            if src_type in ("custom", "agents")
            else PLUGIN_GROUPS.get(plugin_name, "기타 플러그인")
        )
        skills.append({
            "id": f"{src_type}:{plugin_name + ':' if plugin_name else ''}{folder_name}",
            "name": name,
            "folder": folder_name,
            "description": desc,
            "summaryKo": existing_ko.get(folder_name, desc[:140]),
            "source": src_type,
            "plugin": plugin_name,
            "category": category,
            "path": skill_md.as_posix(),
            "dirPath": folder_dir.as_posix(),
            "hasFrontmatter": has_frontmatter,
            "hasScripts": (folder_dir / "scripts").exists(),
            "hasReferences": (folder_dir / "references").exists() or (folder_dir / "reference").exists(),
        })

custom_names = Counter(s["name"] for s in skills if s["source"] == "custom")
for s in skills:
    issues = []
    if not s["hasFrontmatter"]:
        issues.append("YAML 프론트매터 누락")
    if s["source"] == "custom" and custom_names[s["name"]] > 1:
        issues.append("스킬 표시명 중복")
    if s["source"] == "agents" and any(c["folder"] == s["folder"] and c["source"] == "custom" for c in skills):
        issues.append("config/skills 중복 설치")
    s["issues"] = issues

EXISTING_JS.write_text("window.SKILLS_DATA = " + json.dumps(skills, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
print(f"갱신 완료: 총 {len(skills)}개 스킬 -> {EXISTING_JS}")
