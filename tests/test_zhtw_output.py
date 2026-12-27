"""語音轉錄的中文字幕一律輸出台灣正體。"""
import pytest

from videotrans.util.help_zhtw import convert_items, to_taiwan


@pytest.mark.parametrize("source, expected", [
    ("这个软件的视频质量很好", "這個軟體的影片品質很好"),
    ("用鼠标打开数据库", "用滑鼠打開資料庫"),
    # 已經是正體的詞不可被逐字改掉
    ("他干擾皇后", "他干擾皇后"),
    ("干涉、干预、公里里程", "干涉、干預、公里里程"),
])
def test_to_taiwan(source, expected):
    assert to_taiwan(source) == expected


@pytest.mark.parametrize("language, text, expected", [
    ("zh", "软件", "軟體"),
    ("yue", "软件", "軟體"),
    ("auto", "软件", "軟體"),
    # 日文與其他語言的漢字不動
    ("ja", "国会", "国会"),
    ("auto", "国会の話", "国会の話"),
    ("en", "软件", "软件"),
    (None, "软件", "软件"),
])
def test_convert_items_by_language(language, text, expected):
    items = [{"text": text}]
    convert_items(items, language)
    assert items[0]["text"] == expected
