import pygame
import random
import math
import json
import os
import sys

# ============================================================
# CAREER PRO - 축구 선수 커리어 시뮬레이터
# Python 3 + Pygame | 외부 이미지/에셋 없이 실행
# ============================================================

pygame.init()
pygame.display.set_caption("CAREER PRO REMASTERED | Football Player Career")
W, H = 1440, 900
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
FPS = 60

# ---------- Fonts ----------
FONT_NAMES = ["malgungothic", "Malgun Gothic", "AppleGothic",
              "NanumGothic", "Noto Sans CJK KR", "gulim", "arial"]
def font(size, bold=False):
    for name in FONT_NAMES:
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)

F = {
    "logo": font(34, True), "hero": font(42, True), "h1": font(27, True),
    "h2": font(20, True), "body": font(17), "small": font(14),
    "tiny": font(12), "number": font(31, True), "huge": font(62, True)
}

# ---------- Theme ----------
BG = (9, 15, 20)
BG2 = (13, 23, 29)
PANEL = (18, 31, 38)
PANEL2 = (23, 40, 47)
PANEL3 = (29, 51, 57)
BORDER = (43, 67, 72)
WHITE = (239, 246, 242)
MUTED = (137, 159, 160)
GREEN = (178, 244, 105)
GREEN2 = (104, 190, 89)
GOLD = (255, 207, 104)
RED = (255, 112, 111)
BLUE = (104, 180, 255)
CYAN = (100, 225, 211)
DARK = (5, 10, 14)

TEAM_NAMES = [
    "인천 유나이티드", "서울 레드폭스", "부산 웨이브", "대전 스톰",
    "수원 블루윙즈", "대구 아이언", "광주 라이온즈",
    "울산 로열", "전북 그린스", "포항 타이탄"
]
TEAM_COLORS = [
    (55, 157, 219), (219, 69, 72), (65, 181, 188), (145, 150, 166),
    (69, 112, 211), (66, 174, 104), (223, 158, 67),
    (117, 105, 205), (84, 171, 92), (196, 105, 77)
]
TEAM_POWER = [64, 69, 66, 62, 73, 65, 61, 78, 75, 71]
POSITIONS = ["ST", "LW", "RW", "CAM", "CM", "CDM", "CB", "LB", "RB", "GK"]
POSITION_KR = {
    "ST": "스트라이커", "LW": "왼쪽 윙어", "RW": "오른쪽 윙어",
    "CAM": "공격형 미드필더", "CM": "중앙 미드필더",
    "CDM": "수비형 미드필더", "CB": "센터백",
    "LB": "왼쪽 풀백", "RB": "오른쪽 풀백", "GK": "골키퍼"
}
TRAINING = {
    "shoot": ("슈팅 훈련", "결정력", "정확한 마무리와 슈팅 감각을 향상시킵니다.", 3),
    "pass": ("패스 훈련", "패스", "짧은 패스와 전개 능력을 향상시킵니다.", 3),
    "def": ("수비 훈련", "수비력", "대인 방어와 위치 선정 능력을 향상시킵니다.", 3),
    "stamina": ("체력 훈련", "체력", "경기 후반까지 움직일 수 있는 체력을 기릅니다.", 3)
}
SAVE_FILE = "career_pro_save.json"

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def lerp(a, b, t):
    return a + (b-a)*t

def draw_text(surf, text, x, y, f, color=WHITE, anchor="topleft"):
    img = f.render(str(text), True, color)
    r = img.get_rect()
    setattr(r, anchor, (int(x), int(y)))
    surf.blit(img, r)
    return r

def rounded(surf, rect, color, radius=14, border=None, width=1):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surf, border, rect, width, border_radius=radius)

def gradient(surf, rect, top, bottom, radius=18):
    x, y, w, h = rect
    layer = pygame.Surface((w, h), pygame.SRCALPHA)
    for yy in range(h):
        t = yy / max(1, h-1)
        c = tuple(int(lerp(top[i], bottom[i], t)) for i in range(3))
        pygame.draw.line(layer, c, (0, yy), (w, yy))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255,255,255,255), (0,0,w,h), border_radius=radius)
    layer.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    surf.blit(layer, (x,y))

def panel(surf, rect, fill=PANEL, radius=18, border=BORDER):
    rounded(surf, rect, fill, radius, border)

def pill(surf, text, x, y, color=GREEN, bg=(37,58,49), f=None):
    f = f or F["small"]
    img = f.render(text, True, color)
    r = pygame.Rect(x, y, img.get_width()+22, img.get_height()+12)
    rounded(surf, r, bg, 10)
    surf.blit(img, (r.x+11, r.y+6))
    return r

