#!/usr/bin/env python3
"""역할로만 적혀 있던 회화 조연에게 이름(사용자 지시 12-25, NOTICES). 표 names.json = {편id: {화자: {ko, mn, role, voice}}}
대사·장면 글은 그대로 두고 speakers 이름표만 바꾼다.  python3 data/names/apply_names.py"""
import glob, json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
# 편 화자 한글이름 몽골어 목소리(성별_나이: y 젊은 · m 중년 · o 노년). 외국인은 mn 칸이 로마자
T = '''r1_culture_a1 C 노르지마 Норжмаа woman_o
r1_culture_a2 B 알탄체체그 Алтанцэцэг woman_m
r1_culture_a4 B 오윤치메그 Оюунчимэг woman_m
tv_04 B 체체게 Цэцгээ woman_m
tv_06 C 도르지 Дорж man_m
tv_08 C 둘마 Дулмаа woman_o
r1_love_a8 C 둘마 Дулмаа woman_o
r2_love_b4 C 둘마 Дулмаа woman_o
r2_love_b6 C 도르지 Дорж man_m
l2_talk_10 C 오윤 Оюун woman_m
r2_love_b5 C 뭉흐자르갈 Мөнхжаргал man_m
r2_love_c3 C 게렐마 Гэрэлмаа woman_m
r3_love_b3 C 게렐마 Гэрэлмаа woman_m
r3_culture_b3 C 체벨마 Цэвэлмаа woman_o
r2_travel_b4 C 델게르마 Дэлгэрмаа woman_m
r1_friends_b2 C 에르데네 Эрдэнэ man_m
r1_life_a1 B 나랑체체그 Наранцэцэг woman_m
r1_life_a2 B 간바타르 Ганбаатар man_m
r1_life_a3 B 볼로르마 Болормаа woman_y
r1_life_a4 B 푸레브 Пүрэв man_m
r1_life_a5 B 체렌돌고르 Цэрэндолгор woman_o
r1_life_a6 B 엥흐토야 Энхтуяа woman_m
r1_life_b1 B 간조리그 Ганзориг man_m
r1_life_b2 B 뭉흐바야르 Мөнхбаяр man_m
r1_life_b2 C 다리수렌 Дарьсүрэн woman_o
r1_life_b3 B 빌군 Билгүүн man_y
r1_life_b3 C 한드 Ханд woman_o
r1_life_c4 B 빌군 Билгүүн man_y
r1_life_b4 B 다와 Даваа man_m
r1_life_b5 B 남스라이 Намсрай man_m
r1_life_c1 B 남스라이 Намсрай man_m
r1_life_b6 B 바야르마 Баярмаа woman_m
r1_life_b6 C 간투무르 Гантөмөр man_m
r1_life_c2 B 오트곤바야르 Отгонбаяр man_y
r1_life_c3 B 바야르사이항 Баярсайхан man_m
r1_life_c5 B 우양가 Уянга woman_y
r1_life_c6 B 텔멘 Тэлмэн man_y
r1_life_c6 C 솔롱고 Солонго woman_y
r1_love_a4 C 바야르 Баяр man_m
r1_love_a7 C 린다 Linda woman_m
r1_survival_a1 B 난딘 Нандин woman_y
r1_survival_a2 B 오치르 Очир man_m
r1_survival_a3 B 운드라흐 Ундрах woman_m
r1_survival_a4 B 잠스란 Жамсран man_m
r1_survival_a4 C 남질마 Намжилмаа woman_o
r1_survival_a5 B 아리우나 Ариунаа woman_y
r1_survival_a6 B 오르길 Оргил man_y
r1_travel_a2 B 돌고르 Долгор woman_m
r1_travel_a6 B 마랄 Марал woman_y
r1_travel_b1 C 데이비드 David man_m
r1_travel_b3 C 간수흐 Гансүх man_m
r1_travel_b5 B 나랑토야 Нарантуяа woman_m
r1_travel_c3 B 운다르마 Ундармаа woman_m
r2_travel_b3 B 운다르마 Ундармаа woman_m
l2_talk_26 B 졸자야 Золзаяа woman_y
l2_talk_27 B 체체그마 Цэцэгмаа woman_m
l2_talk_29 B 투굴두르 Төгөлдөр man_y
r2_life_b1 B 바트사이항 Батсайхан man_m
r2_life_b2 B 바트수흐 Батсүх man_m
r2_life_b3 B 알탄토야 Алтантуяа woman_m
r2_life_b4 B 이데르 Идэр man_y
r2_life_b5 B 바산 Баасан man_m
r2_life_b6 B 뭉흐체체그 Мөнхцэцэг woman_m
r2_travel_b1 C 산치르 Санчир boy
r2_travel_b2 C 간바야르 Ганбаяр man_m
r2_travel_b5 B 엥흐마 Энхмаа woman_m
r2_work_b1 B 촐몽 Цолмон woman_m
r2_work_b1 C 앙흐바야르 Анхбаяр man_y
r2_work_b2 B 간볼드 Ганболд man_m
r2_work_b3 B 나문 Намуун woman_y
r2_work_b4 B 오윤빌레그 Оюунбилэг woman_m
r2_work_b5 B 토야 Туяа woman_m
r2_work_b6 B 뭉흐에르덴 Мөнх-Эрдэнэ man_m
r2_work_b6 C 훌란 Хулан woman_y
r3_life_b1 B 냠도르지 Нямдорж man_m
r3_life_b2 B 뭉흐토야 Мөнхтуяа woman_m
r3_life_b3 B 초그트 Цогт man_m
r3_life_b3 C 소드빌레그 Содбилэг man_y
r3_life_b4 B 에르덴체체그 Эрдэнэцэцэг woman_m
r3_life_b4 C 장치브 Жанчив man_m
r3_travel_b1 C 투무르바타르 Төмөрбаатар man_m
r3_travel_b2 C 수흐바트 Сүхбат man_m
r3_travel_b3 C 세릭 Серик man_o
r3_work_b1 B 침게 Чимгээ woman_m
r3_work_b2 B 바트오치르 Бат-Очир man_m
r3_work_b3 B 우누볼드 Өнөболд man_y
r3_work_b3 C 나랑게렐 Нарангэрэл woman_m'''
KN = {'{name}', 'Сараа', 'Тэмүүлэн', 'Номин', 'Бат', 'Тулга', 'Анужин', 'Болд'}
p = pathlib.Path(__file__).with_name('names.json')
old = json.loads(p.read_text()) if p.exists() else {}
want = {}
for l in T.splitlines():
    e, k, ko, mn, v = l.split(); want.setdefault(e, {})[k] = (ko, mn, v)
