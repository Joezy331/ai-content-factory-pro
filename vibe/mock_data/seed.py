"""Mock 数据种子 (spec #33)。

规模要求：
- Expressions: 160  (>= 150)
- Music: 80           (>= 80)
- Hashtags: 100       (>= 100)
- Snapshots: 生成于 generate_snapshots()，640+ (>= 500)

覆盖主题 (spec #33)：
旅行 / 夜景 / 自拍 / 人像 / 情侣 / 日常 / 穿搭 / 咖啡 /
城市 / 海边 / 情绪 / 孤独 / 爱情 / 电影感 / 胶片

每条数据带 platform / heat_score / growth_rate / created_at / updated_at /
snapshot，Dashboard 因此能展示真实的趋势变化。
"""

from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta

# ==================== 主题默认标签 ====================

THEME_DEFAULTS: dict[str, dict] = {
    "夜景":   {"emotion": ["孤独", "疏离", "自由"], "style": ["电影感", "冷感"],
               "scene": ["夜景", "城市", "街头"], "platforms": ["douyin", "xiaohongshu", "instagram"]},
    "海边":   {"emotion": ["治愈", "自由", "释然"], "style": ["清新", "文艺"],
               "scene": ["海边", "日落", "自然"], "platforms": ["xiaohongshu", "instagram", "douyin"]},
    "旅行":   {"emotion": ["自由", "期待", "热爱"], "style": ["文艺", "公路片"],
               "scene": ["旅行", "山野", "在路上"], "platforms": ["douyin", "xiaohongshu", "instagram", "tiktok"]},
    "咖啡":   {"emotion": ["平静", "治愈"], "style": ["生活感", "胶片"],
               "scene": ["咖啡", "午后", "室内"], "platforms": ["xiaohongshu", "instagram"]},
    "穿搭":   {"emotion": ["自信", "松弛"], "style": ["时尚", "街拍"],
               "scene": ["穿搭", "街拍", "人像"], "platforms": ["xiaohongshu", "instagram", "tiktok"]},
    "人像":   {"emotion": ["自信", "温柔"], "style": ["胶片", "人像"],
               "scene": ["人像", "自拍", "光线"], "platforms": ["xiaohongshu", "instagram", "douyin"]},
    "情侣":   {"emotion": ["心动", "浪漫", "甜"], "style": ["日系", "温柔"],
               "scene": ["情侣", "约会", "日常"], "platforms": ["douyin", "xiaohongshu"]},
    "日常":   {"emotion": ["快乐", "满足", "热爱"], "style": ["生活感", "vlog"],
               "scene": ["日常", "生活", "记录"], "platforms": ["douyin", "xiaohongshu", "instagram"]},
    "情绪":   {"emotion": ["emo", "清醒", "自愈"], "style": ["文学", "冷感"],
               "scene": ["情绪", "独处", "夜晚"], "platforms": ["douyin", "xiaohongshu", "instagram"]},
    "孤独":   {"emotion": ["孤独", "自由", "清醒"], "style": ["文学", "冷感"],
               "scene": ["独处", "夜晚", "城市"], "platforms": ["xiaohongshu", "instagram", "douyin"]},
    "爱情":   {"emotion": ["深情", "克制", "遗憾"], "style": ["文学", "电影感"],
               "scene": ["爱情", "人像", "情绪"], "platforms": ["douyin", "xiaohongshu", "instagram"]},
    "电影感": {"emotion": ["自由", "浪漫", "孤独"], "style": ["电影感", "文艺"],
               "scene": ["城市", "街头", "光影"], "platforms": ["instagram", "xiaohongshu", "douyin"]},
    "胶片":   {"emotion": ["怀旧", "温柔"], "style": ["胶片", "复古"],
               "scene": ["胶片", "光影", "日常"], "platforms": ["instagram", "xiaohongshu"]},
    "城市":   {"emotion": ["孤独", "治愈", "烟火气"], "style": ["生活感", "电影感"],
               "scene": ["城市", "街头", "夜晚"], "platforms": ["douyin", "xiaohongshu", "instagram"]},
    "励志":   {"emotion": ["热血", "清醒", "希望"], "style": ["励志", "成长"],
               "scene": ["日常", "成长", "自我"], "platforms": ["douyin", "xiaohongshu"]},
}

