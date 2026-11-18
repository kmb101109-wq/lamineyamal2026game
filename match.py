"""Playable, asset-free 3D five-a-side match built with Ursina entities."""
from ursina import Entity, Vec3, color, Text, camera, held_keys, mouse, time, destroy, application, DirectionalLight, AmbientLight
import random, math

FIELD_W, FIELD_L = 36, 58
HOME = color.rgb(39, 132, 76)
AWAY = color.rgb(210, 58, 55)

def humanoid(position, kit, number, skin=None, controlled=False):
    root = Entity(position=position)
    Entity(parent=root, model='sphere', color=kit, scale=(.62, 1.05, .38), y=1.25)
    Entity(parent=root, model='sphere', color=skin or color.rgb(220, 177, 143), scale=.38, y=2.02)
    arms=[]
    for x in (-.37,.37):
        arms.append(Entity(parent=root, model='cube', color=color.white, scale=(.08,.48,.08), position=(x,1.28,0)))
    legs=[]
    for x in (-.18,.18):
        legs.append(Entity(parent=root, model='sphere', color=color.rgb(30,35,40), scale=(.18,.7,.2), position=(x,.54,0)))
        Entity(parent=root, model='cube', color=color.rgb(20,24,28), scale=(.2,.12,.38), position=(x,.12,.07))
    if controlled:
        Entity(parent=root, model='circle', color=color.rgba(220,255,150,150), rotation_x=90, scale=1.0, y=.03)
    root.legs, root.arms = legs, arms
    return root

