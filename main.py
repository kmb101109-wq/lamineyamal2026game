"""FOOTBALL LEGACY - Ursina career football game entry point."""
from ursina import Ursina, Entity, Text, Button, camera, color, window, application, mouse, held_keys, destroy, Vec3, Sky, DirectionalLight, AmbientLight
from career import Career, POSITIONS, NATIONS, TEAMS
from match import Match, humanoid
import random
import math
from pathlib import Path

def rgb(r,g,b):
    """Build an Ursina RGB color from conventional 0-255 channels."""
    return color.rgb(r/255,g/255,b/255)

def rgba(r,g,b,a=255):
    """Ursina's rgba() accepts normalized floats (unlike rgb(), which uses 0-255)."""
    return color.rgba(r/255,g/255,b/255,a/255)

application.development_mode = False
app = Ursina(title="FOOTBALL LEGACY | Player Career", borderless=False,
             fullscreen=False, size=(1600,900), development_mode=False)
window.title = "FOOTBALL LEGACY | Player Career"
window.color = rgb(10, 14, 20)
window.exit_button.visible = False
window.fps_counter.enabled = False
application.asset_folder = Path(__file__).parent
camera.position=(0,18,-32); camera.rotation_x=28
system_font = Path('C:/Windows/Fonts/malgun.ttf')
if system_font.exists():
    application.fonts_folder = system_font.parent
    Text.default_font = system_font.name

career=Career.load()
ui=[]
menu_world=[]
match=None
page=""
name_edit=False

def clear_ui():
    global ui
    for item in ui:
        try: destroy(item)
        except Exception: pass
    ui=[]

def clear_menu_world():
    global menu_world
    for item in menu_world:
        try: destroy(item)
        except Exception: pass
    menu_world=[]

def show_home():
    global page
    page="home"; clear_ui(); clear_menu_world()
    menu_world.append(Sky())
    menu_world.append(Entity(model='plane',scale=(52,1,74),texture='assets/grass_pitch.png',color=color.white))
    menu_world.append(Entity(light=DirectionalLight(color=rgba(185,175,155,255)),rotation=(48,-32,0)))
    menu_world.append(Entity(light=AmbientLight(color=rgba(50,62,78,255))))
    white=rgb(232,240,234)
    for x,z,sx,sz in [(0,-28,36,.08),(0,28,36,.08),(-18,0,.08,56),(18,0,.08,56),(0,0,36,.06)]:
        menu_world.append(Entity(model='cube',position=(x,.035,z),scale=(sx,.025,sz),color=white))
    for i in range(48):
        a0=2*math.pi*i/48; a1=2*math.pi*(i+1)/48
        x0,z0=8*math.cos(a0),8*math.sin(a0); x1,z1=8*math.cos(a1),8*math.sin(a1)
        dx,dz=x1-x0,z1-z0
        menu_world.append(Entity(model='cube',position=((x0+x1)/2,.04,(z0+z1)/2),scale=(.06,.025,math.hypot(dx,dz)),rotation_y=math.degrees(math.atan2(dx,dz)),color=white))
    # Stadium preview: stepped stands, perimeter LEDs and a small player lineup.
    for side in (-1,1):
        for row in range(4):
            menu_world.append(Entity(model='cube',position=(side*(20+row*1.6),2+row*.9,0),scale=(1.8,.8,68),color=rgb(38+row*4,45+row*4,56+row*4)))
            for seat in range(26):
                col=random.choice([rgb(70,94,119),rgb(181,178,161),rgb(121,58,62),rgb(75,120,87)])
                menu_world.append(Entity(model='cube',position=(side*(18.7+row*1.6),3+row*.9,-31+seat*2.45),scale=(.34,.58,.30),color=col))
    for sign in (-1,1):
        menu_world.append(Entity(model='cube',position=(0,2.4,sign*36),scale=(44,4,.7),color=rgb(24,35,43)))
    # Highlight a playable three-dimensional footballer and teammates on the pitch.
    preview_kit=rgb(*career.data.get('kit_color',[45,145,230]))
    skin=rgb(*career.data.get('skin_color',[220,177,143]))
    for pos,kit in [((5,0,1),preview_kit),((10,0,7),rgb(228,228,216)),((1,0,10),rgb(228,228,216)),((13,0,-5),rgb(212,65,62))]:
        menu_world.append(humanoid(pos,kit,7,skin,False))
    menu_world.append(Entity(model='sphere',position=(5,.34,3.1),scale=.34,color=color.white))
    camera.position=(0,15,-38); camera.look_at(Vec3(5,2,5)); camera.fov=62
    panel((-.43,-.02),(.82,.88),rgba(9,15,21,232))
    panel((-.82,-.02),(.014,.88),rgb(180,242,115))
    label('FOOTBALL',(-.76,.28),1.08,rgb(175,235,119))
    label('LEGACY',(-.76,.13),2.05,color.white)
    label('나만의 선수로, 나만의 커리어를.',(-.76,.04),.80,rgb(198,209,214))
    label('커리어 · 성장 · 직접 조작 3D 경기',(-.76,-.04),.70,rgb(140,160,169))
    if career.data.get('created'):
        label(f"{career.data['name']}  |  {career.data['team']}  |  OVR {career.overall}",(-.76,-.15),.75,rgb(180,242,115))
        button('커리어 이어하기',(-.60,-.29),(.46,.075),dashboard)
        button('선수 프로필',(-.60,-.39),(.46,.06),creation)
    else:
        button('선수 커리어 시작',(-.60,-.29),(.46,.075),creation)
    label('WASD 이동   ·   Space 슈팅   ·   E 패스',(-.76,-.39),.64,rgb(170,184,191))
    label('PYTHON  /  URSINA  /  3D PLAYER CAREER',(-.76,-.45),.48,rgb(105,125,136))