# ==================== Expressions (160) ====================
# (text, theme[, music_hint])

_EXPRESSIONS_RAW: list[tuple] = [
    # --- 夜景 (12) ---
    ("凌晨两点的城市，只剩我和路灯", "夜景", "Sweater Weather"),
    ("这个城市的晚风，吹散了太多人", "夜景", "晚风"),
    ("落日是白天的告别，霓虹是夜晚的温柔", "夜景"),
    ("一个人走夜路的时候，风都是自由的", "夜景"),
    ("城市那么大，霓虹那么亮，没有一盏为我而留", "夜景", "Another Love"),
    ("晚风把整条街吹成了电影", "夜景", "About You"),
    ("夜色温柔，适合想你", "夜景"),
    ("路灯下的影子，比白天诚实", "夜景"),
    ("天亮之前，先把自己还给自己", "夜景"),
    ("十字路口的红灯，是城市给的喘息", "夜景"),
    ("晚风踩着云朵，月亮贩售快乐", "夜景"),
    ("星光不问赶路人", "夜景"),
    # --- 海边 (10) ---
    ("海是蓝色的解药", "海边", "Ocean Eyes"),
    ("风替我把烦恼吹进了海里", "海边"),
    ("看海的人，都是想被治愈的吧", "海边"),
    ("潮水退了，心事还在", "海边"),
    ("把想说的都留给海风", "海边"),
    ("海浪不会回头，我也是", "海边"),
    ("面朝大海，把emo调成静音", "海边"),
    ("日落是海的心跳", "海边", "Golden Hour"),
    ("我们看海去吧，就现在", "海边"),
    ("海边长大的孩子，心里都有潮汐", "海边"),
    # --- 旅行 (12) ---
    ("生活不止眼前的苟且，还有下一站", "旅行"),
    ("世界那么大，先去再说", "旅行"),
    ("旅行的意义是回家的时候变了一点点", "旅行"),
    ("背包一收，烦恼留在原地", "旅行", "Riptide"),
    ("在陌生的城市，做全新的自己", "旅行"),
    ("车票是成年人的任意门", "旅行"),
    ("出发本身就是答案", "旅行"),
    ("山川湖海，都是人间理想", "旅行"),
    ("别等以后，以后是个骗局", "旅行"),
    ("人在路上，心就自由了", "旅行"),
    ("山不见我，我自去见山", "旅行"),
    ("答案在路上，自由在风里", "旅行", "蓝莲花"),
    # --- 咖啡 (10) ---
    ("生活很苦，咖啡先甜为敬", "咖啡"),
    ("一杯美式，装下整个下午的心事", "咖啡"),
    ("咖啡因是我的合法多巴胺", "咖啡"),
    ("工位续命水，打工人的浪漫", "咖啡"),
    ("拿铁拉花，是牛奶写给咖啡的情书", "咖啡"),
    ("咖啡馆是城市的避难所", "咖啡"),
    ("冰美式，成年人的清醒剂", "咖啡"),
    ("下午三点，咖啡比老板先醒", "咖啡"),
    ("独自喝咖啡的人，都在偷偷自愈", "咖啡"),
    ("苦到极致，就是回甘", "咖啡"),
    # --- 穿搭 (10) ---
    ("穿搭是最低成本的性格表达", "穿搭"),
    ("今天的OOTD，是给世界的自我介绍", "穿搭"),
    ("黑色永远安全，风格从不设限", "穿搭"),
    ("会穿的人，把日子过成了秀场", "穿搭"),
    ("简约不是少，而是刚刚好", "穿搭"),
    ("衣服是盔甲，也是软肋", "穿搭"),
    ("松弛感穿搭，先松了自己", "穿搭"),
    ("不追潮流，我只成为风格", "穿搭"),
    ("镜子里的自己，今天也很不错", "穿搭"),
    ("人间清醒，从穿衣自由开始", "穿搭"),
    # --- 人像/自拍 (10) ---
    ("镜头会记得，我也曾这样年轻", "人像"),
    ("三分靠颜值，七分靠光线", "人像"),
    ("自拍是写给未来的自己看的", "人像"),
    ("这个角度，我愿称之为天选", "人像"),
    ("不完美，才独一无二", "人像"),
    ("快门一按，青春就有存档了", "人像"),
    ("原相机直出，是给自己最大的底气", "人像"),
    ("表情管理失败，但快乐是真的", "人像"),
    ("记录的意义，是让瞬间变成永远", "人像"),
    ("光线刚好，我也刚好", "人像"),
    # --- 情侣 (10) ---
    ("爱是本能，也是修行", "情侣"),
    ("被爱的时候，人是会发光的", "情侣"),
    ("双向奔赴才有意义", "情侣", "Perfect"),
    ("你来了之后，四季都变得浪漫", "情侣"),
    ("爱要说出口，也要记在心上", "情侣"),
    ("遇见你，是我所有计划外的惊喜", "情侣"),
    ("慢慢来，比较快", "情侣"),
    ("吵不散的，才叫我们", "情侣"),
    ("陪伴是最长情的告白", "情侣"),
    ("你眼里的星光，比城市霓虹亮", "情侣"),
    # --- 日常 (16) ---
    ("生活嘛，开心最重要", "日常"),
    ("平凡日子里的高光时刻", "日常"),
    ("把日子过成段子", "日常"),
    ("今日份的快乐已到账", "日常"),
    ("普通人的生活，也值得被记录", "日常"),
    ("好好吃饭，就是好好生活", "日常"),
    ("快乐是自找的", "日常"),
    ("今天也是元气满满的一天", "日常"),
    ("生活的答案，藏在柴米油盐里", "日常"),
    ("认真生活的人，不会被辜负", "日常"),
    ("在人间凑数的日子里，也要闪闪发光", "日常"),
    ("生活明朗，万物可爱", "日常"),
    ("今天的风，把我吹得很自由", "日常"),
    ("收集日落，是我对生活的仪式感", "日常", "Golden Hour"),
    ("碎片日常，拼成完整自己", "日常"),
    ("热爱可抵岁月漫长", "日常"),
    # --- 情绪 (10) ---
    ("成年人的崩溃，是静音模式", "情绪", "Lovely"),
    ("情绪稳定，是最高级的自律", "情绪"),
    ("允许一切发生", "情绪"),
    ("我的emo，明早自动愈合", "情绪"),
    ("人在低谷的时候，就安静扎根", "情绪"),
    ("不舒服的关系，就礼貌退场", "情绪"),
    ("内耗到此为止", "情绪"),
    ("情绪没有对错，只有需要被看见", "情绪"),
    ("把心事调成飞行模式", "情绪"),
    ("自愈能力，是成年人的超能力", "情绪"),
    # --- 孤独 (10) ---
    ("孤独是常态，热闹是意外", "孤独"),
    ("一个人，也要活成一支队伍", "孤独"),
    ("享受孤独，是灵魂的自由", "孤独"),
    ("低质量的合群，不如高质量的独处", "孤独"),
    ("孤独的人，有自己的宇宙", "孤独"),
    ("一个人吃饭，也要好好摆盘", "孤独"),
    ("独处，是把生活还给自己", "孤独"),
    ("灵魂高级的人，都略带孤僻", "孤独"),
    ("孤独不是没人陪，而是没人懂", "孤独"),
    ("我与自己，久别重逢", "孤独"),
    # --- 爱情 (10) ---
    ("爱意会过期，人品不会", "爱情"),
    ("好的爱情，是彼此成就", "爱情"),
    ("爱是细节，不爱也是", "爱情"),
    ("先自爱，再爱人", "爱情"),
    ("遇见对的人，是锦上添花不是雪中送炭", "爱情"),
    ("喜欢是心动，爱是心定", "爱情"),
    ("做她的大地，别做她的天", "爱情"),
    ("爱她，就给她自由，不给她牢笼", "爱情"),
    ("温柔的人，最后都会被温柔以待", "爱情"),
    ("我们之间，隔着人海，也隔着成长", "爱情", "Someone You Loved"),
    # --- 电影感 (10) ---
    ("人生是旷野，不是轨道", "电影感"),
    ("把日子过成电影，自己当导演", "电影感"),
    ("每个平凡的日常，都是连续剧的番外", "电影感"),
    ("BGM一响，我就是主角", "电影感"),
    ("生活没有彩排，每天都是现场直播", "电影感"),
    ("镜头感是练出来的，故事感是活出来的", "电影感"),
    ("慢镜头里的日子，都是高光", "电影感", "About You"),
    ("剧本没有写的部分，我自己来", "电影感"),
    ("人生这部电影，我是唯一的主角", "电影感"),
    ("日子很淡，但镜头可以很美", "电影感"),
    # --- 胶片 (10) ---
    ("胶片过曝的地方，都是回忆", "胶片", "Photograph"),
    ("数码记录瞬间，胶片保存情绪", "胶片"),
    ("颗粒感，是时间的质感", "胶片"),
    ("胶卷有限，所以每一张都要认真", "胶片"),
    ("冲洗照片的过程，像在拆盲盒", "胶片"),
    ("复古的不是滤镜，是心态", "胶片"),
    ("胶片色，是阳光晒过的痕迹", "胶片"),
    ("按下快门的瞬间，时间有了实体", "胶片"),
    ("一卷胶卷，一段人生", "胶片"),
    ("不完美成像，才是生活的原片", "胶片"),
    # --- 城市 (10) ---
    ("万家灯火，总有一盏为你而亮", "城市"),
    ("城市的浪漫，藏在深夜的便利店里", "城市"),
    ("便利店关东煮，是深夜的救赎", "城市"),
    ("天台的风，比地上的自由", "城市"),
    ("霓虹之下，人人都有故事", "城市", "Blinding Lights"),
    ("雨后的街道，是城市的镜子", "城市"),
    ("十点半的地铁，装满晚归的灵魂", "城市", "Someone You Loved"),
    ("银河很近，梦想很远", "城市"),
    ("晚风把这座城，吹成了灰色电影", "城市"),
    ("凌晨的便利店，是城市的温柔", "城市"),
    # --- 励志 (10) ---
    ("理想主义者的尽头，是现实主义的开花", "励志"),
    ("允许自己做自己，允许别人做别人", "励志"),
    ("凡是过往，皆为序章", "励志"),
    ("与其焦虑，不如行动", "励志"),
    ("低谷的时候，每一步都是上坡", "励志"),
    ("别怕慢，就怕站", "励志"),
    ("把自己活成答案", "励志"),
    ("清醒地努力，比盲目地奔跑重要", "励志"),
    ("所有的逆袭，都是有备而来", "励志"),
    ("今天的自律，是明天的自由", "励志"),
]


