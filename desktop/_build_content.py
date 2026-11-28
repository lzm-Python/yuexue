# -*- coding: utf-8 -*-
"""生成粤语语音（zh-HK）并注入数据到 index.html"""
import asyncio, hashlib, json, os, re, sys

D = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(D, 'app')
AUDIO = os.path.join(APP, 'audio')
os.makedirs(AUDIO, exist_ok=True)

VOICE = 'zh-HK-HiuGaaiNeural'  # 粤学软件内置粤语发音（保持原样，不改）
RATE = '-10%'

def aid(text):
    return hashlib.md5(text.encode('utf-8')).hexdigest()[:10]

# ---------------- 声母 ----------------
INITIALS = [
    ('b', '巴', 'baa1', '巴'), ('p', '怕', 'paa3', '怕'), ('m', '妈', 'maa1', '妈妈'),
    ('f', '花', 'faa1', '花'), ('d', '打', 'daa2', '打'), ('t', '他', 'taa1', '他'),
    ('n', '拿', 'naa4', '拿'), ('l', '啦', 'laa1', '语气词'), ('g', '家', 'gaa1', '家'),
    ('k', '卡', 'kaa1', '卡'), ('ng', '牙', 'ngaa4', '牙'), ('h', '哈', 'haa1', '笑'),
    ('gw', '瓜', 'gwaa1', '瓜'), ('kw', '夸', 'kwaa1', '夸'), ('w', '蛙', 'waa1', '蛙'),
    ('z', '渣', 'zaa1', '渣'), ('c', '叉', 'caa1', '叉'), ('s', '沙', 'saa1', '沙'),
    ('j', '也', 'jaa5', '也'),
]

# ---------------- 韵母 ----------------
FINAL_GROUPS = [
    ('aa 组（长 a）', [
        ('aa', '沙', 'saa1'), ('aai', '晒', 'saai3'), ('aau', '考', 'haau2'),
        ('aam', '三', 'saam1'), ('aan', '山', 'saan1'), ('aang', '生', 'saang1'),
        ('aap', '甲', 'gaap3'), ('aat', '八', 'baat3'), ('aak', '白', 'baak6'),
    ]),
    ('a 组（短 a）', [
        ('ai', '街', 'gaai1'), ('au', '九', 'gau2'), ('am', '心', 'sam1'),
        ('an', '新', 'san1'), ('ang', '生', 'sang1'), ('ap', '湿', 'sap1'),
        ('at', '一', 'jat1'), ('ak', '得', 'dak1'),
    ]),
    ('e 组', [
        ('e', '车', 'ce1'), ('ei', '你', 'nei5'), ('eng', '听', 'teng1'),
        ('ek', '石', 'sek6'), ('eu', '掉', 'deu6'),
    ]),
    ('i 组', [
        ('i', '诗', 'si1'), ('iu', '烧', 'siu1'), ('im', '尖', 'zim1'),
        ('in', '先', 'sin1'), ('ing', '星', 'sing1'), ('ip', '叶', 'jip6'),
        ('it', '必', 'bit1'), ('ik', '识', 'sik1'),
    ]),
    ('o 组', [
        ('o', '哥', 'go1'), ('oi', '开', 'hoi1'), ('ou', '好', 'hou2'),
        ('on', '干', 'gon1'), ('ong', '帮', 'bong1'), ('ot', '喝', 'hot3'), ('ok', '学', 'hok6'),
    ]),
    ('u 组', [
        ('u', '夫', 'fu1'), ('ui', '灰', 'fui1'), ('un', '欢', 'fun1'),
        ('ung', '风', 'fung1'), ('ut', '阔', 'fut3'), ('uk', '屋', 'uk1'),
    ]),
    ('eo / oe / yu 组', [
        ('eo', '', ''), ('eon', '春', 'ceon1'), ('eot', '出', 'ceot1'),
        ('eoi', '去', 'heoi3'), ('oe', '靴', 'hoe1'), ('oeng', '想', 'soeng2'),
        ('oek', '脚', 'goek3'), ('yu', '书', 'syu1'), ('yun', '孙', 'syun1'), ('yut', '雪', 'syut3'),
    ]),
    ('鼻音韵', [
        ('m', '唔', 'm4'), ('ng', '五', 'ng5'),
    ]),
]

