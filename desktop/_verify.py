# -*- coding: utf-8 -*-
"""校验：DATA 中的音频 id 全部有对应 mp3，且 mp3 为有效 MPEG 帧"""
import json, os, re

D = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(D, 'app')
h = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
m = re.search(r'const DATA = (\{.*?\});\n', h, re.S)
data = json.loads(m.group(1))

ids = set()
def collect(o):
    if isinstance(o, dict):
        if o.get('a'):
            ids.add(o['a'])
        for v in o.values():
            collect(v)
    elif isinstance(o, list):
        for v in o: collect(v)
collect(data)

missing = []
bad = []
for i in sorted(ids):
    p = os.path.join(APP, 'audio', i + '.mp3')
    if not os.path.exists(p):
        missing.append(i); continue
    head = open(p, 'rb').read(4)
    if not (head[0] == 0xFF and (head[1] & 0xE0) == 0xE0):
        bad.append((i, head.hex()))

print('被引用音频数:', len(ids))
print('缺失:', len(missing), missing[:5])
print('帧头异常:', len(bad), bad[:3])
print('平均体积:', round(sum(os.path.getsize(os.path.join(APP,'audio',i+'.mp3')) for i in ids if os.path.exists(os.path.join(APP,'audio',i+'.mp3')))/max(1,len(ids))))
print('条目统计: 声母%d 韵母组%d 声调%d 入声%d 词汇%d 会话%d' % (
    len(data['initials']), len(data['finalGroups']), len(data['tones']),
    len(data['rusheng']), len(data['words']), len(data['dialogues'])))
ok = not missing and not bad
print('RESULT', 'PASS' if ok else 'FAIL')
