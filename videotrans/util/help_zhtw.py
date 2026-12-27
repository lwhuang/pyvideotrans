"""把辨識出的中文字幕轉成台灣正體。

用在語音轉錄的最後存檔步驟，因此與選用哪個辨識引擎無關。
"""
import re
import sys
from functools import lru_cache

import zhconv

# zhconv 內建表沒換到、或會轉錯的詞；簡體與繁體寫法都要列
WORDS = {
    '影片': ('视频', '視頻'),
    '品質': ('质量', '質量'),
    '資訊': ('信息',),
    '預設': ('默认', '默認'),
    '記憶體': ('内存', '內存'),
    '列印': ('打印',),
    '硬碟': ('硬盘', '硬盤'),
    '伺服器': ('服务器', '服務器'),
    '螢幕': ('屏幕',),
    '程式碼': ('代码', '代碼'),
    '干擾': ('干扰', '干擾'),
    '干涉': ('干涉',),
    '干預': ('干预', '干預'),
    '公里': ('公里',),
    '里程': ('里程',),
}


@lru_cache(maxsize=None)
def _load_table():
    """把 zhconv 的 zh-tw 表換成加上本專案詞彙的版本，只做一次。"""
    # zhconv 沒有公開的「永久加詞」介面，convert(update=) 每次呼叫都重算前綴表
    core = sys.modules['zhconv.zhconv']
    core.loaddict()
    table = {**core.zhcdicts['zh2Hant'], **core.zhcdicts['zh2TW']}
    # 本來就正確的正體詞原樣通過，避免被逐字改掉
    for word in list(table.values()):
        if len(word) > 1:
            table.setdefault(word, word)
    for target, sources in WORDS.items():
        table.update(dict.fromkeys(sources, target))
    core.dict_zhtw = table
    core.pfsdict['zh-tw'] = core.getpfset(table)


def to_taiwan(text: str) -> str:
    _load_table()
    return zhconv.convert(text, 'zh-tw')


def convert_items(items, language) -> None:
    """依發音語言決定是否就地轉換每條字幕的 text。"""
    language = (language or '').lower()
    wanted = language.startswith(('zh', 'yue'))
    # 自動偵測時，含假名就視為日文，不動它的漢字
    if language == 'auto':
        wanted = not re.search('[\u3040-\u30ff]', ''.join(it['text'] for it in items))
    if wanted:
        for it in items:
            it['text'] = to_taiwan(it['text'])
