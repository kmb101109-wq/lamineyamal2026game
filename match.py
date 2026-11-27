"""Playable, asset-free 3D five-a-side match built with Ursina entities."""
from ursina import Entity, Vec3, color, Text, camera, held_keys, mouse, time, destroy, application, DirectionalLight, AmbientLight, Sky
import random, math

def rgb(r,g,b):
    """Build an Ursina RGB color from conventional 0-255 channels."""
    return color.rgb(r/255,g/255,b/255)

def rgba(r,g,b,a=255):
    """Convert familiar 0-255 channels before calling Ursina's normalized rgba()."""
    return color.rgba(r/255,g/255,b/255,a/255)

FIELD_W, FIELD_L = 36, 58
HOME = rgb(39, 132, 76)
AWAY = rgb(210, 58, 55)

def humanoid(position, kit, number, skin=None, controlled=False):
    root = Entity(position=position)
    skin=skin or rgb(220,177,143)
    Entity(parent=root, model='sphere', color=kit, scale=(.58,.88,.36), y=1.30)
    Entity(parent=root, model='sphere', color=kit, scale=(.19,.15,.39), y=1.76)
    Entity(parent=root, model='sphere', color=skin, scale=(.24,.28,.24), y=2.02)
    Entity(parent=root, model='sphere', color=rgb(42,31,27), scale=(.24,.10,.24), y=2.21)
    Entity(parent=root, model='sphere', color=rgb(31,39,45), scale=(.48,.38,.34), y=.78)
    trim=rgb(238,241,236)
    for stripe_x in (-.17,.17):
        Entity(parent=root,model='cube',color=trim,scale=(.055,.72,.025),position=(stripe_x,1.30,-.355))
    arms=[]
    for x in (-.37,.37):
        Entity(parent=root,model='sphere',color=kit,scale=(.16,.34,.16),position=(x,1.42,0))
        arms.append(Entity(parent=root, model='sphere', color=skin, scale=(.13,.34,.13), position=(x*1.12,1.08,0)))
    legs=[]
    for x in (-.18,.18):
        legs.append(Entity(parent=root, model='sphere', color=rgb(238,241,236), scale=(.13,.52,.15), position=(x,.40,0)))
        Entity(parent=root, model='cube', color=rgb(22,27,31), scale=(.22,.12,.40), position=(x,.12,.09))
    if controlled:
        Entity(parent=root, model='circle', color=rgba(220,255,150,150), rotation_x=90, scale=1.0, y=.03)
    root.legs, root.arms = legs, arms
    return root

