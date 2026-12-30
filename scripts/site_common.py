"""Read the existing browser dictionaries without maintaining a second catalog."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://npsomewhere.com"


def catalog():
    source = ROOT / "assets/js/i18n.js"
    script = """
const fs = require('node:fs');
const vm = require('node:vm');
const result = vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8') +
  ';' + fs.readFileSync(process.argv[2], 'utf8') +
  '; ({ translations: I18N, languages: SUPPORTED, config: window.SOMEWHERE })', { window: {} }, { timeout: 1000 });
process.stdout.write(JSON.stringify(result));
"""
    return json.loads(subprocess.check_output(["node", "-e", script, str(source), str(ROOT / "assets/js/config.js")], text=True))


def home_path(lang):
    return "/" if lang == "ko" else "/" + lang.lower() + "/"


IMPORT_PLACE_COPY = {
    "ko": {
        "title": "구글 지도에서 장소 SOMEWHERE로 가져오기",
        "description": "구글 지도에서 장소나 공개 목록을 공유하거나 링크를 붙여넣어 SOMEWHERE 여행 일정으로 간편하게 가져오는 방법을 안내해요",
        "heading_html": "구글 지도에서 장소<br />SOMEWHERE로 가져오기",
        "intro": "Google 지도 공개 목록도 아래와 같은 방법으로 한 번에 가져올 수 있고, 임시보관함의 ‘+ 추가’ → ‘Google 지도 링크로 추가’에 공유 링크를 직접 붙여넣어 추가할 수도 있어요. 가져올 때 장소 카테고리도 자동으로 설정돼요.",
        "alt_1": "구글 지도 장소 화면 하단 공유 선택",
        "alt_2": "공유 시트에서 SOMEWHERE 앱 선택",
        "tip": "안 보일 경우 맨 오른쪽에 있는 ‘더 보기’ 선택 후 ‘SOMEWHERE 앱’ 선택",
    },
    "en": {
        "title": "Import Places from Google Maps to SOMEWHERE",
        "description": "Learn how to share places or public lists from Google Maps, or paste a shared link directly, to save them into the SOMEWHERE travel planner app",
        "heading_html": "Import Places from Google Maps<br />to SOMEWHERE",
        "intro": "You can import public Google Maps lists as shown below, or paste a shared link directly under Saved items → '+ Add' → 'Add via Google Maps link'. Place categories are set automatically when imported.",
        "alt_1": "Tap Share at the bottom of the place details in Google Maps",
        "alt_2": "Select SOMEWHERE in the share sheet",
        "tip": "If you don't see it, tap 'More' on the far right and select SOMEWHERE",
    },
}
