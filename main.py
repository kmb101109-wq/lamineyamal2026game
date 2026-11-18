"""FOOTBALL LEGACY - Ursina career football game entry point."""
from ursina import Ursina, Entity, Text, Button, camera, color, window, application, mouse, held_keys, destroy
from career import Career, POSITIONS, NATIONS, TEAMS
from match import Match
import random
from pathlib import Path

app = Ursina(title="FOOTBALL LEGACY | Player Career", borderless=False)
window.title = "FOOTBALL LEGACY | Player Career"
window.color = color.rgb(10, 14, 20)
window.exit_button.visible = False
window.fps_counter.enabled = False
camera.position=(0,18,-32); camera.rotation_x=28
system_font = Path('C:/Windows/Fonts/malgun.ttf')
if system_font.exists():
    application.fonts_folder = system_font.parent
    Text.default_font = system_font.name

career=Career.load()
ui=[]
match=None
page=""
name_edit=False

def clear_ui():
    global ui
    for item in ui:
        try: destroy(item)
        except Exception: pass
    ui=[]

def label(text,pos,scale=1,color_value=color.white,origin=(0,0),background=False):
    item=Text(text=text,position=pos,scale=scale,color=color_value,origin=origin,background=background)
    ui.append(item); return item

def button(text,pos,scale=(.24,.055),callback=None):
    b=Button(text=text,position=pos,scale=scale,color=color.rgb(42,51,61),highlight_color=color.rgb(68,85,92),text_color=color.white)
    b.text_size=0.8
    b.on_click=callback
    ui.append(b); return b

def header(title,subtitle=""):
    label("FOOTBALL LEGACY",(-.84,.45),1.0,color.rgb(180,242,115))
    label(title,(-.84,.31),1.65,color.white)
    if subtitle: label(subtitle,(-.84,.24),.78,color.rgb(160,174,184))

