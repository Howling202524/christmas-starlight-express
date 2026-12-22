"""Render the optional carriage shot and its per-frame photo-plane projections."""
from pathlib import Path
import json
import math
import sys
import subprocess
import numpy as np
from PIL import Image, ImageFilter
from geo import Mesh, v, X, Y, Z, O, rx, ry, rz, GOLD, PALE, BRASS, MERLOT, METAL, ENAMEL, FIR, RED, smooth
from tree import bow, bell
from render import Renderer, model, persp
from transforms import trainpoint, phase
from cinema import look, track

PIVOT = v(-.359, .885, .462)
DROP = .33
RADIUS = .146
FACE = .029
FIRST, END = 75, 169
AXIS = rx(math.pi/2)


def bracket():
    mesh = Mesh()
    for side in (-1, 1):
        foot = PIVOT + X*.115*side
        mesh.line(foot-Z*.241, foot, .013, BRASS, METAL)
        mesh.line(foot-Z*.218-Y*.119, foot-Z*.018, .007, GOLD, METAL)
        mesh.ball(foot, .019, PALE, METAL)
        mesh.ring(foot-Z*.065, .014, .004, GOLD, METAL, ori=AXIS)
    mesh.line(PIVOT-X*.158, PIVOT+X*.158, .01, GOLD, METAL)
    for side in (-1, 1):
        mesh.ball(PIVOT+X*.158*side, .017, PALE, METAL)
    return mesh


def pendant():
    mesh = Mesh()
    mesh.cyl(O, .189, .038, MERLOT, ENAMEL, 96, AXIS, .006)
    for radius, width, depth, finish in [
            (.189,.009,.009,BRASS), (.183,.005,.019,PALE),
            (.154,.009,.023,GOLD), (.145,.003,.029,PALE)]:
        mesh.ring(Z*depth, radius, width, finish, METAL, 96, 10, AXIS)
    for i in range(64):
        rotation = rz(math.tau*i/64)
        center = rotation @ (Y*.169+Z*.022)
        mesh.ball(center, (.015,.006,.006), FIR if i%2 else '27835f',
                  ENAMEL, rotation @ rz(.48), n=9)
        if i%4 == 0:
            mesh.ball(center+Z*.006, .0075, RED if i%8 else PALE, METAL, n=10)
    bow(mesh, Y*.219+Z*.039, .108, np.eye(3))
    for side in (-1,1):
        mesh.ring(v(.047*side,-.194,0),.013,.0036,PALE,METAL,ori=AXIS)
    return mesh


def chain():
    mesh = Mesh()
    for i in range(12):
        orientation = ry(.26 if i%2 else 1.32) @ AXIS
        mesh.ring(-Y*.0158*i,.011,.0034,GOLD,METAL,18,7,orientation)
    return mesh


def pose(t):
    roll = .098*math.sin(5.9*t) + .016*math.sin(12.6*t)
    swing = -.087 + .068*math.sin(6.7*t+.48)
    return rx(swing) @ rz(roll)


# Eye and target in locomotive coordinates, then vertical FOV and camera roll.
dolly = track([
    [2.5,-.69,.164,1.14,-.30,.186,.23,54,-.115],
    [2.86,-.585,.335,1.58,-.327,.394,.31,53,-.064],
    [3.23,-.461,.531,1.57,-.343,.593,.39,52,-.027],
    [3.8,-.377,.594,1.49,-.359,.558,.51,48,0],
    [4.31,-.322,.59,1.44,-.359,.555,.51,47,.009],
    [4.87,-.264,.594,1.49,-.359,.56,.51,48,.015],
    [5.24,-.026,.75,1.88,-.29,.63,.38,52,.024],
    [5.65,.344,1.37,2.24,-.048,1.01,.16,54,.03],
])