def _build_expressions() -> list[dict]:
    out: list[dict] = []
    for idx, row in enumerate(_EXPRESSIONS_RAW):
        text, theme = row[0], row[1]
        music_hint = row[2] if len(row) > 2 else None
        defaults = THEME_DEFAULTS[theme]
        rng = random.Random(f"expr-{idx}-{text[:6]}")
        platforms = [p for p in defaults["platforms"] if rng.random() > 0.18]
        hashtags = [f"#{theme}"] + [
            f"#{s}" for s in defaults["scene"][:2]
        ] + [f"#{t}" for t in defaults["emotion"][:1]]
        out.append({
            "id": f"expr-{idx:03d}",
            "text": text,
            "theme": theme,
            "emotion": list(defaults["emotion"]),
            "style": list(defaults["style"]),
            "scene": list(defaults["scene"]),
            "platforms": platforms or ["douyin"],
            "hashtags": hashtags,
            "music_hint": music_hint,
            "base_heat": round(rng.uniform(45, 92), 1),
            "growth_rate": round(rng.uniform(-15, 140), 1),
        })
    return out


MOCK_EXPRESSIONS: list[dict] = _build_expressions()

# ==================== Music (80) ====================
# (title, artist, [moods], genre, region)

_MUSIC_RAW: list[tuple] = [
    # --- 华语 (48) ---
    ("起风了", "买辣椒也用券", ["治愈", "怀念"], "pop", "cn"),
    ("晚风", "告五人", ["温柔", "夏夜"], "indie", "cn"),
    ("爱人错过", "告五人", ["遗憾", "深情"], "indie", "cn"),
    ("在这寒冷的冬夜", "虎二", ["孤独", "冬天"], "ballad", "cn"),
    ("大鱼", "周深", ["空灵", "电影感"], "ost", "cn"),
    ("化身孤岛的鲸", "周深", ["孤独", "空灵"], "ost", "cn"),
    ("光年之外", "邓紫棋", ["大气", "深情"], "pop", "cn"),
    ("句号", "邓紫棋", ["释然", "成长"], "pop", "cn"),
    ("平凡之路", "朴树", ["励志", "公路"], "folk-rock", "cn"),
    ("生如夏花", "朴树", ["热烈", "诗意"], "folk-rock", "cn"),
    ("成都", "赵雷", ["温柔", "城市"], "folk", "cn"),
    ("南方姑娘", "赵雷", ["温柔", "怀念"], "folk", "cn"),
    ("蓝莲花", "许巍", ["自由", "励志"], "rock", "cn"),
    ("曾经的你", "许巍", ["自由", "青春"], "rock", "cn"),
    ("北京北京", "汪峰", ["孤独", "城市"], "rock", "cn"),
    ("海阔天空", "Beyond", ["热血", "经典"], "rock", "cn"),
    ("七里香", "周杰伦", ["青春", "浪漫"], "pop", "cn"),
    ("晴天", "周杰伦", ["青春", "怀念"], "pop", "cn"),
    ("说好不哭", "周杰伦", ["伤感", "深情"], "pop", "cn"),
    ("最伟大的作品", "周杰伦", ["艺术", "复古"], "pop", "cn"),
    ("告白气球", "周杰伦", ["甜", "浪漫"], "pop", "cn"),
    ("稻香", "周杰伦", ["治愈", "童年"], "pop", "cn"),
    ("江南", "林俊杰", ["深情", "经典"], "pop", "cn"),
    ("修炼爱情", "林俊杰", ["伤感", "成长"], "pop", "cn"),
    ("那些你很冒险的梦", "林俊杰", ["遗憾", "深情"], "pop", "cn"),
    ("十年", "陈奕迅", ["遗憾", "经典"], "pop", "cn"),
    ("好久不见", "陈奕迅", ["怀念", "温柔"], "pop", "cn"),
    ("富士山下", "陈奕迅", ["克制", "深情"], "pop", "cn"),
    ("倔强", "五月天", ["热血", "励志"], "rock", "cn"),
    ("突然好想你", "五月天", ["怀念", "伤感"], "rock", "cn"),
    ("温柔", "五月天", ["温柔", "深情"], "rock", "cn"),
    ("演员", "薛之谦", ["清醒", "伤感"], "pop", "cn"),
    ("刚刚好", "薛之谦", ["释然", "温柔"], "pop", "cn"),
    ("消愁", "毛不易", ["清醒", "孤独"], "folk", "cn"),
    ("像我这样的人", "毛不易", ["自嘲", "温柔"], "folk", "cn"),
    ("一荤一素", "毛不易", ["治愈", "怀念"], "folk", "cn"),
    ("云烟成雨", "房东的猫", ["温柔", "治愈"], "indie", "cn"),
    ("美好事物", "房东的猫", ["美好", "清新"], "indie", "cn"),
    ("小半", "陈粒", ["暗恋", "克制"], "indie", "cn"),
    ("奇妙能力歌", "陈粒", ["浪漫", "灵动"], "indie", "cn"),
    ("借我", "谢春花", ["勇敢", "青春"], "indie", "cn"),
    ("盗将行", "花粥", ["江湖", "故事感"], "folk", "cn"),
    ("出山", "花粥", ["洒脱", "国风"], "folk", "cn"),
    ("我曾", "隔壁老樊", ["遗憾", "成长"], "folk", "cn"),
    ("飞鸟和蝉", "任然", ["夏天", "遗憾"], "pop", "cn"),
    ("冬眠", "司南", ["冬天", "安静"], "ballad", "cn"),
    ("路过人间", "郁可唯", ["释然", "清醒"], "pop", "cn"),
    ("年少有为", "李荣浩", ["遗憾", "深情"], "pop", "cn"),
    ("麻雀", "李荣浩", ["平凡", "温柔"], "pop", "cn"),
    ("好想爱这个世界啊", "华晨宇", ["治愈", "拥抱"], "pop", "cn"),
    # --- 国际 (32) ---
    ("Blinding Lights", "The Weeknd", ["霓虹", "夜店", "复古"], "synthwave", "intl"),
    ("Save Your Tears", "The Weeknd", ["深情", "复古"], "synthpop", "intl"),
    ("Stay", "The Kid LAROI", ["热烈", "青春"], "pop", "intl"),
    ("As It Was", "Harry Styles", ["复古", "释然"], "pop", "intl"),
    ("Watermelon Sugar", "Harry Styles", ["夏日", "甜"], "pop-rock", "intl"),
    ("Sunflower", "Post Malone", ["轻松", "电影感"], "hip-hop", "intl"),
    ("Circles", "Post Malone", ["循环", "温柔"], "hip-hop", "intl"),
    ("Someone You Loved", "Lewis Capaldi", ["伤感", "深情"], "ballad", "intl"),
    ("Dance Monkey", "Tones and I", ["搞怪", "律动"], "indie-pop", "intl"),
    ("Heat Waves", "Glass Animals", ["氛围", "夏夜"], "indie", "intl"),
    ("Ocean Eyes", "Billie Eilish", ["空灵", "冷感"], "pop", "intl"),
    ("Lovely", "Billie Eilish", ["emo", "冷感"], "pop", "intl"),
    ("Bad Guy", "Billie Eilish", ["酷", "暗黑"], "pop", "intl"),
    ("Sweater Weather", "The Neighbourhood", ["冷感", "都市"], "indie-rock", "intl"),
    ("Riptide", "Vance Joy", ["清新", "自由"], "folk", "intl"),
    ("Ho Hey", "The Lumineers", ["热情", "民谣"], "folk", "intl"),
    ("Counting Stars", "OneRepublic", ["励志", "律动"], "pop-rock", "intl"),
    ("Memories", "Maroon 5", ["怀念", "温柔"], "pop", "intl"),
    ("Perfect", "Ed Sheeran", ["浪漫", "婚礼"], "ballad", "intl"),
    ("Photograph", "Ed Sheeran", ["怀念", "胶片"], "ballad", "intl"),
    ("Shape of You", "Ed Sheeran", ["律动", "热烈"], "dancehall", "intl"),
    ("Love Story", "Taylor Swift", ["浪漫", "青春"], "country-pop", "intl"),
    ("Anti-Hero", "Taylor Swift", ["自嘲", "清醒"], "synth-pop", "intl"),
    ("Cruel Summer", "Taylor Swift", ["夏日", "热烈"], "pop", "intl"),
    ("Levitating", "Dua Lipa", ["复古", "disco"], "disco-pop", "intl"),
    ("Say So", "Doja Cat", ["复古", "慵懒"], "disco-pop", "intl"),
    ("Flowers", "Miley Cyrus", ["独立", "自爱"], "pop", "intl"),
    ("Sunroof", "Nicky Youre", ["清新", "夏日"], "pop", "intl"),
    ("Golden Hour", "JVKE", ["浪漫", "电影感"], "classical-pop", "intl"),
    ("Until I Found You", "Stephen Sanchez", ["复古", "深情"], "retro-pop", "intl"),
    ("Snowman", "Sia", ["冬天", "空灵"], "pop", "intl"),
    ("About You", "The 1975", ["dream", "怀念"], "indie-pop", "intl"),
]