out, n = {}, 0
for f in sorted(glob.glob(str(R / 'app/assets/data/dialogues/R*/*/*.json'))) + sorted(glob.glob(str(R / 'data/newdlg/TV/tv_*.json'))):
    raw = open(f, encoding='utf-8').read(); d = json.loads(raw); w = want.get(d['id'], {}); ch = False
    for k, sp in d['speakers'].items():
        if k in w:
            ko, mn, v = w[k]; prev = old.get(d['id'], {}).get(k, {}).get('role')
            out.setdefault(d['id'], {})[k] = dict(ko=ko, mn=mn, role=prev or sp, voice=v)
            if sp != ko:
                a, b = json.dumps(sp, ensure_ascii=False), json.dumps(ko, ensure_ascii=False)
                i = raw.index('"speakers"'); j = raw.index('}', raw.index('"%s"' % max(d['speakers']), i))
                # {name} 의 닫는 괄호를 피해 마지막 화자 뒤에서 자른다
                j = raw.index('}', j); seg = raw[i:j]; assert seg.count(a) == 1, (f, seg)
                raw = raw[:i] + seg.replace(a, b) + raw[j:]; ch = True
        elif sp not in KN: print('이름 없음', d['id'], k, sp)
    if ch: json.loads(raw); open(f, 'w', encoding='utf-8').write(raw); n += 1
miss = set(want) - set(out)
print('편', len(out), '이름표', sum(map(len, out.values())), '바꾼 파일', n, '못 찾음', miss)
p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