# ---------------- 声调 ----------------
TONES = [
    (1, '诗', 'si1', '高平 55', '阴平', 100, 8),
    (2, '史', 'si2', '高升 35', '阴上', 62, 12),
    (3, '试', 'si3', '中平 33', '阴去', 100, 45),
    (4, '时', 'si4', '低降 21', '阳平', 100, 82),
    (5, '市', 'si5', '低升 13', '阳上', 68, 86),
    (6, '事', 'si6', '低平 22', '阳去', 100, 70),
]
RUSHENG = [
    ('一', 'jat1', '入声 -t', '阴入'),
    ('八', 'baat3', '入声 -t', '中入'),
    ('六', 'luk6', '入声 -k', '阳入'),
    ('十', 'sap6', '入声 -p', '阳入'),
    ('白', 'baak6', '入声 -k', '阳入'),
    ('学', 'hok6', '入声 -k', '阳入'),
]

# ---------------- 词汇 ----------------
WORDS = [
    ('你好', 'nei5 hou2', '你好', '问候'),
    ('早晨', 'zou2 san4', '早上好', '问候'),
    ('多谢', 'do1 ze6', '谢谢', '问候'),
    ('唔使客气', 'm4 sai2 haak3 hei3', '不用客气', '问候'),
    ('对唔住', 'deoi3 m4 zyu6', '对不起', '问候'),
    ('再见', 'zoi3 gin3', '再见', '问候'),
    ('食咗饭未', 'sik6 zo2 faan6 mei6', '吃饭了没', '问候'),
    ('得闲', 'dak1 haan4', '有空', '问候'),

    ('饮茶', 'jam2 caa4', '喝早茶', '饮食'),
    ('虾饺', 'haa1 gaau2', '虾饺', '饮食'),
    ('烧卖', 'siu1 maai2', '烧卖', '饮食'),
    ('叉烧包', 'caa1 siu1 baau1', '叉烧包', '饮食'),
    ('奶茶', 'naai5 caa4', '奶茶', '饮食'),
    ('菠萝油', 'bo1 lo4 jau4', '菠萝油', '饮食'),
    ('云吞面', 'wan4 tan1 min6', '馄饨面', '饮食'),
    ('白粥', 'baak6 zuk1', '白粥', '饮食'),
    ('埋单', 'maai4 daan1', '结账', '饮食'),
    ('好味', 'hou2 mei6', '好吃', '饮食'),
    ('冻柠茶', 'dung3 ning2 caa4', '冰柠檬茶', '饮食'),
    ('蛋挞', 'daan6 taat1', '蛋挞', '饮食'),

    ('一', 'jat1', '一', '数字'),
    ('二', 'ji6', '二', '数字'),
    ('三', 'saam1', '三', '数字'),
    ('四', 'sei3', '四', '数字'),
    ('五', 'ng5', '五', '数字'),
    ('六', 'luk6', '六', '数字'),
    ('七', 'cat1', '七', '数字'),
    ('八', 'baat3', '八', '数字'),
    ('九', 'gau2', '九', '数字'),
    ('十', 'sap6', '十', '数字'),

    ('今日', 'gam1 jat6', '今天', '时间'),
    ('听日', 'ting1 jat6', '明天', '时间'),
    ('琴日', 'kam4 jat6', '昨天', '时间'),
    ('而家', 'ji4 gaa1', '现在', '时间'),
    ('朝早', 'ziu1 zou2', '早上', '时间'),
    ('晏昼', 'aan3 zau3', '中午', '时间'),
    ('夜晚', 'je6 maan5', '晚上', '时间'),
    ('几点', 'gei2 dim2', '几点', '时间'),

    ('地铁', 'dei6 tit3', '地铁', '交通'),
    ('巴士', 'baa1 si2', '公交车', '交通'),
    ('的士', 'dik1 si2', '出租车', '交通'),
    ('火车', 'fo2 ce1', '火车', '交通'),
    ('落车', 'lok6 ce1', '下车', '交通'),
    ('上车', 'soeng5 ce1', '上车', '交通'),
    ('边度', 'bin1 dou6', '哪里', '交通'),
    ('点去', 'dim2 heoi3', '怎么去', '交通'),

    ('阿妈', 'aa3 maa1', '妈妈', '家庭'),
    ('阿爸', 'aa3 baa1', '爸爸', '家庭'),
    ('阿婆', 'aa3 po4', '外婆／奶奶', '家庭'),
    ('阿公', 'aa3 gung1', '外公／爷爷', '家庭'),
    ('细佬', 'sai3 lou2', '弟弟', '家庭'),
    ('家姐', 'gaa1 ze1', '姐姐', '家庭'),
    ('老公', 'lou5 gung1', '丈夫', '家庭'),
    ('老婆', 'lou5 po4', '妻子', '家庭'),

    ('几多钱', 'gei2 do1 cin2', '多少钱', '购物'),
    ('平啲', 'peng4 di1', '便宜点', '购物'),
    ('贵', 'gwai3', '贵', '购物'),
    ('买', 'maai5', '买', '购物'),
    ('卖', 'maai6', '卖', '购物'),
    ('有冇', 'jau5 mou5', '有没有', '购物'),
    ('我要', 'ngo5 jiu3', '我要', '购物'),

    ('头痛', 'tau4 tung3', '头痛', '身体'),
    ('肚痛', 'tou5 tung3', '肚子痛', '身体'),
    ('发烧', 'faat3 siu1', '发烧', '身体'),
    ('咳', 'kat1', '咳嗽', '身体'),
    ('医院', 'ji1 jyun2', '医院', '身体'),
    ('医生', 'ji1 sang1', '医生', '身体'),
    ('唔舒服', 'm4 syu1 fuk6', '不舒服', '身体'),
]