def _build_music() -> list[dict]:
    out: list[dict] = []
    for idx, (title, artist, moods, genre, region) in enumerate(_MUSIC_RAW):
        rng = random.Random(f"music-{title}")
        if region == "cn":
            platforms = ["douyin", "xiaohongshu", "spotify"]
            if rng.random() > 0.5:
                platforms.append("instagram")
        else:
            platforms = ["instagram", "tiktok", "spotify"]
            if rng.random() > 0.5:
                platforms.append("douyin")
        out.append({
            "id": f"music-{idx:03d}",
            "title": title,
            "artist": artist,
            "mood": moods,
            "genre": genre,
            "platforms": platforms,
            "base_heat": round(rng.uniform(40, 96), 1),
            "growth_rate": round(rng.uniform(-10, 130), 1),
        })
    return out


MOCK_MUSIC: list[dict] = _build_music()

# ==================== Hashtags (100) ====================

_HASHTAG_RAW: list[tuple] = [
    # 旅行 (10)
    ("#旅行vlog", "旅行"), ("#citywalk", "旅行"), ("#在路上", "旅行"),
    ("#去有风的地方", "旅行"), ("#山野徒步", "旅行"), ("#周末去哪儿", "旅行"),
    ("#小众旅行地", "旅行"), ("#旅行碎片", "旅行"), ("#出片圣地", "旅行"),
    ("#人间理想", "旅行"),
    # 夜景/城市 (10)
    ("#夜景", "夜景"), ("#城市摄影", "夜景"), ("#夜拍", "夜景"),
    ("#霓虹", "夜景"), ("#城市夜景", "夜景"), ("#深夜街头", "夜景"),
    ("#蓝调时刻", "夜景"), ("#城市漫游", "夜景"), ("#晚风", "夜景"),
    ("#都市夜归人", "夜景"),
    # 海边 (8)
    ("#海边", "海边"), ("#看海", "海边"), ("#日落", "海边"),
    ("#海边拍照", "海边"), ("#海边的风", "海边"), ("#治愈大海", "海边"),
    ("#日出", "海边"), ("#海岛度假", "海边"),
    # 咖啡 (8)
    ("#咖啡", "咖啡"), ("#咖啡探店", "咖啡"), ("#冰美式", "咖啡"),
    ("#咖啡馆", "咖啡"), ("#拿铁", "咖啡"), ("#手冲咖啡", "咖啡"),
    ("#咖啡日常", "咖啡"), ("#下午茶", "咖啡"),
    # 穿搭 (10)
    ("#ootd", "穿搭"), ("#穿搭", "穿搭"), ("#每日穿搭", "穿搭"),
    ("#穿搭分享", "穿搭"), ("#松弛感穿搭", "穿搭"), ("#极简穿搭", "穿搭"),
    ("#秋冬穿搭", "穿搭"), ("#街拍", "穿搭"), ("#穿搭日记", "穿搭"),
    ("#风格穿搭", "穿搭"),
    # 人像/自拍 (8)
    ("#人像摄影", "人像"), ("#自拍", "人像"), ("#原相机", "人像"),
    ("#胶片人像", "人像"), ("#光影人像", "人像"), ("#氛围感", "人像"),
    ("#镜头感", "人像"), ("#出片", "人像"),
    # 情侣 (8)
    ("#情侣日常", "情侣"), ("#恋爱脑", "情侣"), ("#双向奔赴", "情侣"),
    ("#情侣拍照", "情侣"), ("#恋爱纪念", "情侣"), ("#甜甜的恋爱", "情侣"),
    ("#异地恋", "情侣"), ("#官宣", "情侣"),
    # 日常 (10)
    ("#日常碎片", "日常"), ("#生活记录", "日常"), ("#日常plog", "日常"),
    ("#我的日常", "日常"), ("#生活碎片", "日常"), ("#记录生活", "日常"),
    ("#治愈日常", "日常"), ("#打工人日常", "日常"), ("#独居生活", "日常"),
    ("#热爱生活", "日常"),
    # 情绪/孤独 (10)
    ("#emo", "情绪"), ("#情绪价值", "情绪"), ("#人间清醒", "情绪"),
    ("#自愈", "情绪"), ("#允许一切发生", "情绪"), ("#反内耗", "情绪"),
    ("#孤独等级", "情绪"), ("#享受孤独", "情绪"), ("#情绪片", "情绪"),
    ("#深夜emo", "情绪"),
    # 爱情 (6)
    ("#爱情观", "爱情"), ("#遗憾", "爱情"), ("#前任", "爱情"),
    ("#心动", "爱情"), ("#暗恋", "爱情"), ("#爱情语录", "爱情"),
    # 电影感/胶片 (12)
    ("#电影感", "电影感"), ("#电影感调色", "电影感"), ("#文艺片", "电影感"),
    ("#氛围感大片", "电影感"), ("#每一帧都是热爱", "电影感"),
    ("#胶片", "胶片"), ("#胶片摄影", "胶片"), ("#胶片感", "胶片"),
    ("#ccd相机", "胶片"), ("#复古滤镜", "胶片"), ("#颗粒感", "胶片"),
    ("#拍立得", "胶片"),
]