def dashboard():
    global page
    page="dashboard"; clear_ui(); d=career.data
    stage="유소년" if d['age'] < 18 else "프로"
    header("커리어 허브",f"{stage}  ·  시즌 {d['season']}  ·  {d['day']}일차  ·  {d['team']}")
    label(f"{d['name']}   {d['position']}   OVR {career.overall}",(-.82,.10),1.25,color.white)
    label(f"나이 {d['age']}  |  {d['nationality']}  |  {d['height']}cm / {d['weight']}kg  |  {d['foot']}",(-.82,.035),.82,color.rgb(190,199,205))
    label(f"컨디션 {d['condition']}   체력 {d['energy']}   피로 {d['fatigue']}   감독 신뢰도 {d['trust']}",(-.82,-.03),.9,color.rgb(180,242,115))
    label("능력치",(-.82,-.14),1.0,color.white)
    for i,(name,value) in enumerate(d['stats'].items()):
        y=-.22-i*.052
        label(f"{name:<4} {value:>2}",(-.80,y),.72,color.rgb(210,220,222))
        bgbar=Entity(parent=camera.ui,model='quad',position=(-.35,y-.012),scale=(.34,.014),color=color.rgb(46,57,62))
        fgbar=Entity(parent=camera.ui,model='quad',position=(-.35-.17+max(.01,value/100*.34)/2,y-.012),scale=(max(.01,value/100*.34),.014),color=color.rgb(180,242,115))
        ui.extend([bgbar,fgbar])
    label(f"출전 {d['matches']}   득점 {d['goals']}   도움 {d['assists']}   평균 평점 {(d['rating_sum']/max(1,d['matches'])):.1f}",(.2,.10),.85,color.white)
    label(f"연봉 ₩{d['money']:,}   계약 {d['contract']}년   레벨 {d['level']} ({d['xp']} XP)",(.2,.035),.78,color.rgb(185,198,205))
    # All actions are functional; after five actions the calendar advances.
    acts=[("훈련: 슈팅","슈팅 훈련"),("훈련: 패스","패스 훈련"),("훈련: 드리블","드리블 훈련"),("팀 훈련","팀 훈련"),("휴식","휴식")]
    for i,(title,kind) in enumerate(acts):
        x=.25+(i%2)*.29; y=-.12-(i//2)*.085
        button(title,(x,y),(.25,.055),lambda k=kind:do_action(k))
    label(f"오늘 남은 행동: {5-d['actions']}회",(.20,-.42),.78,color.rgb(180,242,115))
    button("경기 입장  ▶",(.69,-.27),(.27,.08),start_match)
    button("선수 프로필 수정",(.69,-.38),(.27,.055),creation)
    button("저장",(.58,-.46),(.20,.055),save_career)
    button("이적 시장",(.80,-.46),(.22,.055),transfer_market)
    recent=d['season_log'][-3:]
    label("최근 경기",(.2,-.52),.8,color.white)
    label("\n".join(f"{g['opponent']}  {g['score']}  평점 {g['rating']}" for g in recent) or "아직 치른 경기가 없습니다.",(.2,-.58),.66,color.rgb(169,182,188))

def do_action(kind):
    toast=career.action(kind); career.save(); dashboard(); label(toast,(-.82,-.49),.74,color.rgb(180,242,115))

def save_career():
    career.save(); dashboard(); label("저장 완료",(-.82,-.49),.75,color.rgb(180,242,115))

def transfer_market():
    global page
    page="market"; clear_ui(); d=career.data
    header("이적 시장", "선수 평점과 감독 신뢰도가 높을수록 상위 구단의 제안을 받을 수 있습니다.")
    label(f"현재 구단: {d['team']}   OVR {career.overall}   신뢰도 {d['trust']}",(-.82,.12),.9,color.rgb(180,242,115))
    for i,team in enumerate(TEAMS):
        y=.02-i*.09
        power=[64,69,66,62,73][i]
        button(f"{team}   전력 {power}   {'현재 소속' if team==d['team'] else '입단 제안 보기'}",(0,y),(.70,.062),lambda t=team,p=power:sign_team(t,p))
    button("계약 연장 / 협상",(-.42,-.48),(.34,.065),renew_contract)
    button("커리어 허브",(.42,-.48),(.30,.065),dashboard)

def sign_team(team,power):
    if team==career.data['team']:
        transfer_market(); label("이미 소속된 구단입니다.",(0,-.40),.75,color.rgb(180,242,115)); return
    if career.overall < power-8 and career.data['trust'] < 65:
        transfer_market(); label("현재 평점과 감독 신뢰도로는 제안을 받기 어렵습니다.",(0,-.40),.72,color.rgb(255,153,136)); return
    career.data['team']=team
    career.data['contract']=2
    career.data['money']+=800
    career.data['trust']=max(35,career.data['trust']-8)
    career.save(); dashboard(); label(f"{team} 입단 완료 · 계약 2년",(-.82,-.49),.75,color.rgb(180,242,115))

def renew_contract():
    career.data['contract']=min(5,career.data['contract']+2)
    career.data['money']+=500+career.data['trust']*8
    career.save(); transfer_market(); label("새 계약을 체결했습니다.",(0,-.40),.78,color.rgb(180,242,115))

def creation():
    global page
    page="creation"; clear_ui(); d=career.data
    header("선수 생성", "이름 영역을 클릭하고 키보드로 입력하세요. 랜덤 설정은 최대 8회입니다.")
    label("선수 이름",(-.65,.10),.9,color.white)
    namebox=button(d['name'],(-.30,.10),(.36,.06),toggle_name)
    label("국적",(-.65,-.01),.83,color.white); button(d['nationality'],(-.30,-.01),(.36,.055),lambda:cycle("nationality",NATIONS))
    label("포지션",(-.65,-.11),.83,color.white); button(d['position'],(-.30,-.11),(.36,.055),lambda:cycle("position",POSITIONS))
    label("주발",(-.65,-.21),.83,color.white); button(d['foot'],(-.30,-.21),(.36,.055),lambda:cycle("foot",["오른발","왼발","양발"]))
    kits=[[45,145,230],[205,52,58],[40,165,120],[235,180,45],[130,90,190]]
    kit_names=["블루", "레드", "그린", "골드", "퍼플"]
    kit_index=kits.index(d.get('kit_color',kits[0])) if d.get('kit_color',kits[0]) in kits else 0
    skin_names=[[220,177,143],[185,130,95],[125,82,60],[238,204,171]]
    skin_index=skin_names.index(d.get('skin_color',skin_names[0])) if d.get('skin_color',skin_names[0]) in skin_names else 0
    label("유니폼",(.20,-.31),.83,color.white); button(kit_names[kit_index],(.57,-.31),(.32,.055),lambda:cycle("kit_color",kits))
    label("피부 톤",(-.65,-.31),.83,color.white); button(f"스타일 {skin_index+1}",(-.30,-.31),(.36,.055),lambda:cycle("skin_color",skin_names))
    label(f"나이 {d['age']}세",(.20,.10),.83,color.white); button("나이 변경",(.57,.10),(.26,.055),lambda:adjust("age",15,18))
    label(f"키 {d['height']}cm",(.20,-.01),.83,color.white); button("키 변경",(.57,-.01),(.26,.055),lambda:adjust("height",160,200))
    label(f"몸무게 {d['weight']}kg",(.20,-.11),.83,color.white); button("몸무게 변경",(.57,-.11),(.26,.055),lambda:adjust("weight",50,100))
    label("소속 구단",(.20,-.21),.83,color.white); button(d['team'],(.57,-.21),(.32,.055),lambda:cycle("team",TEAMS))
    label("외형과 유니폼 색상은 경기 중 3D 선수 모델에 적용됩니다.",(-.65,-.39),.72,color.rgb(170,185,190))
    button(f"랜덤 설정 ({d['random_uses']}/8)",(-.38,-.47),(.28,.065),randomize)
    button("완료하고 저장",(.20,-.47),(.28,.065),finish_creation)
    button("허브로",(.65,-.47),(.22,.065),dashboard)

def toggle_name():
    global name_edit
    name_edit=not name_edit

def cycle(key,values):
    d=career.data; d[key]=values[(values.index(d[key])+1)%len(values)]; creation()

def adjust(key,lo,hi):
    career.data[key]=random.randint(lo,hi); creation()

def randomize():
    if career.randomize(): career.save()
    creation()

def finish_creation():
    career.data['created']=True; career.save(); dashboard()

def start_match():
    global page,match
    clear_ui(); page="match"; mouse.locked=True
    match=Match(app,career)

def show_result(result):
    global page
    if match: match.destroy()
    mouse.locked=False; page="result"; clear_ui()
    header("경기 종료",f"{career.data['team']}  {result['score']}  {result['opponent']}")
    label(f"경기 평점   {result['rating']:.1f}",(-.82,.08),1.3,color.rgb(180,242,115))
    label(f"득점 {result['goals']}  ·  도움 {result['assists']}  ·  슈팅 {match.shots if match else 0}",(-.82,-.02),.9,color.white)
    label(f"감독 신뢰도 {career.data['trust']}  |  시즌 기록 {career.data['matches']}경기 {career.data['goals']}골",(-.82,-.12),.85,color.rgb(185,198,205))
    button("커리어 허브로",(-.65,-.34),(.3,.07),dashboard)
    button("다음 경기",(-.25,-.34),(.3,.07),start_match)

def input(key):
    global name_edit
    if page=="match" and match:
        if key=="escape":
            match.finish(); return
        if key=="tab":
            team=[p for p in match.players if p['team']==0]
            idx=team.index(match.controlled); match.controlled=team[(idx+1)%len(team)]
            for p in team:
                for child in p['entity'].children:
                    if child.model=='circle': destroy(child)
            Entity(parent=match.controlled['entity'],model='circle',color=color.rgba(220,255,150,150),rotation_x=90,scale=1,y=.03)
        return
    if page=="creation" and name_edit:
        if key=="enter": name_edit=False
        elif key=="backspace": career.data['name']=career.data['name'][:-1]
        elif len(key)==1 and key.isprintable() and len(career.data['name'])<18: career.data['name']+=key
        creation()

if not career.data.get('created'):
    creation()
else:
    dashboard()

def update():
    if page=="match" and match: match.update()

app.run()