class Carriage(Renderer):
    def __init__(self, width, height):
        super().__init__(width, height)
        chime = Mesh()
        bell(chime, -Y*.023, .044, np.eye(3))
        for name, mesh in [('bracket',bracket()), ('pendant',pendant()), ('chain',chain()), ('chime',chime)]:
            vertices, indices = mesh.arrays()
            vb, ib = self.c.buffer(vertices), self.c.buffer(indices)
            layout = (vb,'3f 3f 3f 2f 3f','vert','norm','col','tex','prop')
            self.items[name] = (self.c.vertex_array(self.obj,[layout],ib), None)

    def scene_objects(self,t,a):
        scene = super().scene_objects(t,a)
        mount = model(trainpoint(t,PIVOT),ry(phase(t)))
        frame = mount @ model(O,pose(t)) @ model(-Y*DROP)
        scene.extend([('bracket',mount @ model(-PIVOT)), ('pendant',frame)])
        for side in (-1,1):
            anchor = X*.115*side
            end = pose(t) @ (anchor-Y*.18)
            links = np.eye(3)
            links[:,1] = (anchor-end)/.18
            scene.append(('chain', mount @ model(anchor,links)))
            hinge = v(.047*side,-.204,0)
            angle = .23*math.sin(t*10+side)
            scene.append(('chime', frame @ model(hinge,rz(angle))))
        return scene

    def camera(self,t):
        if not FIRST <= round(t*30) < END:
            camera = super().camera(t)
            self.project(t,camera[0],camera[2])
            return camera
        shot = dolly(t)
        eye, target = trainpoint(t,shot[:3]), trainpoint(t,shot[3:6])
        fov, roll = shot[6:]
        if self.W > self.H:
            fov *= .76
        vp = persp(fov,self.W/self.H,.025,120) @ look(eye,target,rol=roll)
        distance = self.project(t,eye,vp)
        mix = smooth(2.59,3.16,t)
        focus = np.linalg.norm(eye-target)*(1-mix) + distance*mix
        return eye,target,vp,math.atan2(eye[0],eye[2]),(float(focus),1.65),1/math.tan(math.radians(fov/2))

    def project(self,t,eye,vp):
        mount = model(trainpoint(t,PIVOT),ry(phase(t)))
        frame = mount @ model(O,pose(t)) @ model(-Y*DROP)
        # Homogeneous transform from the unit photo square to normalized screen.
        plane = np.array([[2*RADIUS,0,-RADIUS],[0,-2*RADIUS,RADIUS],[0,0,FACE],[0,0,1]])
        clip = vp @ frame @ plane
        screen = np.array([[.5,0,0,.5],[0,-.5,0,.5],[0,0,0,1]]) @ clip
        to_eye = eye-frame[:3,3]
        facing = to_eye @ frame[:3,2]/np.linalg.norm(to_eye)
        self.projection = None
        if facing > .15 and screen[2,2] > .025:
            self.projection = (screen / screen[2,2]).round(7).flatten().tolist()
        return screen[2] @ v(.5,.5,1)

    def depth_map(self):
        return np.frombuffer(self.depth.read(),dtype='f4').reshape(self.H,self.W)

    def patch(self,t):
        # Capture only surfaces that pass the train and scenery depth test.
        self.capture = True
        raw = self.render(t)
        self.capture = False
        mask = self.pendant_mask
        if not mask.any():
            return None
        coverage = Image.fromarray(mask.astype('uint8')*255)
        x0,y0,x1,y1 = coverage.getbbox()
        rect = (max(0,x0-6),max(0,y0-6),min(self.W,x1+6),min(self.H,y1+6))
        alpha = coverage.crop(rect).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.1))
        image = Image.new('RGBA',(self.W,self.H))
        patch = Image.frombytes('RGB',(self.W,self.H),raw).crop(rect)
        patch.putalpha(alpha)
        image.paste(patch,rect)
        return image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def run(wide, test):
    folder = Path('carriage-wide' if wide else 'carriage-portrait')
    folder.mkdir(exist_ok=True)
    width, height = (1280,720) if wide else (720,1280)
    scene = Carriage(width*5//4,height*5//4)
    scene.caption = 0.
    projections = [None]*675
    blank = Image.new('RGBA',(width,height))
    for frame in ([45,124,300,520,585,674] if test else range(675)):
        t = frame/30
        image = None
        if frame < END:
            raw = scene.render(t)
            image = Image.frombytes('RGB',(scene.W,scene.H),raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        elif 225 <= frame < 366 or frame >= 420:
            image = scene.patch(t)
        if image is not None:
            projections[frame] = scene.projection
            image = image.resize((width,height),Image.Resampling.LANCZOS)
        else:
            image = blank
        image.convert('RGBA').save(folder/f'{frame}.png',compress_level=1)
        if test or frame%30==0:
            print(folder,frame,image.getbbox(),flush=True)
    if not test:
        (folder/'timeline.json').write_text(json.dumps(projections))
        pack(folder,wide,projections)
        poster_patch(wide)


def poster_patch(wide):
    import transforms
    global phase
    original = phase
    try:
        transforms.phase = phase = lambda t: .309
        scene = Carriage(2560,1440) if wide else Carriage(1440,2560)
        scene.caption = 0.
        overlay = scene.patch(19.386)
        prefix = 'wide' if wide else 'cine'
        save_cover(prefix,overlay,scene.projection)
    finally:
        transforms.phase = phase = original


def save_cover(prefix,overlay,projection):
    import base64
    import io
    data = io.BytesIO()
    overlay.save(data,format='PNG')
    payload = dict(image=base64.b64encode(data.getvalue()).decode(),plane=projection)
    Path(prefix+'-cover.bin').write_text(json.dumps(payload))


def pack(folder,wide,projections):
    prefix = 'wide' if wide else 'cine'
    Path(prefix+'-planes.bin').write_bytes(json.dumps(projections).encode())
    subprocess.run([
        'ffmpeg','-y','-loglevel','error','-i',prefix+'base.mp4',
        '-framerate','30','-start_number','0','-i',str(folder/'%d.png'),
        '-filter_complex','[0:v][1:v]overlay=repeatlast=0[film]','-map','[film]','-map','0:a','-c:a','copy',
        '-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','5100k','-bufsize','6400k','-pix_fmt','yuv420p',
        '-movflags','+faststart',prefix+'-pendant.mp4'
    ],check=True)


if __name__ == '__main__':
    if 'cover' in sys.argv:
        poster_patch('wide' in sys.argv)
    else:
        run('wide' in sys.argv,'test' in sys.argv)