def bar(surf, x, y, w, h, value, maximum=100, color=GREEN, back=(38,54,59)):
    rounded(surf, (x,y,w,h), back, h//2)
    fw = int(w * clamp(value/maximum, 0, 1))
    if fw > 0:
        rounded(surf, (x,y,max(h,fw),h), color, h//2)

def button(surf, rect, label, mouse, primary=False, disabled=False, small=False):
    r = pygame.Rect(rect)
    hot = r.collidepoint(mouse) and not disabled
    if disabled:
        bg, fg = (38,48,52), MUTED
    elif primary:
        bg, fg = ((205,255,145) if hot else GREEN), (12,25,18)
    else:
        bg, fg = ((42,66,69) if hot else PANEL2), WHITE
    rounded(surf, r, bg, 12, None if primary else BORDER)
    draw_text(surf, label, r.centerx, r.centery, F["small"] if small else F["body"], fg, "center")
    return r

def team_badge(surf, idx, x, y, size=42):
    col = TEAM_COLORS[idx]
    pygame.draw.circle(surf, col, (x+size//2,y+size//2), size//2)
    pygame.draw.circle(surf, (245,248,244), (x+size//2,y+size//2), size//2, 2)
    draw_text(surf, TEAM_NAMES[idx][0], x+size//2, y+size//2, font(max(13,size//2),True), WHITE, "center")

def team_record():
    out = []
    for i, name in enumerate(TEAM_NAMES):
        out.append({"name":name, "power":TEAM_POWER[i], "played":0, "w":0,
                    "d":0, "l":0, "gf":0, "ga":0, "pts":0})
    return out

class Career:
    def __init__(self):
        self.new("무빈", "ST", 0, 178, "오른발")

    def new(self, name, pos, team, height=178, foot="오른발"):
        self.name = name.strip() or "PLAYER"
        self.position = pos
        self.team = team
        self.height = int(height)
        self.foot = foot
        self.age = 17
        self.season = 1
        self.day = 1
        self.action_count = 0
        self.train_count = 0
        self.rested = False
        self.fatigue = 8
        self.morale = 82
        self.stamina = 85
        self.level = 1
        self.xp = 0
        self.money = 500
        self.stats = {"결정력":62, "패스":60, "수비력":48, "스피드":66, "체력":65}
        if pos in ("CB","LB","RB","CDM"):
            self.stats["수비력"] += 9
        if pos == "GK":
            self.stats["수비력"] += 12
            self.stats["결정력"] -= 10
        if pos in ("LW","RW","ST"):
            self.stats["스피드"] += 5
        self.matches = 0
        self.goals = 0
        self.assists = 0
        self.rating_total = 0.0
        self.best_rating = 0.0
        self.injured_days = 0
        self.last_match = None
        self.log = ["프로 커리어에 오신 것을 환영합니다.", "오늘부터 당신의 축구 인생이 시작됩니다."]
        self.table = team_record()
        self.fixtures = self.make_fixtures()
        self.fixture_index = 0
        self.screen = "dashboard"
        self.toast = ""
        self.toast_time = 0
        self.match_data = None
        self.match_tick = 0
        self.match_events = []
        self.match_finished = False
        self.season_finished = False

    def make_fixtures(self):
        # Round robin: player team plays each other team once.
        opponents = [i for i in range(10) if i != self.team]
        random.shuffle(opponents)
        return opponents

    @property
    def overall(self):
        vals = list(self.stats.values())
        return round(sum(vals)/len(vals))

    @property
    def xp_needed(self):
        return 100 + (self.level-1)*35

    @property
    def played(self):
        return self.table[self.team]["played"]

    @property
    def points(self):
        return self.table[self.team]["pts"]

    @property
    def goal_difference(self):
        t = self.table[self.team]
        return t["gf"] - t["ga"]

    def say(self, msg):
        self.log.insert(0, msg)
        self.log = self.log[:8]
        self.toast = msg
        self.toast_time = 2.5

    def spend_action(self):
        # 하루 행동 5회를 모두 사용하면 경기 준비 상태가 된다.
        # 날짜와 행동 횟수는 경기를 마친 뒤에만 다음 날로 넘어간다.
        self.action_count = min(5, self.action_count + 1)
        if self.action_count == 5:
            self.say("오늘의 준비 완료! 이제 리그 경기에 출전할 수 있습니다.")

    def train(self, key):
        if self.action_count >= 5:
            self.say("오늘의 행동 횟수를 모두 사용했습니다.")
            return
        if self.train_count >= 4:
            self.say("하루 훈련은 최대 4회까지 가능합니다.")
            return
        if self.injured_days > 0:
            self.say("부상 회복 중에는 훈련할 수 없습니다.")
            return
        name, stat, desc, gain = TRAINING[key]
        actual = gain + (1 if self.level >= 5 and random.random() < .25 else 0)
        self.stats[stat] = min(99, self.stats[stat]+actual)
        self.fatigue = min(100, self.fatigue+10)
        self.stamina = max(0, self.stamina-7)
        self.morale = min(100, self.morale+1)
        self.train_count += 1
        self.xp += 18
        self.money += 15
        self.say(f"{name} 완료! {stat} +{actual}, 경험치 +18")
        self.level_up()
        self.spend_action()

    def rest(self):
        if self.action_count >= 5:
            self.say("오늘의 행동 횟수를 모두 사용했습니다.")
            return
        if self.rested:
            self.say("하루 휴식은 한 번만 가능합니다.")
            return
        self.rested = True
        self.fatigue = max(0, self.fatigue-32)
        self.stamina = min(100, self.stamina+28)
        self.morale = min(100, self.morale+8)
        self.say("충분히 휴식했습니다. 체력과 컨디션이 회복됐습니다.")
        self.spend_action()

    def level_up(self):
        while self.xp >= self.xp_needed:
            self.xp -= self.xp_needed
            self.level += 1
            self.money += 150
            self.morale = min(100, self.morale+5)
            self.say(f"LEVEL UP! 레벨 {self.level} 달성. 보너스 150G 지급!")

    def sorted_table(self):
        return sorted(self.table, key=lambda t:(t["pts"], t["gf"]-t["ga"], t["gf"]), reverse=True)

    def start_match(self):
        if self.fixture_index >= len(self.fixtures):
            self.season_finished = True
            self.screen = "season"
            return
        if self.action_count < 5:
            self.say("경기 전 하루 행동 5회를 모두 사용해야 합니다.")
            return
        if self.injured_days > 0:
            self.say(f"부상으로 {self.injured_days}일 더 회복해야 합니다.")
            return
        if self.fatigue >= 95 or self.stamina <= 8:
            self.say("컨디션이 너무 좋지 않습니다. 휴식 후 경기에 출전하세요.")
            return
        self.screen = "match"
        self.match_tick = 0
        self.match_finished = False
        opp = self.fixtures[self.fixture_index]
        self.match_data = {"opp":opp, "minute":0, "home_goals":0, "away_goals":0,
                           "events":[], "rating":6.0, "goal":0, "assist":0,
                           "shots":0, "passes":0, "won":False}
        self.match_events = ["선수들이 경기장에 입장합니다.", "주심의 휘슬과 함께 경기가 시작됩니다."]
        self.say(f"{TEAM_NAMES[opp]}와의 리그 경기가 시작됩니다.")

    def simulate_minute(self):
        if self.match_finished or not self.match_data:
            return
        m = self.match_data
        m["minute"] += 1
        minute = m["minute"]
        # Simulate a plausible match with event text and occasional goals.
        if random.random() < .20:
            event_type = random.choices(["shot","pass","duel","quiet"], [0.23,0.34,0.25,0.18])[0]
            if event_type == "shot":
                m["shots"] += 1
                attack = self.stats["결정력"] + self.stats["스피드"]*.25
                chance = clamp((attack-50)/180 + .12, .08, .48)
                if random.random() < chance:
                    m["home_goals"] += 1
                    m["goal"] += 1
                    m["rating"] += .65
                    self.match_events.insert(0, f"{minute}'  골!!! {self.name}의 환상적인 마무리!")
                else:
                    self.match_events.insert(0, f"{minute}'  슈팅! 골키퍼가 막아냅니다.")
            elif event_type == "pass":
                m["passes"] += 1
                if random.random() < clamp(self.stats["패스"]/125, .35, .88):
                    m["rating"] += .08
                    self.match_events.insert(0, f"{minute}'  정확한 패스로 공격을 전개합니다.")
                else:
                    self.match_events.insert(0, f"{minute}'  패스가 차단됩니다.")
            elif event_type == "duel":
                if random.random() < clamp(self.stats["수비력"]/120, .25, .82):
                    m["rating"] += .10
                    self.match_events.insert(0, f"{minute}'  적극적인 압박으로 공을 되찾습니다.")
                else:
                    self.match_events.insert(0, f"{minute}'  상대의 돌파를 허용합니다.")
        # Opponent goal chance based on strength and fatigue
        opp = m["opp"]
        opp_strength = TEAM_POWER[opp]
        if random.random() < (0.010 + max(0, opp_strength-self.overall)*0.0009 + self.fatigue*.00012):
            m["away_goals"] += 1
            self.match_events.insert(0, f"{minute}'  실점! 수비 라인이 흔들렸습니다.")
        self.match_events = self.match_events[:7]
        if minute >= 90:
            self.finish_match()

    def finish_match(self):
        if self.match_finished:
            return
        self.match_finished = True
        m = self.match_data
        gf, ga = m["home_goals"], m["away_goals"]
        row = self.table[self.team]
        opp = self.table[m["opp"]]
        row["played"] += 1; opp["played"] += 1
        row["gf"] += gf; row["ga"] += ga
        opp["gf"] += ga; opp["ga"] += gf
        if gf > ga:
            row["w"] += 1; row["pts"] += 3
            opp["l"] += 1
            result = "승리"
            m["rating"] += .7
            self.money += 180
        elif gf == ga:
            row["d"] += 1; row["pts"] += 1
            opp["d"] += 1; opp["pts"] += 1
            result = "무승부"
            self.money += 90
        else:
            row["l"] += 1; opp["w"] += 1; opp["pts"] += 3
            result = "패배"
            m["rating"] -= .2
            self.money += 45
        m["rating"] = clamp(m["rating"] + (self.morale-70)*.008 - self.fatigue*.004, 4.5, 10)
        m["rating"] = round(m["rating"], 1)
        m["won"] = gf > ga
        self.matches += 1
        self.goals += m["goal"]
        self.assists += m["assist"]
        self.rating_total += m["rating"]
        self.best_rating = max(self.best_rating, m["rating"])
        self.xp += 35 + m["goal"]*20
        self.level_up()
        self.fatigue = min(100, self.fatigue+22)
        self.stamina = max(0, self.stamina-18)
        if self.fatigue > 88 and random.random() < .22:
            self.injured_days = random.randint(1,2)
            self.say("피로가 누적되어 가벼운 부상을 입었습니다.")
        self.last_match = {"opponent":TEAM_NAMES[m["opp"]], "score":f"{gf} - {ga}",
                           "result":result, "rating":m["rating"], "goals":m["goal"]}
        self.match_events.insert(0, f"경기 종료! {result} - 최종 스코어 {gf}:{ga}")
        self.fixture_index += 1
        self.screen = "result"
        self.action_count = 0
        self.train_count = 0
        self.rested = False
        self.day += 1
        self.fatigue = max(0, self.fatigue-12)
        self.stamina = min(100, self.stamina+12)
        if self.injured_days > 0:
            self.injured_days = max(0, self.injured_days-1)
        if self.fixture_index >= len(self.fixtures):
            self.season_finished = True

    def save(self):
        data = self.to_dict()
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def to_dict(self):
        keys = ["name","position","team","height","foot","age","season","day","action_count","train_count",
                "rested","fatigue","morale","stamina","level","xp","money","stats","matches",
                "goals","assists","rating_total","best_rating","injured_days","last_match",
                "table","fixtures","fixture_index","log","season_finished"]
        return {k:getattr(self,k) for k in keys}

    def load(self):
        if not os.path.exists(SAVE_FILE):
            self.say("저장 파일을 찾을 수 없습니다.")
            return False
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            for k,v in d.items():
                if hasattr(self,k):
                    setattr(self,k,v)
            # Backward compatibility with saves made before height/foot were added.
            if not hasattr(self, "height"): self.height = 178
            if not hasattr(self, "foot"): self.foot = "오른발"
            self.screen = "dashboard"
            self.say("커리어 데이터를 불러왔습니다.")
            return True
        except Exception as e:
            self.say("저장 파일을 읽지 못했습니다.")
            return False

# ---------- Background and reusable UI ----------
def draw_background(surf):
    surf.fill(BG)
    for y in range(H):
        t = y/H
        col = (int(lerp(10,15,t)), int(lerp(19,29,t)), int(lerp(24,33,t)))
        pygame.draw.line(surf, col, (0,y), (W,y))
    # subtle diagonal accent
    overlay = pygame.Surface((W,H), pygame.SRCALPHA)
    for i in range(-H, W, 90):
        pygame.draw.line(overlay, (130,210,160,7), (i,0), (i+H,H), 1)
    surf.blit(overlay,(0,0))

def draw_topbar(game, active):
    pygame.draw.rect(screen, (10,19,24), (0,0,W,76))
    pygame.draw.line(screen, BORDER, (0,75),(W,75),1)
    draw_text(screen,"CP",42,19,F["logo"],GREEN)
    draw_text(screen,"CAREER PRO",91,22,F["h1"],WHITE)
    draw_text(screen,"FOOTBALL PLAYER CAREER",92,49,F["tiny"],MUTED)
    tabs = [("dashboard","커리어"),("training","훈련"),("league","리그"),("profile","선수 정보")]
    x = 570
    for key,label in tabs:
        active_now = active == key
        r = pygame.Rect(x,18,116,42)
        if active_now:
            rounded(screen,r,(38,61,49),11)
            pygame.draw.rect(screen,GREEN,(r.x+15,r.bottom-3,r.width-30,3),border_radius=2)
        draw_text(screen,label,r.centerx,r.centery,F["small"],GREEN if active_now else MUTED,"center")
        x += 124
    draw_text(screen,f"시즌 {game.season}",1110,27,F["small"],MUTED)
    pill(screen,f"LV.{game.level}",1190,18,GOLD,(57,49,31),F["tiny"])
    draw_text(screen,f"{game.money:,} G",1305,28,F["small"],GREEN,"midleft")

def draw_sidebar(game, mouse):
    panel(screen,(30,100,265,765),PANEL,18)
    draw_text(screen,"MY CAREER",54,124,F["small"],MUTED)
    team_badge(screen,game.team,52,158,54)
    draw_text(screen,game.name,120,160,F["h1"])
    draw_text(screen,POSITION_KR[game.position],121,192,F["small"],MUTED)
    draw_text(screen,f"OVR  {game.overall}",54,232,F["number"],GREEN)
    draw_text(screen,"선수 종합 능력치",54,274,F["tiny"],MUTED)
    draw_text(screen,"컨디션",54,318,F["small"])
    bar(screen,54,345,210,10,100-game.fatigue,100,GREEN)
    draw_text(screen,f"{100-game.fatigue}%",264,340,F["tiny"],GREEN,"topright")
    draw_text(screen,"체력",54,374,F["small"])
    bar(screen,54,401,210,10,game.stamina,100,BLUE)
    draw_text(screen,f"{game.stamina}%",264,396,F["tiny"],BLUE,"topright")
    draw_text(screen,"사기",54,430,F["small"])
    bar(screen,54,457,210,10,game.morale,100,GOLD)
    draw_text(screen,f"{game.morale}%",264,452,F["tiny"],GOLD,"topright")
    pygame.draw.line(screen,BORDER,(54,493),(270,493),1)
    draw_text(screen,"시즌 기록",54,515,F["small"],MUTED)
    stats = [("경기",game.matches),("득점",game.goals),("도움",game.assists),
             ("평균 평점",f"{game.rating_total/game.matches:.1f}" if game.matches else "-")]
    for i,(label,val) in enumerate(stats):
        yy=551+i*34
        draw_text(screen,label,54,yy,F["small"],MUTED)
        draw_text(screen,val,264,yy,F["small"],WHITE,"topright")
    pygame.draw.line(screen,BORDER,(54,694),(270,694),1)
    draw_text(screen,f"DAY {game.day:02d}",54,714,F["h2"],WHITE)
    draw_text(screen,f"오늘 행동 {game.action_count}/5",54,744,F["small"],MUTED)
    bar(screen,54,772,210,8,game.action_count,5,GREEN)

def draw_header(title, subtitle):
    draw_text(screen,title,330,108,F["hero"],WHITE)
    draw_text(screen,subtitle,333,160,F["body"],MUTED)

def draw_dashboard(game, mouse):
    draw_topbar(game,"dashboard")
    draw_sidebar(game,mouse)
    draw_header("커리어 센터","오늘의 훈련과 다음 경기를 준비하세요.")
    # Hero card
    gradient(screen,(330,205,1075,230),(31,69,54),(17,37,39),22)
    draw_text(screen,"YOUR JOURNEY STARTS HERE",365,231,F["small"],GREEN)
    draw_text(screen,game.name,365,266,F["hero"],WHITE)
    draw_text(screen,f"{TEAM_NAMES[game.team]}  /  {POSITION_KR[game.position]}",368,318,F["body"],(205,222,211))
    pill(screen,f"LEVEL {game.level}",368,365,GOLD,(64,53,33))
    pill(screen,f"OVR {game.overall}",480,365,GREEN,(38,61,48))
    draw_text(screen,"다음 레벨까지",368,422,F["small"],MUTED)
    bar(screen,368,452,390,12,game.xp,game.xp_needed,GOLD)
    draw_text(screen,f"{game.xp} / {game.xp_needed} XP",770,447,F["small"],GOLD,"midleft")
    # Decorative player silhouette
    cx,cy=1180,320
    pygame.draw.circle(screen,(161,207,169),(cx,cy-44),28)
    pygame.draw.ellipse(screen,(12,24,25),(cx-52,cy-12,cx+52,cy+125))
    pygame.draw.line(screen,(12,24,25),(cx-20,cy+90),(cx-45,cy+166),18)
    pygame.draw.line(screen,(12,24,25),(cx+20,cy+90),(cx+50,cy+166),18)
    pygame.draw.line(screen,(12,24,25),(cx-38,cy+12),(cx-88,cy+68),15)
    pygame.draw.line(screen,(12,24,25),(cx+38,cy+12),(cx+88,cy+68),15)
    # bottom cards
    cards=[("오늘의 훈련","훈련은 하루 최대 4회, 휴식은 1회 가능합니다.","training",GREEN),
           ("리그 일정","다음 상대와 경기 준비 상태를 확인하세요.","league",BLUE),
           ("선수 프로필","능력치와 커리어 기록을 확인하세요.","profile",GOLD)]
    for i,(title,desc,key,col) in enumerate(cards):
        x=330+i*365
        panel(screen,(x,465,345,170),PANEL,16)
        pygame.draw.rect(screen,col,(x+20,487,4,35),border_radius=2)
        draw_text(screen,title,x+39,487,F["h2"])
        draw_text(screen,desc,x+22,530,F["small"],MUTED)
        button(screen,(x+20,582,305,38),"바로 가기  →",mouse,False)
    # recent activity
    panel(screen,(330,655,1075,210),PANEL,16)
    draw_text(screen,"최근 활동",355,678,F["h2"])
    for i,msg in enumerate(game.log[:4]):
        yy=720+i*31
        pygame.draw.circle(screen,GREEN if i==0 else MUTED,(363,yy+8),4)
        draw_text(screen,msg,380,yy,F["small"],WHITE if i==0 else MUTED)
    # match panel on right upper overlay
    panel(screen,(1050,485,330,132),(21,43,43),16,(53,88,75))
    if game.fixture_index < len(game.fixtures):
        opp=game.fixtures[game.fixture_index]
        draw_text(screen,"NEXT MATCH",1073,505,F["tiny"],GREEN)
        team_badge(screen,opp,1073,535,42)
        draw_text(screen,TEAM_NAMES[opp],1127,539,F["h2"])
        draw_text(screen,f"상대 전력  {TEAM_POWER[opp]}",1128,569,F["tiny"],MUTED)
    else:
        draw_text(screen,"SEASON COMPLETE",1073,512,F["small"],GOLD)
        draw_text(screen,"시즌 결과를 확인하세요.",1073,546,F["body"])

def draw_training(game, mouse):
    draw_topbar(game,"training")
    draw_sidebar(game,mouse)
    draw_header("훈련 센터","꾸준한 훈련으로 능력치를 올리고 최고의 선수가 되세요.")
    panel(screen,(330,205,1075,116),PANEL,16)
    draw_text(screen,"DAILY TRAINING",355,226,F["small"],GREEN)
    draw_text(screen,f"훈련 {game.train_count}/4",355,258,F["h2"])
    draw_text(screen,f"행동 {game.action_count}/5",540,258,F["h2"])
    draw_text(screen,"훈련 1회당 피로도 +10  ·  경험치 +18",785,260,F["small"],MUTED)
    # training cards
    items=[
        ("shoot","FINISHING","슈팅 훈련","결정력", "골문 앞에서 침착하게 마무리하는 능력",GREEN),
        ("pass","PLAYMAKING","패스 훈련","패스", "팀의 공격을 설계하고 연결하는 능력",BLUE),
        ("def","DEFENDING","수비 훈련","수비력", "상대의 공격을 차단하고 공간을 지키는 능력",GOLD),
        ("stamina","FITNESS","체력 훈련","체력", "경기 내내 높은 활동량을 유지하는 능력",CYAN)
    ]
    for i,(key,en,kr,stat,desc,col) in enumerate(items):
        x=330+(i%2)*545
        y=345+(i//2)*230
        panel(screen,(x,y,520,205),PANEL,18)
        pill(screen,en,x+22,y+20,col,(34,51,51),F["tiny"])
        draw_text(screen,kr,x+22,y+61,F["h1"])
        draw_text(screen,desc,x+22,y+101,F["small"],MUTED)
        val=game.stats[stat]
        draw_text(screen,str(val),x+455,y+54,F["number"],col,"topright")
        draw_text(screen,stat,x+455,y+91,F["tiny"],MUTED,"topright")
        bar(screen,x+22,y+140,300,9,val,99,col)
        button(screen,(x+345,y+127,150,48),"+ 훈련하기",mouse,True,
               game.train_count>=4 or game.action_count>=5 or game.injured_days>0)
    panel(screen,(330,815,1075,55),(23,39,42),12)
    draw_text(screen,"TIP  훈련을 4회 진행한 뒤 휴식하면 컨디션을 관리하기 좋습니다.",352,833,F["small"],MUTED)

def draw_league(game, mouse):
    draw_topbar(game,"league")
    draw_sidebar(game,mouse)
    draw_header("리그 테이블","10개 구단이 우승을 놓고 경쟁합니다.")
    panel(screen,(330,205,690,650),PANEL,18)
    draw_text(screen,"LEAGUE STANDINGS",355,228,F["small"],GREEN)
    headers=[("순위",355),("구단",410),("경기",700),("승",770),("무",820),("패",870),("득실",920),("승점",970)]
    for label,x in headers:
        draw_text(screen,label,x,274,F["tiny"],MUTED)
    for i,t in enumerate(game.sorted_table()):
        y=310+i*51
        if t["name"]==TEAM_NAMES[game.team]:
            rounded(screen,(348,y-8,650,43),(34,57,47),9)
        draw_text(screen,f"{i+1:02d}",360,y,F["body"],GOLD if i==0 else MUTED)
        idx=TEAM_NAMES.index(t["name"])
        team_badge(screen,idx,405,y-4,30)
        draw_text(screen,t["name"],445,y,F["small"],WHITE if idx==game.team else MUTED)
        vals=[t["played"],t["w"],t["d"],t["l"],t["gf"]-t["ga"],t["pts"]]
        for val,xx in zip(vals,[710,780,830,880,930,980]):
            draw_text(screen,val,xx,y,F["small"],GREEN if xx==980 else WHITE,"midright")
    # next match card
    panel(screen,(1040,205,365,290),PANEL,18)
    draw_text(screen,"MATCH CENTER",1065,230,F["small"],GREEN)
    if game.fixture_index < len(game.fixtures):
        opp=game.fixtures[game.fixture_index]
        draw_text(screen,"NEXT FIXTURE",1065,270,F["tiny"],MUTED)
        team_badge(screen,game.team,1070,310,60)
        draw_text(screen,"VS",1220,333,F["h2"],GOLD,"center")
        team_badge(screen,opp,1310,310,60)
        draw_text(screen,TEAM_NAMES[game.team],1100,386,F["tiny"],WHITE,"center")
        draw_text(screen,TEAM_NAMES[opp],1340,386,F["tiny"],WHITE,"center")
        button(screen,(1065,425,315,45),"경기 준비하기  →",mouse,True,game.action_count<5 or game.injured_days>0)
    else:
        draw_text(screen,"모든 리그 경기가 종료됐습니다.",1065,305,F["body"])
        button(screen,(1065,425,315,45),"시즌 결과 보기",mouse,True)
    panel(screen,(1040,520,365,335),PANEL,18)
    draw_text(screen,"SEASON OBJECTIVES",1065,545,F["small"],GREEN)
    objectives=[("리그 우승","1위로 시즌 마무리"),("꾸준한 출전",f"{game.matches}/9 경기 출전"),
                ("득점 기록",f"{game.goals}골 기록하기"),("평균 평점",
                f"{game.rating_total/game.matches:.1f}" if game.matches else "아직 기록 없음")]
    for i,(a,b) in enumerate(objectives):
        yy=600+i*57
        draw_text(screen,a,1065,yy,F["body"])
        draw_text(screen,b,1065,yy+25,F["tiny"],MUTED)

def draw_profile(game, mouse):
    draw_topbar(game,"profile")
    draw_sidebar(game,mouse)
    draw_header("선수 프로필","당신의 성장 과정과 커리어 통계를 확인하세요.")
    # identity
    gradient(screen,(330,205,1075,185),(35,65,57),(19,37,42),18)
    team_badge(screen,game.team,360,244,82)
    draw_text(screen,game.name,465,245,F["hero"])
    draw_text(screen,f"{POSITION_KR[game.position]}  ·  {game.age}세  ·  {game.height}cm  ·  {game.foot}  ·  {TEAM_NAMES[game.team]}",468,300,F["body"],MUTED)
    pill(screen,f"OVR {game.overall}",468,342,GREEN,(38,61,48))
    pill(screen,f"LEVEL {game.level}",580,342,GOLD,(63,52,33))
    # attributes
    panel(screen,(330,415,520,430),PANEL,18)
    draw_text(screen,"PLAYER ATTRIBUTES",355,440,F["small"],GREEN)
    for i,(stat,val) in enumerate(game.stats.items()):
        yy=490+i*65
        draw_text(screen,stat,355,yy,F["body"])
        bar(screen,490,yy+5,260,12,val,99,GREEN if val>=70 else BLUE)
        draw_text(screen,val,785,yy-2,F["h2"],WHITE,"topright")
    # career stats
    panel(screen,(875,415,530,430),PANEL,18)
    draw_text(screen,"CAREER STATISTICS",900,440,F["small"],GREEN)
    stats=[("출전 경기",game.matches),("득점",game.goals),("도움",game.assists),
           ("평균 평점",f"{game.rating_total/game.matches:.1f}" if game.matches else "-"),
           ("최고 평점",f"{game.best_rating:.1f}" if game.matches else "-"),
           ("누적 보상",f"{game.money:,} G")]
    for i,(k,v) in enumerate(stats):
        yy=495+i*55
        draw_text(screen,k,900,yy,F["body"],MUTED)
        draw_text(screen,v,1370,yy,F["h2"],WHITE,"topright")

def draw_pitch(surf, rect, minute=0, ball_x=None, ball_y=None):
    x,y,w,h=rect
    rounded(surf,(x,y,w,h),(29,100,65),14)
    # mowing stripes
    stripe_w=w/10
    for i in range(10):
        if i%2==0:
            pygame.draw.rect(surf,(35,111,72),(int(x+i*stripe_w),y,int(stripe_w+1),h),border_radius=0)
    pygame.draw.rect(surf,(207,235,214),(x+12,y+12,w-24,h-24),2)
    pygame.draw.line(surf,(207,235,214),(x+w//2,y+12),(x+w//2,y+h-12),2)
    pygame.draw.circle(surf,(207,235,214),(x+w//2,y+h//2),h//6,2)
    pygame.draw.circle(surf,(207,235,214),(x+w//2,y+h//2),3)
    pygame.draw.rect(surf,(207,235,214),(x+12,y+h*.28,w*.13,h*.44),2)
    pygame.draw.rect(surf,(207,235,214),(x+w*.85,y+h*.28,w*.13,h*.44),2)
    pygame.draw.rect(surf,(207,235,214),(x+12,y+h*.39,w*.05,h*.22),2)
    pygame.draw.rect(surf,(207,235,214),(x+w*.93,y+h*.39,w*.05,h*.22),2)
    # Players, dynamically moving
    for i in range(7):
        px=x+45+(i*53+minute*2.2)%max(1,w-90)
        py=y+35+((i*37+int(minute*1.4))%(max(1,h-70)))
        pygame.draw.circle(surf,(231,246,236),(int(px),int(py)),7)
        pygame.draw.circle(surf,(31,58,44),(int(px),int(py)),7,2)
    for i in range(7):
        px=x+35+(i*61+minute*1.5+90)%max(1,w-70)
        py=y+30+((i*43+int(minute*1.1)+25)%(max(1,h-60)))
        pygame.draw.circle(surf,(231,103,96),(int(px),int(py)),7)
        pygame.draw.circle(surf,(72,31,35),(int(px),int(py)),7,2)
    if ball_x is None:
        ball_x=x+w*(.5+.25*math.sin(minute*.17))
        ball_y=y+h*(.5+.27*math.cos(minute*.13))
    pygame.draw.circle(surf,(250,250,244),(int(ball_x),int(ball_y)),6)
    pygame.draw.circle(surf,(25,35,32),(int(ball_x),int(ball_y)),6,1)

def draw_match(game, mouse):
    screen.fill((7,15,19))
    m=game.match_data
    opp=m["opp"]
    # stadium lights
    for xx in [140,1300]:
        pygame.draw.circle(screen,(35,64,69),(xx,110),55)
        pygame.draw.circle(screen,(77,111,105),(xx,110),35,2)
    draw_text(screen,"CAREER PRO  /  LIVE MATCH",55,35,F["small"],GREEN)
    draw_text(screen,f"{TEAM_NAMES[game.team]}   vs   {TEAM_NAMES[opp]}",W//2,43,F["h1"],WHITE,"midtop")
    # scoreboard
    panel(screen,(420,90,600,115),(16,31,37),18)
    draw_text(screen,TEAM_NAMES[game.team],455,120,F["small"],WHITE)
    draw_text(screen,str(m["home_goals"]),670,111,F["huge"],GREEN,"midtop")
    draw_text(screen,":",720,112,F["h1"],MUTED,"midtop")
    draw_text(screen,str(m["away_goals"]),770,111,F["huge"],WHITE,"midtop")
    draw_text(screen,TEAM_NAMES[opp],850,120,F["small"],WHITE)
    pill(screen,f"{m['minute']}'",680,165,GOLD,(60,49,29))
    draw_pitch(screen,(115,235,1210,440),m["minute"])
    # bottom commentary and stats
    panel(screen,(115,700,820,145),PANEL,16)
    draw_text(screen,"MATCH COMMENTARY",140,720,F["small"],GREEN)
    for i,line in enumerate(game.match_events[:3]):
        draw_text(screen,line,145,753+i*26,F["small"],WHITE if i==0 else MUTED)
    panel(screen,(955,700,370,145),PANEL,16)
    draw_text(screen,"PLAYER PERFORMANCE",980,720,F["small"],GREEN)
    draw_text(screen,f"평점  {m['rating']:.1f}",980,755,F["h2"],GOLD)
    draw_text(screen,f"슈팅 {m['shots']}   패스 {m['passes']}",980,790,F["small"],MUTED)
    if game.match_finished:
        button(screen,(1130,855,195,34),"결과 확인",mouse,True)
    else:
        button(screen,(1130,855,195,34),"경기 진행  ▶",mouse,True)

def draw_result(game, mouse):
    screen.fill(BG)
    m=game.last_match or {}
    result=m.get("result","경기 종료")
    color=GREEN if result=="승리" else GOLD if result=="무승부" else RED
    draw_text(screen,"FULL TIME",W//2,90,F["small"],GREEN,"midtop")
    draw_text(screen,result,W//2,140,F["hero"],color,"midtop")
    panel(screen,(300,220,840,260),PANEL,22)
    draw_text(screen,TEAM_NAMES[game.team],470,265,F["h2"],WHITE,"center")
    draw_text(screen,m.get("score","0 - 0"),W//2,300,F["huge"],WHITE,"midtop")
    draw_text(screen,m.get("opponent","상대 팀"),970,265,F["h2"],WHITE,"center")
    draw_text(screen,f"평점  {m.get('rating',0):.1f}",W//2,390,F["h1"],GOLD,"center")
    panel(screen,(300,515,840,190),PANEL,18)
    draw_text(screen,"경기 리포트",330,540,F["h2"])
    draw_text(screen,f"득점 기여  {m.get('goals',0)}골",350,590,F["body"],WHITE)
    draw_text(screen,f"시즌 총 득점  {game.goals}골",650,590,F["body"],WHITE)
    draw_text(screen,f"현재 승점  {game.points}점",950,590,F["body"],WHITE)
    button(screen,(460,755,230,58),"커리어로 돌아가기",mouse,False)
    button(screen,(750,755,230,58),"리그 순위 보기",mouse,True)

def draw_season(game, mouse):
    screen.fill(BG)
    draw_text(screen,"SEASON COMPLETE",W//2,75,F["small"],GREEN,"midtop")
    draw_text(screen,f"시즌 {game.season} 종료",W//2,120,F["hero"],WHITE,"midtop")
    table=game.sorted_table()
    rank=next(i+1 for i,t in enumerate(table) if t["name"]==TEAM_NAMES[game.team])
    color=GOLD if rank==1 else GREEN if rank<=3 else WHITE
    panel(screen,(350,220,740,210),PANEL,20)
    draw_text(screen,f"{rank}위",W//2,250,F["huge"],color,"midtop")
    draw_text(screen,TEAM_NAMES[game.team],W//2,335,F["h2"],WHITE,"midtop")
    draw_text(screen,f"{game.points} 승점   ·   {game.goals} 득점   ·   {game.matches} 경기",W//2,380,F["body"],MUTED,"midtop")
    panel(screen,(350,465,740,270),PANEL,18)
    draw_text(screen,"FINAL STANDINGS",380,490,F["small"],GREEN)
    for i,t in enumerate(table[:5]):
        yy=535+i*37
        draw_text(screen,f"{i+1}.",390,yy,F["small"],GOLD if i==0 else MUTED)
        draw_text(screen,t["name"],440,yy,F["small"])
        draw_text(screen,f"{t['pts']} PTS",1035,yy,F["small"],GREEN,"topright")
    button(screen,(560,785,320,58),"새 시즌 시작하기",mouse,True)

input_active_global = [False]

def draw_new_game(name, pos, team, height, foot, rerolls_left, mouse):
    screen.fill(BG)
    draw_text(screen,"CAREER PRO",W//2,55,F["logo"],GREEN,"midtop")
    draw_text(screen,"나만의 축구 커리어를 시작하세요",W//2,105,F["hero"],WHITE,"midtop")
    panel(screen,(245,165,950,700),PANEL,22)
    draw_text(screen,"PLAYER SETUP",285,190,F["small"],GREEN)

    draw_text(screen,"선수 이름",285,230,F["h2"])
    rounded(screen,(285,267,870,48),PANEL2,12,GREEN if input_active_global[0] else BORDER)
    shown_name = name if name else "이름을 입력하세요"
    draw_text(screen,shown_name + ("▏" if input_active_global[0] else ""),305,279,F["body"],WHITE if name else MUTED)

    draw_text(screen,"포지션",285,335,F["h2"])
    pill(screen,"랜덤 변경 가능",405,335,CYAN,(29,54,55))
    for i,p in enumerate(POSITIONS):
        x=285+(i%5)*174
        y=375+(i//5)*54
        r=pygame.Rect(x,y,158,42)
        active=pos==p
        rounded(screen,r,(48,76,57) if active else PANEL2,10,GREEN if active else BORDER)
        draw_text(screen,p+"  "+POSITION_KR[p],r.centerx,r.centery,F["small"],GREEN if active else WHITE,"center")

    # Physical profile and limited random rolls
    panel(screen,(285,500,870,92),PANEL2,14,BORDER)
    draw_text(screen,"신체 / 주발 설정",305,512,F["small"],GREEN)
    draw_text(screen,f"키   {height} cm",315,548,F["h2"],WHITE)
    draw_text(screen,f"주발   {foot}",555,548,F["h2"],WHITE)
    draw_text(screen,f"남은 랜덤 횟수  {rerolls_left}/6",1115,520,F["small"],GOLD,"topright")
    button(screen,(750,540,175,38),"키 랜덤",mouse,False,rerolls_left<=0,True)
    button(screen,(935,540,175,38),"주발 랜덤",mouse,False,rerolls_left<=0,True)
    button(screen,(930,332,180,38),"포지션 랜덤",mouse,False,rerolls_left<=0,True)

    draw_text(screen,"소속 구단",285,615,F["h2"])
    for i in range(10):
        x=285+(i%5)*174
        y=650+(i//5)*48
        r=pygame.Rect(x,y,158,39)
        active=team==i
        rounded(screen,r,(48,76,57) if active else PANEL2,9,GREEN if active else BORDER)
        draw_text(screen,TEAM_NAMES[i],r.centerx,r.centery,F["tiny"],GREEN if active else WHITE,"center")

    draw_text(screen,"랜덤은 키·주발·포지션 각각 횟수를 차감합니다. 이름과 구단은 직접 선택할 수 있습니다.",285,758,F["tiny"],MUTED)
    button(screen,(845,800,265,48),"커리어 시작  →",mouse,True)


def draw_toast(game):
    if game.toast_time > 0:
        w=min(750,max(330,F["small"].size(game.toast)[0]+45))
        r=pygame.Rect((W-w)//2, H-68, w, 42)
        rounded(screen,r,(37,58,48),12,(78,112,84))
        draw_text(screen,game.toast,r.centerx,r.centery,F["small"],WHITE,"center")

def main():
    game=Career()
    # Always open on the title screen; the previous build skipped the menu.
    game.screen="menu"
    name="무빈"
    pos="ST"
    team=0
    height=178
    foot="오른발"
    rerolls_left=6
    input_active=False
    input_active_global[0]=False
    running=True
    match_acc=0.0
    match_paused=False

    while running:
        dt=clock.tick(FPS)/1000
        mouse=pygame.mouse.get_pos()
        if game.toast_time>0:
            game.toast_time=max(0,game.toast_time-dt)

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                running=False
            elif event.type==pygame.KEYDOWN:
                if game.screen=="new":
                    if event.key==pygame.K_RETURN:
                        input_active=False
                        input_active_global[0]=False
                    elif event.key==pygame.K_BACKSPACE and input_active:
                        name=name[:-1]
                    elif input_active and len(name)<12 and event.unicode.isprintable():
                        name+=event.unicode
                elif event.key==pygame.K_ESCAPE:
                    if game.screen=="match":
                        match_paused=not match_paused
                    elif game.screen in ("dashboard","training","league","profile"):
                        game.screen="menu"
                    elif game.screen not in ("menu","new"):
                        game.screen="dashboard"
                elif game.screen=="match" and event.key==pygame.K_SPACE:
                    match_paused=not match_paused
            elif event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                x,y=event.pos
                if game.screen=="menu":
                    if pygame.Rect(500,510,440,64).collidepoint(x,y):
                        game.screen="new"
                    elif pygame.Rect(500,590,440,55).collidepoint(x,y):
                        if game.load():
                            pass
                elif game.screen=="new":
                    if pygame.Rect(285,267,870,48).collidepoint(x,y):
                        input_active=True
                    else:
                        input_active=False
                    input_active_global[0]=input_active
                    for i,p in enumerate(POSITIONS):
                        r=pygame.Rect(285+(i%5)*174,375+(i//5)*54,158,42)
                        if r.collidepoint(x,y): pos=p
                    # Each random action costs one token; six tokens total.
                    if rerolls_left>0 and pygame.Rect(750,540,175,38).collidepoint(x,y):
                        low,high={"GK":(184,198),"CB":(180,195),"LB":(168,185),"RB":(168,185),"CDM":(172,190),"CM":(168,188),"CAM":(165,185),"ST":(173,191),"LW":(165,184),"RW":(165,184)}[pos]
                        height=random.randint(low,high)
                        rerolls_left-=1
                    if rerolls_left>0 and pygame.Rect(935,540,175,38).collidepoint(x,y):
                        foot=random.choice(["오른발","왼발"])
                        rerolls_left-=1
                    if rerolls_left>0 and pygame.Rect(930,332,180,38).collidepoint(x,y):
                        pos=random.choice(POSITIONS)
                        low,high={"GK":(184,198),"CB":(180,195),"LB":(168,185),"RB":(168,185),"CDM":(172,190),"CM":(168,188),"CAM":(165,185),"ST":(173,191),"LW":(165,184),"RW":(165,184)}[pos]
                        height=random.randint(low,high)
                        foot=random.choice(["오른발","왼발"])
                        rerolls_left-=1
                    for i in range(10):
                        r=pygame.Rect(285+(i%5)*174,650+(i//5)*48,158,39)
                        if r.collidepoint(x,y): team=i
                    if pygame.Rect(845,800,265,48).collidepoint(x,y):
                        game.new(name,pos,team,height,foot)
                elif game.screen in ("dashboard","training","league","profile"):
                    if pygame.Rect(1240,835,145,34).collidepoint(x,y):
                        try:
                            game.save()
                            game.say("커리어가 저장되었습니다.")
                        except Exception:
                            game.say("저장에 실패했습니다. 폴더 권한을 확인하세요.")
                    # Navigation tabs
                    tabs=[("dashboard",570),("training",694),("league",818),("profile",942)]
                    for key,tx in tabs:
                        if pygame.Rect(tx,18,116,42).collidepoint(x,y):
                            game.screen=key
                    if game.screen=="dashboard":
                        if pygame.Rect(330,465,345,170).collidepoint(x,y): game.screen="training"
                        elif pygame.Rect(695,465,345,170).collidepoint(x,y): game.screen="league"
                        elif pygame.Rect(1060,465,345,170).collidepoint(x,y): game.screen="profile"
                    elif game.screen=="training":
                        for i,key in enumerate(["shoot","pass","def","stamina"]):
                            bx=330+(i%2)*545
                            by=345+(i//2)*230
                            if pygame.Rect(bx+345,by+127,150,48).collidepoint(x,y):
                                game.train(key)
                        if pygame.Rect(330,815,1075,55).collidepoint(x,y):
                            game.rest()
                    elif game.screen=="league":
                        if pygame.Rect(1065,425,315,45).collidepoint(x,y):
                            if game.fixture_index>=len(game.fixtures):
                                game.screen="season"
                            else:
                                game.start_match()
                elif game.screen=="match":
                    if game.match_finished:
                        if pygame.Rect(1130,855,195,34).collidepoint(x,y):
                            game.screen="result"
                    elif pygame.Rect(1130,855,195,34).collidepoint(x,y):
                        # Fast-forward one 15-minute segment.
                        for _ in range(15):
                            if game.match_finished:
                                break
                            game.simulate_minute()
                elif game.screen=="result":
                    if pygame.Rect(460,755,230,58).collidepoint(x,y):
                        game.screen="dashboard"
                    elif pygame.Rect(750,755,230,58).collidepoint(x,y):
                        game.screen="league"
                elif game.screen=="season":
                    if pygame.Rect(560,785,320,58).collidepoint(x,y):
                        old_name,old_pos,old_team,old_height,old_foot=game.name,game.position,game.team,game.height,game.foot
                        next_season = game.season + 1
                        game.new(old_name,old_pos,old_team,old_height,old_foot)
                        game.season = next_season

        # Match auto simulation
        if game.screen=="match" and not game.match_finished and not match_paused:
            match_acc += dt
            if match_acc >= .22:
                match_acc=0
                game.simulate_minute()

        # Draw
        draw_background(screen)
        if game.screen=="menu":
            # main menu art
            gradient(screen,(0,0,W,H),(8,20,23),(12,35,31),0)
            for i in range(12):
                xx=100+i*110
                pygame.draw.line(screen,(20,54,48),(xx,0),(xx,H),1)
            draw_text(screen,"CP",W//2,150,F["logo"],GREEN,"midtop")
            draw_text(screen,"CAREER PRO",W//2,220,F["huge"],WHITE,"midtop")
            draw_text(screen,"REMASTERED  ·  PLAYER CAREER SIMULATOR",W//2,286,F["small"],GREEN,"midtop")
            draw_text(screen,"WRITE YOUR OWN FOOTBALL STORY",W//2,316,F["h2"],MUTED,"midtop")
            # abstract stadium/pitch
            pygame.draw.ellipse(screen,(20,64,48),(330,370,780,240),3)
            pygame.draw.ellipse(screen,(20,64,48),(470,410,500,160),2)
            for i in range(10):
                pygame.draw.circle(screen,(43,91,67),(410+i*69,480+int(30*math.sin(i))),7)
            button(screen,(500,510,440,64),"새 커리어 시작하기",mouse,True)
            button(screen,(500,590,440,55),"저장된 커리어 불러오기",mouse,False)
            draw_text(screen,"TRAIN  ·  COMPETE  ·  BECOME A LEGEND",W//2,720,F["tiny"],MUTED,"midtop")
            draw_text(screen,"하루 5회 행동  /  10개 구단 리그  /  선수 성장 및 시즌 기록",W//2,755,F["tiny"],MUTED,"midtop")
        elif game.screen=="new":
            draw_new_game(name,pos,team,height,foot,rerolls_left,mouse)
        elif game.screen=="dashboard":
            draw_dashboard(game,mouse)
        elif game.screen=="training":
            draw_training(game,mouse)
            # visible rest button
            button(screen,(1120,815,245,55),"휴식하기  + 회복",mouse,False,game.rested or game.action_count>=5)
        elif game.screen=="league":
            draw_league(game,mouse)
        elif game.screen=="profile":
            draw_profile(game,mouse)
        elif game.screen=="match":
            draw_match(game,mouse)
            if match_paused and not game.match_finished:
                rounded(screen,(560,400,320,100),(12,25,29),18,(100,140,120),2)
                draw_text(screen,"PAUSED",W//2,430,F["h1"],WHITE,"center")
                draw_text(screen,"SPACE 또는 ESC로 계속",W//2,465,F["small"],MUTED,"center")
        elif game.screen=="result":
            draw_result(game,mouse)
        elif game.screen=="season":
            draw_season(game,mouse)

        # Save button and global feedback in career screens
        if game.screen in ("dashboard","training","league","profile"):
            button(screen,(1240,835,145,34),"저장하기",mouse,False,False,True)
            # Click is processed on next event frame via a dedicated region
        if game.screen in ("dashboard","training","league","profile"):
            # save click handling is intentionally checked from mouse event below next frame
            pass
        draw_toast(game)
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