def _build_hashtags() -> list[dict]:
    out: list[dict] = []
    platform_cycle = ["douyin", "xiaohongshu", "instagram", "tiktok"]
    for idx, (tag, category) in enumerate(_HASHTAG_RAW):
        rng = random.Random(f"tag-{tag}")
        # 每个标签落在 1-2 个平台
        picks = [platform_cycle[idx % 4]]
        if rng.random() > 0.45:
            picks.append(platform_cycle[(idx + 2) % 4])
        out.append({
            "tag": tag,
            "category": category,
            "platform": picks[0],
            "platforms": list(dict.fromkeys(picks)),
            "base_heat": round(rng.uniform(35, 95), 1),
            "growth_rate": round(rng.uniform(-20, 150), 1),
        })
    return out


MOCK_HASHTAGS: list[dict] = _build_hashtags()

# ==================== Snapshots 生成 (>= 500) ====================


def generate_snapshots(days: int = 4) -> list[dict]:
    """为每个 expression/music trend 生成历史快照，支撑 growth rate 计算。

    160 expressions × 4 + 80 music × 4 ≈ 960 snapshots (>= 500)。
    热度曲线：按 growth 方向叠加噪声，形成可计算趋势的时间序列。
    """
    snapshots: list[dict] = []
    now = datetime.utcnow()

    def _series(base_heat: float, growth: float, seed: str) -> list[float]:
        rng = random.Random(seed)
        # 从 base 反推前几天的热度：增长为正 → 过去更低
        series = []
        heat = base_heat
        for _ in range(days):
            drift = heat * (growth / 100.0) * rng.uniform(0.4, 0.9)
            prev = max(1.0, heat - drift + rng.uniform(-2, 2))
            series.append(prev)
            heat = prev
        return list(reversed(series))  # 时间正序

    for expr in MOCK_EXPRESSIONS:
        for platform in expr["platforms"]:
            series = _series(expr["base_heat"], expr["growth_rate"],
                             f"snap-{expr['id']}-{platform}")
            for day, heat in enumerate(series):
                snapshots.append({
                    "trend_key": f"{expr['id']}|{platform}",
                    "platform": platform,
                    "type": "EXPRESSION",
                    "timestamp": now - timedelta(days=days - day),
                    "heat_score": round(heat, 1),
                    "usage_count": int(heat * 100 + random.Random(
                        f"u-{expr['id']}-{day}").randint(0, 5000)),
                })

    for music in MOCK_MUSIC:
        for platform in music["platforms"]:
            if platform == "spotify":
                continue  # spotify 属于 music provider，不参与社交平台快照
            series = _series(music["base_heat"], music["growth_rate"],
                             f"snap-{music['id']}-{platform}")
            for day, heat in enumerate(series):
                snapshots.append({
                    "trend_key": f"{music['id']}|{platform}",
                    "platform": platform,
                    "type": "MUSIC",
                    "timestamp": now - timedelta(days=days - day),
                    "heat_score": round(heat, 1),
                    "usage_count": int(heat * 100),
                })

    return snapshots


MOCK_SNAPSHOTS: list[dict] = generate_snapshots()


def dataset_stats() -> dict:
    return {
        "expressions": len(MOCK_EXPRESSIONS),
        "music": len(MOCK_MUSIC),
        "hashtags": len(MOCK_HASHTAGS),
        "snapshots": len(MOCK_SNAPSHOTS),
        "themes": sorted({e["theme"] for e in MOCK_EXPRESSIONS}),
    }