class Match:
    def __init__(self, app, career, on_finish=None):
        self.app, self.career = app, career
        self.on_finish=on_finish
        self.entities=[]; self.players=[]; self.ball=None; self.active=True
        self.score=[0,0]; self.elapsed=0; self.goals=0; self.assists=0; self.shots=0
        self.opponent=random.choice(["부산 웨이브", "인천 블루윙", "수원 레드", "대전 시티"])
        self.kick_cooldown=0; self.switch=0; self.dribble=False
        self.stamina=float(career.data.get('energy',90))
        self._build()

    def add(self, e): self.entities.append(e); return e

    def _build(self):
        self.add(Sky())
        self.add(Entity(model='plane', scale=(FIELD_W,1,FIELD_L), color=color.white, texture='assets/grass_pitch.png', collider='box'))
        self.add(Entity(light=DirectionalLight(color=rgba(178,169,150,255)), rotation=(48,-32,0)))
        self.add(Entity(light=AmbientLight(color=rgba(52,67,82,255))))
        # Full-size field markings: touch lines, center ring, and penalty areas.
        self._line(-FIELD_W/2,-FIELD_L/2,FIELD_W/2,-FIELD_L/2)
        self._line(-FIELD_W/2,FIELD_L/2,FIELD_W/2,FIELD_L/2)
        self._line(-FIELD_W/2,-FIELD_L/2,-FIELD_W/2,FIELD_L/2)
        self._line(FIELD_W/2,-FIELD_L/2,FIELD_W/2,FIELD_L/2)
        self._line(-FIELD_W/2,0,FIELD_W/2,0)
        self._circle_line(8.5)
        self.add(Entity(model='sphere', position=(0,.05,0), scale=.16, color=color.white))
        for sign in (-1,1):
            end=sign*FIELD_L/2
            for half,depth in ((11.5,8.0),(6.2,3.6)):
                inner=end-sign*depth
                self._line(-half,end,-half,inner); self._line(half,end,half,inner)
                self._line(-half,inner,half,inner)
            spot_z=end-sign*8.0
            self.add(Entity(model='sphere',position=(0,.05,spot_z),scale=.16,color=color.white))
            self._circle_arc(9.15,0,spot_z,sign)
        for x in (-FIELD_W/2+.8,FIELD_W/2-.8):
            for z in (-FIELD_L/2+.8,FIELD_L/2-.8):
                self.add(Entity(model='cube',position=(x,.5,z),scale=(.06,1,.06),color=color.white))
                self.add(Entity(model='cube',position=(x,.87,z),scale=(.38,.18,.05),color=rgb(232,190,70)))
        for z in (-FIELD_L/2,FIELD_L/2):
            # Open goal frame and visible net behind it.
            back_z=z + (.65 if z < 0 else -.65)
            self.add(Entity(model='cube',position=(0,1.25,back_z),scale=(8,.035,.035),color=rgb(225,235,231)))
            for x in (-4,4):
                self.add(Entity(model='cube',position=(x,1.25,z),scale=(.12,2.5,.12),color=rgb(240,245,240)))
            self.add(Entity(model='cube',position=(0,2.5,z),scale=(8,.12,.12),color=rgb(240,245,240)))
            for x in range(-4,5):
                self.add(Entity(model='cube',position=(x,1.25,back_z),scale=(.025,2.45,.025),color=rgba(220,235,232,175)))
            for y in (.45,1.0,1.55,2.1):
                self.add(Entity(model='cube',position=(0,y,back_z),scale=(8,.025,.025),color=rgba(220,235,232,175)))
        self._build_stands()
        self.players=[]
        for team in range(2):
            for i in range(5):
                if team==0:
                    x=(i-2)*5.4; z=-17 if i==0 else -6+(i%2)*8
                else:
                    x=(i-2)*5.4; z=17 if i==0 else 6-(i%2)*8
                home_kit=rgb(*self.career.data.get('kit_color',[45,145,230]))
                obj=humanoid((x,0,z),home_kit if team==0 else AWAY,i+1,
                             rgb(*self.career.data.get('skin_color',[220,177,143])),team==0 and i==1)
                self.players.append({"entity":obj,"team":team,"home":Vec3(x,0,z),"speed":random.uniform(3.1,4.0),"number":i})
        self.controlled=next(p for p in self.players if p["team"]==0 and p["number"]==1)
        self.ball=self.add(Entity(model='sphere',scale=.44,color=color.white,position=(0,.45,0),collider='sphere'))
        for angle in (0,120,240):
            a=math.radians(angle)
            patch=Entity(parent=self.ball,model='sphere',scale=(.12,.035,.12),position=(math.sin(a)*.30,.04,math.cos(a)*.30),color=rgb(27,31,34))
            self.add(patch)
        self.ball_velocity=Vec3(0,0,0); self.ball_owner=None; self.goal_pause=0
        self.score_panel=Entity(parent=camera.ui,model='quad',position=(0,.43,.12),scale=(.78,.13),color=rgba(11,18,24,238))
        self.scoreboard=Text(parent=camera.ui,text='',origin=(0,0),position=(0,.43),scale=.95,color=color.white)
        self.hud=Text(parent=camera.ui,text='',origin=(-.5,0),position=(-.84,.32),scale=.72,color=color.white,background=True)
        self.help_panel=Entity(parent=camera.ui,model='quad',position=(0,-.44,.12),scale=(1.74,.075),color=rgba(11,18,24,220))
        self.help=Text(parent=camera.ui,text='WASD 이동    SHIFT 질주    SPACE 슈팅    E 패스    Q 스루패스    C 드리블    F 태클    TAB 선수 전환    ESC 종료',origin=(0,0),position=(0,-.44),scale=.58,color=rgb(225,232,236))
        self.banner=Text(parent=camera.ui,text='',origin=(0,0),position=(0,.1),scale=3,color=rgb(224,255,148))
        self.result_label=None
        camera.fov=78

    def _line(self,x1,z1,x2,z2,width=.075,y=.035):
        dx,dz=x2-x1,z2-z1
        angle=math.degrees(math.atan2(dx,dz))
        return self.add(Entity(model='cube',position=((x1+x2)/2,y,(z1+z2)/2),scale=(width,.025,math.hypot(dx,dz)),rotation_y=angle,color=rgb(231,241,232)))

    def _circle_line(self,radius):
        points=64
        for i in range(points):
            a0=2*math.pi*i/points; a1=2*math.pi*(i+1)/points
            self._line(radius*math.cos(a0),radius*math.sin(a0),radius*math.cos(a1),radius*math.sin(a1),width=.065)

    def _circle_arc(self,radius,cx,cz,goal_side):
        points=48
        for i in range(points):
            a0=2*math.pi*i/points; a1=2*math.pi*(i+1)/points
            x0,z0=cx+radius*math.cos(a0),cz+radius*math.sin(a0)
            x1,z1=cx+radius*math.cos(a1),cz+radius*math.sin(a1)
            # Only retain the outward facing D in front of the penalty-area line.
            keep=(z0<cz and z1<cz) if goal_side>0 else (z0>cz and z1>cz)
            if keep: self._line(x0,z0,x1,z1,width=.06)

    def _build_stands(self):
        seat_colors=[rgb(83,94,110),rgb(116,58,64),rgb(61,93,118),rgb(196,190,169),rgb(72,119,89)]
        for side in (-1,1):
            for row in range(5):
                x=side*(20.4+row*1.45); y=2.2+row
                self.add(Entity(model='cube',position=(x,y,0),scale=(1.55,.9,63),color=rgb(47+row*3,53+row*3,63+row*3)))
                for seat in range(27):
                    z=-29+seat*2.2+random.uniform(-.3,.3)
                    self.add(Entity(model='cube',position=(x-side*.55,y+.6,z),scale=(.34,.62,.30),color=random.choice(seat_colors)))
        for side in (-1,1):
            for row in range(4):
                z=side*(31.8+row*1.45); y=1.8+row*.95
                self.add(Entity(model='cube',position=(0,y,z),scale=(40,.8,1.55),color=rgb(48+row*3,54+row*3,64+row*3)))
                for seat in range(17):
                    x=-18+seat*2.25+random.uniform(-.25,.25)
                    self.add(Entity(model='cube',position=(x,y+.55,z-side*.45),scale=(.34,.6,.3),color=random.choice(seat_colors)))
        for x in (-25,25):
            for z in (-30,30):
                self.add(Entity(model='cube',position=(x,8,z),scale=(.28,16,.28),color=rgb(61,69,77)))
                self.add(Entity(model='cube',position=(x,16,z),scale=(4,.35,.8),color=rgb(255,236,177)))
        for side in (-1,1):
            self.add(Entity(model='cube',position=(side*24,10,0),scale=(.7,.35,66),color=rgb(58,64,73)))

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
        self.banner.text='GOAL!'
        self.banner.color=rgb(224,255,148) if team==0 else rgb(255,145,133)
        self.ball.position=(0,.45,0); self.ball_velocity=Vec3(0,0,0); self.ball_owner=None

    def update(self):
        if not self.active: return
        dt=min(time.dt,.05); self.elapsed+=dt; self.kick_cooldown=max(0,self.kick_cooldown-dt)
        if self.goal_pause>0:
            self.goal_pause-=dt
            if self.goal_pause<.35: self.banner.text=''
        else: self._simulate(dt)
        # follow camera with mild mouse steering
        p=self.controlled['entity']; yaw=p.rotation_y
        if mouse.locked: p.rotation_y += mouse.velocity.x*95
        sprinting=bool(held_keys['shift'])
        if sprinting and self.stamina>0: self.stamina=max(0,self.stamina-dt*1.15)
        else: self.stamina=min(float(self.career.data.get('energy',90)),self.stamina+dt*.22)
        energy_scale=.76+.24*(self.stamina/100)
        speed=self.controlled['speed']*energy_scale*(1.38 if sprinting and self.stamina>0 else 1)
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
        self.scoreboard.text=f"{self.career.data['team']}     {self.score[0]}  —  {self.score[1]}     {self.opponent}     {minute:02d}:{int((self.elapsed%1)*60):02d}"
        self.hud.text=f"{self.career.data['name']}  ·  {self.controlled['number']+1}번\n체력  {int(self.stamina)}     평점  {self._rating():.1f}"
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
            self.ball.rotation_x+=self.ball_velocity.z*dt*22
            self.ball.rotation_z-=self.ball_velocity.x*dt*22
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
        if self.on_finish:
            self.on_finish(result)

    def destroy(self):
        for e in self.entities:
            if e and not e == self.ball:
                try: destroy(e)
                except Exception: pass
        for p in self.players:
            try: destroy(p['entity'])
            except Exception: pass
        try:
            destroy(self.ball); destroy(self.hud); destroy(self.help); destroy(self.banner)
            destroy(self.scoreboard); destroy(self.score_panel); destroy(self.help_panel)
        except Exception: pass