# ---------------- 会话 ----------------
DIALOGUES = [
    ('饮茶', [
        ('A', '几位？', 'gei2 wai2', '几位？'),
        ('B', '两位，唔该。', 'loeng5 wai2, m4 goi1', '两位，谢谢。'),
        ('A', '饮咩茶？', 'jam2 me1 caa4', '喝什么茶？'),
        ('B', '普洱啦。', 'pou2 nei2 laa1', '普洱吧。'),
        ('A', '要唔要虾饺？', 'jiu3 m4 jiu3 haa1 gaau2', '要不要虾饺？'),
        ('B', '要一笼，唔该埋单先。', 'jiu3 jat1 lung4, m4 goi1 maai4 daan1 sin1', '要一笼，请先结账。'),
    ]),
    ('问路', [
        ('A', '唔该，地铁站点去？', 'm4 goi1, dei6 tit3 zaam6 dim2 heoi3', '请问，地铁站怎么走？'),
        ('B', '直行，转左就系。', 'zik6 haang4, zyun3 zo2 zau6 hai6', '直走，左转就是。'),
        ('A', '远唔远？', 'jyun5 m4 jyun5', '远不远？'),
        ('B', '行五分钟就到。', 'haang4 ng5 fan1 zung1 zau6 dou3', '走五分钟就到。'),
    ]),
    ('搭地铁', [
        ('A', '呢班车去唔去尖沙咀？', 'ni1 baan1 ce1 heoi3 m4 heoi3 zim1 saa1 zeoi2', '这班车去不去尖沙咀？'),
        ('B', '去，三个站。', 'heoi3, saam1 go3 zaam6', '去，三个站。'),
        ('A', '唔该借借。', 'm4 goi1 ze3 ze3', '麻烦让一让。'),
    ]),
    ('买嘢', [
        ('A', '呢个几多钱？', 'ni1 go3 gei2 do1 cin2', '这个多少钱？'),
        ('B', '八十蚊。', 'baat3 sap6 man1', '八十块。'),
        ('A', '平啲得唔得？', 'peng4 di1 dak1 m4 dak1', '便宜点行不行？'),
        ('B', '七十五，最平喇。', 'cat1 sap6 ng5, zeoi3 peng4 laa3', '七十五，最便宜了。'),
    ]),
    ('睇医生', [
        ('A', '你边度唔舒服？', 'nei5 bin1 dou6 m4 syu1 fuk6', '你哪里不舒服？'),
        ('B', '我头痛，仲有啲发烧。', 'ngo5 tau4 tung4, zung6 jau5 di1 faat3 siu1', '我头痛，还有点发烧。'),
        ('A', '食咗药未？', 'sik6 zo2 joek6 mei6', '吃了药没？'),
        ('B', '未食。', 'mei6 sik6', '没吃。'),
    ]),
]