def label(text,pos,scale=1,color_value=color.white,origin=(-.5,0),background=False):
    item=Text(text=text,position=pos,scale=scale,color=color_value,origin=origin,background=background)
    ui.append(item); return item

def panel(pos,scale,fill=None):
    item=Entity(parent=camera.ui,model='quad',position=(pos[0],pos[1],.12),scale=scale,
                color=fill or rgba(19,28,36,242))
    ui.append(item); return item

def button(text,pos,scale=(.24,.055),callback=None):
    b=Button(text=text,position=pos,scale=scale,color=rgb(42,51,61),highlight_color=rgb(68,85,92),text_color=color.white)
    b.text_size=0.8
    b.on_click=callback
    ui.append(b); return b

def header(title,subtitle=""):
    panel((0,.44),(1.74,.12),rgba(16,24,31,255))
    panel((-.84,.44),(.012,.12),rgb(180,242,115))
    label("FOOTBALL LEGACY",(-.78,.45),1.0,rgb(180,242,115))
    label(title,(-.78,.31),1.65,color.white)
    if subtitle: label(subtitle,(-.78,.24),.78,rgb(160,174,184))

def dashboard():
    global page
    page="dashboard"; clear_ui(); d=career.data
    panel((-.47,-.09),(.80,.78))
    panel((.47,-.09),(.80,.78))
    stage="유소년" if d['age'] < 18 else "프로"
    header("커리어 허브",f"{stage}  ·  시즌 {d['season']}  ·  {d['day']}일차  ·  {d['team']}")
    label(f"{d['name']}   {d['position']}   OVR {career.overall}",(-.82,.10),1.25,color.white)
    label(f"나이 {d['age']}  |  {d['nationality']}  |  {d['height']}cm / {d['weight']}kg  |  {d['foot']}",(-.82,.035),.82,rgb(190,199,205))
    label(f"컨디션 {d['condition']}   체력 {d['energy']}   피로 {d['fatigue']}   감독 신뢰도 {d['trust']}",(-.82,-.03),.9,rgb(180,242,115))
    label("능력치",(-.82,-.14),1.0,color.white)
    for i,(name,value) in enumerate(d['stats'].items()):
        y=-.18-i*.046
        label(f"{name:<4} {value:>2}",(-.80,y),.72,rgb(210,220,222))
        bgbar=Entity(parent=camera.ui,model='quad',position=(-.35,y-.012),scale=(.34,.014),color=rgb(46,57,62))
        fgbar=Entity(parent=camera.ui,model='quad',position=(-.35-.17+max(.01,value/100*.34)/2,y-.012),scale=(max(.01,value/100*.34),.014),color=rgb(180,242,115))
        ui.extend([bgbar,fgbar])
    label(f"출전 {d['matches']}   득점 {d['goals']}   도움 {d['assists']}   평균 평점 {(d['rating_sum']/max(1,d['matches'])):.1f}",(.2,.10),.85,color.white)
    label(f"연봉 ₩{d['money']:,}   계약 {d['contract']}년   레벨 {d['level']} ({d['xp']} XP)",(.2,.035),.78,rgb(185,198,205))
    # All actions are functional; after five actions the calendar advances.
    acts=[("훈련: 슈팅","슈팅 훈련"),("훈련: 패스","패스 훈련"),("훈련: 드리블","드리블 훈련"),("팀 훈련","팀 훈련"),("휴식","휴식")]
    for i,(title,kind) in enumerate(acts):
        x=.25+(i%2)*.29; y=-.12-(i//2)*.085
        button(title,(x,y),(.25,.055),lambda k=kind:do_action(k))
    label(f"오늘 남은 행동: {5-d['actions']}회",(.20,-.36),.78,rgb(180,242,115))
    button("경기 입장  ▶",(.69,-.27),(.27,.08),start_match)
    button("선수 프로필 수정",(.57,-.38),(.25,.055),creation)
    button("메인 메뉴",(.78,-.38),(.18,.055),show_home)
    button("저장",(.54,-.44),(.18,.055),save_career)
    button("이적 시장",(.77,-.44),(.20,.055),transfer_market)

def do_action(kind):
    toast=career.action(kind); career.save(); dashboard(); label(toast,(-.82,-.43),.74,rgb(180,242,115))

def save_career():
    career.save(); dashboard(); label("저장 완료",(-.82,-.43),.75,rgb(180,242,115))

def transfer_market():
    global page
    page="market"; clear_ui(); d=career.data
    panel((0,-.06),(1.72,.80))
    header("이적 시장", "선수 평점과 감독 신뢰도가 높을수록 상위 구단의 제안을 받을 수 있습니다.")
    label(f"현재 구단: {d['team']}   OVR {career.overall}   신뢰도 {d['trust']}",(-.82,.12),.9,rgb(180,242,115))
    for i,team in enumerate(TEAMS):
        y=.02-i*.09
        power=[64,69,66,62,73][i]
        button(f"{team}   전력 {power}   {'현재 소속' if team==d['team'] else '입단 제안 보기'}",(0,y),(.70,.062),lambda t=team,p=power:sign_team(t,p))
    button("계약 연장 / 협상",(-.42,-.42),(.34,.065),renew_contract)
    button("커리어 허브",(.42,-.42),(.30,.065),dashboard)

def sign_team(team,power):
    if team==career.data['team']:
        transfer_market(); label("이미 소속된 구단입니다.",(0,-.40),.75,rgb(180,242,115)); return
    if career.overall < power-8 and career.data['trust'] < 65:
        transfer_market(); label("현재 평점과 감독 신뢰도로는 제안을 받기 어렵습니다.",(0,-.40),.72,rgb(255,153,136)); return
    career.data['team']=team
    career.data['contract']=2
    career.data['money']+=800
    career.data['trust']=max(35,career.data['trust']-8)
    career.save(); dashboard(); label(f"{team} 입단 완료 · 계약 2년",(-.82,-.43),.75,rgb(180,242,115))

def renew_contract():
    career.data['contract']=min(5,career.data['contract']+2)
    career.data['money']+=500+career.data['trust']*8
    career.save(); transfer_market(); label("새 계약을 체결했습니다.",(0,-.40),.78,rgb(180,242,115))

def creation():
    global page
    page="creation"; clear_ui(); d=career.data
    panel((0,-.06),(1.72,.80))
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
    label("외형과 유니폼 색상은 경기 중 3D 선수 모델에 적용됩니다.",(-.65,-.35),.72,rgb(170,185,190))
    button(f"랜덤 설정 ({d['random_uses']}/8)",(-.38,-.42),(.28,.065),randomize)
    button("완료하고 저장",(.20,-.42),(.28,.065),finish_creation)
    button("메인 메뉴",(.65,-.42),(.22,.065),show_home)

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
    clear_ui(); clear_menu_world(); page="match"; mouse.locked=True
    match=Match(app,career,show_result)

def show_result(result):
    global page
    if match: match.destroy()
    mouse.locked=False; page="result"; clear_ui()
    panel((0,-.05),(1.5,.68))
    header("경기 종료",f"{career.data['team']}  {result['score']}  {result['opponent']}")
    label(f"경기 평점   {result['rating']:.1f}",(-.82,.08),1.3,rgb(180,242,115))
    label(f"득점 {result['goals']}  ·  도움 {result['assists']}  ·  슈팅 {match.shots if match else 0}",(-.82,-.02),.9,color.white)
    label(f"감독 신뢰도 {career.data['trust']}  |  시즌 기록 {career.data['matches']}경기 {career.data['goals']}골",(-.82,-.12),.85,rgb(185,198,205))
    button("커리어 허브로",(-.65,-.34),(.3,.07),dashboard)
    button("다음 경기",(-.25,-.34),(.3,.07),start_match)
    button("메인 메뉴",(.18,-.34),(.28,.07),show_home)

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
            Entity(parent=match.controlled['entity'],model='circle',color=rgba(220,255,150,150),rotation_x=90,scale=1,y=.03)
        return
    if page=="creation" and name_edit:
        if key=="enter": name_edit=False
        elif key=="backspace": career.data['name']=career.data['name'][:-1]
        elif len(key)==1 and key.isprintable() and len(career.data['name'])<18: career.data['name']+=key
        creation()

show_home()

def update():
    if page=="match" and match: match.update()

app.run()