class Match:
    def __init__(self, app, career):
        self.app, self.career = app, career
        self.entities=[]; self.players=[]; self.ball=None; self.active=True
        self.score=[0,0]; self.elapsed=0; self.goals=0; self.assists=0; self.shots=0
        self.opponent=random.choice(["부산 웨이브", "인천 블루윙", "수원 레드", "대전 시티"])
        self.kick_cooldown=0; self.switch=0; self.dribble=False
        self._build()

    def add(self, e): self.entities.append(e); return e

    def _build(self):
        self.add(Entity(model='plane', scale=(FIELD_W,1,FIELD_L), color=color.rgb(38,119,67), texture='white_cube', texture_scale=(8,12), collider='box'))
        self.add(Entity(light=DirectionalLight(color=color.rgba(255,244,220,170)), rotation=(48,-32,0)))
        self.add(Entity(light=AmbientLight(color=color.rgba(110,130,150,255))))
        # pitch markings
        def line(x,z,sx,sz): self.add(Entity(model='cube', position=(x,.025,z), scale=(sx,.025,sz), color=color.rgba(235,245,235,210)))
        line(0,-FIELD_L/2,FIELD_W,.08); line(0,FIELD_L/2,FIELD_W,.08); line(-FIELD_W/2,0,.08,FIELD_L); line(FIELD_W/2,0,.08,FIELD_L); line(0,0,FIELD_W,.06)
        self.add(Entity(model='circle', position=(0,.03,0), rotation_x=90, scale=9, color=color.rgba(235,245,235,170)))
        for z in (-FIELD_L/2,FIELD_L/2):
            # Open goal frame and visible net behind it.
            back_z=z + (.65 if z < 0 else -.65)
            self.add(Entity(model='cube',position=(0,1.25,back_z),scale=(8,.035,.035),color=color.rgb(225,235,231)))
            for x in (-4,4):
                self.add(Entity(model='cube',position=(x,1.25,z),scale=(.12,2.5,.12),color=color.rgb(240,245,240)))
            self.add(Entity(model='cube',position=(0,2.5,z),scale=(8,.12,.12),color=color.rgb(240,245,240)))
        for side in (-1,1):
            self.add(Entity(model='cube',position=(side*23,5,0),scale=(10,9,68),color=color.rgb(40,46,54)))
            for i in range(30):
                z=-28+i*1.9
                self.add(Entity(model='sphere',position=(side*random.uniform(18,27),random.uniform(3,8),z),scale=.23,color=random.choice([color.orange,color.azure,color.white,color.yellow])))
        self.players=[]
        for team in range(2):
            for i in range(5):
                if team==0:
                    x=(i-2)*5.4; z=-17 if i==0 else -6+(i%2)*8
                else:
                    x=(i-2)*5.4; z=17 if i==0 else 6-(i%2)*8
                home_kit=color.rgb(*self.career.data.get('kit_color',[45,145,230]))
                obj=humanoid((x,0,z),home_kit if team==0 else AWAY,i+1,
                             color.rgb(*self.career.data.get('skin_color',[220,177,143])),team==0 and i==1)
                self.players.append({"entity":obj,"team":team,"home":Vec3(x,0,z),"speed":random.uniform(3.1,4.0),"number":i})
        self.controlled=next(p for p in self.players if p["team"]==0 and p["number"]==1)
        self.ball=self.add(Entity(model='sphere',scale=.44,color=color.white,position=(0,.45,0),collider='sphere'))
        self.ball_velocity=Vec3(0,0,0); self.ball_owner=None; self.goal_pause=0
        self.hud=Text(parent=camera.ui,text='',position=(-.86,.46),scale=1.15,background=True)
        self.help=Text(parent=camera.ui,text='WASD 이동  Shift 질주  Space 슈팅  E 패스  Q 스루패스  C 드리블  F 태클  Tab 선수 전환  Esc 종료',position=(-.86,-.46),scale=.75,background=True)
        self.result_label=None
        camera.fov=78

    def _closest(self, team, point):
        candidates=[p for p in self.players if p['team']==team]
        return min(candidates,key=lambda p:(p['entity'].position- point).length())

    def _kick(self, kind):
        p=self.controlled; pos=p['entity'].position
        if self.kick_cooldown>0: return
        if (self.ball.position-pos).length()>2.5 and self.ball_owner is not p: return
        forward=Vec3(math.sin(p['entity'].rotation_y*math.pi/180),0,math.cos(p['entity'].rotation_y*math.pi/180))
        target=None
        if kind in ('pass','through'):
            teammates=[a for a in self.players if a['team']==0 and a is not p]
            target=max(teammates,key=lambda a:(a['entity'].position-pos).dot(forward)+random.uniform(-2,2))
            direction=(target['entity'].position-pos).normalized()
            if kind=='through': direction=(direction+forward*.5).normalized()
            self.assists += 0
        else:
            direction=(forward+Vec3((camera.forward.x)*.42,0,camera.forward.z*.2)).normalized()
            self.shots+=1
        power=22 if kind in ('pass','through') else 30+min(8,self.career.data['stats']['슈팅']*.06)
        self.ball_owner=None; self.ball_velocity=direction*power; self.ball_velocity.y=3.0 if kind=='shoot' else .7
        self.kick_cooldown=.55
        self.ball.position=pos+forward*1.1+Vec3(0,.5,0)

    def _goal(self, team):
        self.score[team]+=1; self.goal_pause=2.2
        if team==0: self.goals+=1
        self.ball.position=(0,.45,0); self.ball_velocity=Vec3(0,0,0); self.ball_owner=None

    def update(self):
        if not self.active: return
        dt=min(time.dt,.05); self.elapsed+=dt; self.kick_cooldown=max(0,self.kick_cooldown-dt)
        if self.goal_pause>0:
            self.goal_pause-=dt
        else: self._simulate(dt)
        # follow camera with mild mouse steering
        p=self.controlled['entity']; yaw=p.rotation_y
        if mouse.locked: p.rotation_y += mouse.velocity.x*95
        speed=self.controlled['speed']*(1.42 if held_keys['shift'] else 1)
        move=Vec3(held_keys['d']-held_keys['a'],0,held_keys['w']-held_keys['s'])
        if move.length()>0:
            move=move.normalized()
            # WASD follows the player's facing direction so the mouse steers movement.
            yaw_rad=p.rotation_y*math.pi/180
            forward=Vec3(math.sin(yaw_rad),0,math.cos(yaw_rad))
            right=Vec3(forward.z,0,-forward.x)
            move=right*move.x+forward*move.z
            p.position += move*speed*dt
            p.position=Vec3(max(-FIELD_W/2+1,min(FIELD_W/2-1,p.x)),0,max(-FIELD_L/2+1,min(FIELD_L/2-1,p.z)))
            if not mouse.locked: p.rotation_y=math.degrees(math.atan2(move.x,move.z))
        self.dribble=bool(held_keys['c'])
        if held_keys['space']: self._kick('shoot')
        if held_keys['e']: self._kick('pass')
        if held_keys['q']: self._kick('through')
        if held_keys['f']: self._tackle()
        self._camera()
        minute=min(90,int(self.elapsed))
        self.hud.text=f"{self.career.data['team']}  {self.score[0]} : {self.score[1]}  {self.opponent}\n{minute:02d}:{int((self.elapsed%1)*60):02d}   OVR {self.career.overall}   평점 {self._rating():.1f}"
        if self.elapsed>=90: self.finish()

    def _camera(self):
        p=self.controlled['entity']; forward=Vec3(math.sin(p.rotation_y*math.pi/180),0,math.cos(p.rotation_y*math.pi/180))
        desired=p.position-forward*10+Vec3(0,8,0)
        camera.position += (desired-camera.position)*min(1,time.dt*4)
        camera.look_at(p.position+forward*4+Vec3(0,1,0))

    def _simulate(self,dt):
        # Players close down the ball, retain shape when far away, and contest possession.
        for p in self.players:
            e=p['entity']
            swing=math.sin(time.time()*10+p['number']*1.7)*22
            moving=self.ball_owner is not p
            for limb in e.legs+e.arms:
                limb.rotation_x=swing if moving else 0
            if p is self.controlled: continue
            if p['number']==0:
                defend_z=-25 if p['team']==0 else 25
                ball_is_near=(self.ball.z < -12 if p['team']==0 else self.ball.z > 12)
                target=Vec3(max(-3.2,min(3.2,self.ball.x)) if ball_is_near else 0,0,defend_z)
            elif self.ball_owner is p: target=Vec3(0,0,27 if p['team']==0 else -27)
            elif self.ball_owner and self.ball_owner['team']==p['team']: target=p['home']
            else: target=self.ball.position if p['number']==1 or (not self.ball_owner and p['number']==random.Random(p['number']+int(self.elapsed)).randrange(2,5)) else p['home']
            delta=target-e.position; delta.y=0
            if delta.length()>.8:
                step=delta.normalized()*p['speed']*dt
                if step.length()>delta.length(): step=delta
                e.position+=step; e.rotation_y=math.degrees(math.atan2(delta.x,delta.z))
        if self.ball_owner:
            owner=self.ball_owner; e=owner['entity']
            if owner is self.controlled and self.dribble:
                f=Vec3(math.sin(e.rotation_y*math.pi/180),0,math.cos(e.rotation_y*math.pi/180))
                self.ball.position=e.position+f*1.0+Vec3(0,.43,0)
            elif owner is not self.controlled:
                direction=1 if owner['team']==0 else -1
                self.ball.position=e.position+Vec3(0,.45,direction*.8)
                if random.random()<dt*.20:
                    self.ball_owner=None; self.ball_velocity=Vec3(0,1,random.choice([-1,1])*17)
                elif (e.z>24 if owner['team']==0 else e.z< -24) and random.random()<dt*.24:
                    self._goal(owner['team'])
            else:
                self.ball.position=e.position+Vec3(0,.45,.8)
        else:
            self.ball_velocity.y-=9.8*dt; self.ball.position+=self.ball_velocity*dt
            if self.ball.y<.42: self.ball.y=.42; self.ball_velocity.y=abs(self.ball_velocity.y)*.48
            self.ball_velocity*=max(0,1-dt*.7)
            self.ball.x=max(-FIELD_W/2,min(FIELD_W/2,self.ball.x))
            if abs(self.ball.z)>FIELD_L/2:
                if abs(self.ball.x)<4 and abs(self.ball.z)<FIELD_L/2+1: self._goal(0 if self.ball.z>0 else 1)
                else: self.ball.z=math.copysign(FIELD_L/2,self.ball.z); self.ball_velocity.z*=-.55
            nearest=min(self.players,key=lambda a:(a['entity'].position-self.ball.position).length())
            if (nearest['entity'].position-self.ball.position).length()<1.55 and self.ball.y<2.6:
                self.ball_owner=nearest; self.ball_velocity=Vec3(0,0,0)

    def _tackle(self):
        p=self.controlled
        enemy=self._closest(1,self.ball.position)
        if (enemy['entity'].position-p['entity'].position).length()<2.3 and random.random()<.12+self.career.data['stats']['수비']/250:
            self.ball_owner=p

    def _rating(self): return min(10,5.8+self.goals*1.05+self.assists*.65+self.shots*.08)

    def finish(self):
        if not self.active:return
        self.active=False
        rating=round(self._rating(),1)
        result={"rating":rating,"goals":self.goals,"assists":self.assists,"opponent":self.opponent,"score":f"{self.score[0]}-{self.score[1]}"}
        self.career.record_match(result)
        self.app.show_result(result)

    def destroy(self):
        for e in self.entities:
            if e and not e == self.ball:
                try: destroy(e)
                except Exception: pass
        for p in self.players:
            try: destroy(p['entity'])
            except Exception: pass
        try: destroy(self.ball); destroy(self.hud); destroy(self.help)
        except Exception: pass