# ---------------- 组装数据 ----------------
initials = []
for s, ex, jp, zh in INITIALS:
    initials.append({'s': s, 'ex': ex, 'jp': jp, 'zh': zh, 'a': aid(ex), 't': ex})

final_groups = []
for title, items in FINAL_GROUPS:
    g = []
    for it in items:
        s, ex, jp = it
        g.append({'s': s, 'ex': ex, 'jp': jp, 'a': aid(ex) if ex else '', 't': ex})
    final_groups.append({'title': title, 'items': g})

tones = []
for n, ex, jp, v, d, w, y in TONES:
    tones.append({'n': n, 'ex': ex, 'jp': jp, 'v': v, 'd': d, 'w': w, 'y': y, 'a': aid(ex), 't': ex})

rusheng = []
for ch, jp, tail, note in RUSHENG:
    rusheng.append({'s': tail, 'ex': ch, 'jp': jp, 'zh': note, 'a': aid(ch), 't': ch})

words = []
for w, jp, zh, cat in WORDS:
    words.append({'w': w, 'jp': jp, 'zh': zh, 'cat': cat, 'a': aid(w), 't': w})

dialogues = []
for title, lines in DIALOGUES:
    d = {'t': title, 'lines': []}
    for sp, c, jp, zh in lines:
        d['lines'].append({'sp': sp, 'c': c, 'jp': jp, 'zh': zh, 'a': aid(c), 't': c})
    dialogues.append(d)

data = {
    'initials': initials,
    'finalGroups': final_groups,
    'tones': tones,
    'rusheng': rusheng,
    'words': words,
    'wordCats': sorted(set(w[3] for w in WORDS)),
    'dialogues': dialogues,
}

# 收集全部待合成文本
texts = {}
for x in initials + words + tones + rusheng:
    if x.get('t'):
        texts[aid(x['t'])] = x['t']
for g in final_groups:
    for x in g['items']:
        if x.get('t'):
            texts[aid(x['t'])] = x['t']
for d in dialogues:
    for l in d['lines']:
        texts[aid(l['t'])] = l['t']

print('待合成语音条数:', len(texts))


async def synth():
    import edge_tts
    sem = asyncio.Semaphore(5)
    done = [0]
    fail = []

    async def one(hid, text):
        out = os.path.join(AUDIO, hid + '.mp3')
        if os.path.exists(out) and os.path.getsize(out) > 200:
            done[0] += 1
            return
        async with sem:
            try:
                c = edge_tts.Communicate(text, VOICE, rate=RATE)
                await c.save(out)
                done[0] += 1
                if done[0] % 20 == 0:
                    print('  已合成', done[0], '/', len(texts))
            except Exception as e:
                fail.append((text, str(e)))

    await asyncio.gather(*[one(h, t) for h, t in texts.items()])
    return fail


fail = asyncio.run(synth())
print('合成完成，失败:', len(fail))
for t, e in fail[:5]:
    print('  FAIL', t, e)

# 注入数据
hp = os.path.join(APP, 'index.html')
h = open(hp, encoding='utf-8').read()
js = json.dumps(data, ensure_ascii=False)
h, n = re.subn(r'const DATA = [^;]*;', 'const DATA = ' + js + ';', h, count=1)
open(hp, 'w', encoding='utf-8').write(h)
print('注入 DATA:', n, '长度', len(js), '字节')
print('音频文件数:', len([f for f in os.listdir(AUDIO) if f.endswith('.mp3')]))
