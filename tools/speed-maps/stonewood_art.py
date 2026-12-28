"""The painted dawn sky, wind-grown trees and stone inlay of Stonewood."""
import math
import os
import numpy as np
from PIL import Image

import mapforge as mf
from mapforge import noise
from mapforge.mesh import concat


def dawn_sky(filename, azimuth, elevation):
    """Two wind layers seen through the dome, with a disc aligned to the key."""
    w, h = 1536, 768
    az = (np.arange(w)[None, :] + .5) * (2 * np.pi / w)
    el = np.pi * (.5 - (np.arange(h)[:, None] + .5) / h)
    u, v, up = np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)
    sun, height = np.radians([azimuth, elevation])
    toward = u*np.sin(sun) + v*np.cos(sun)
    angle = np.arccos(np.clip(toward*np.cos(height) + up*np.sin(height), -1, 1))

    def mix(a, b, t):
        return np.asarray(a) + (np.asarray(b)-a)*np.clip(t, 0, 1)[..., None]

    horizon = mix([.84,.64,.65], [1,.76,.49], (toward+.6)/1.6)
    sky = mix(horizon, [.49,.58,.76], np.maximum(up,0)**.75 * 2.4)
    sky = mix(sky, [.16,.34,.57], np.maximum(up-.22,0)*1.35)
    distance = 1 / np.maximum(.11, .12+up)
    x, z = u*distance, v*distance
    cloud = noise.fbm2(x*1.2 + z*.7, z*2.6, 5, seed=983)
    feather = noise.fbm2(x*1.7-1, z*8.1+x, 4, seed=32)
    banks = np.clip((cloud + .38*feather - .04)*2.2,0,.85)
    banks *= np.clip(up*10,0,1) * np.clip((1.12-up)*2,0,1)
    vapour = mix([.70,.64,.71], [1,.86,.73], .48+toward*.30+cloud*.7)
    sky = mix(sky, vapour, banks)
    sky = mix(sky, [1,.77,.46], .55*np.exp(-angle/.18))
    sky = mix(sky, [1,.96,.79], np.clip((.026-angle)/.002,0,1))
    Image.fromarray((np.clip(sky,0,1)*255+.5).astype('uint8')).save(filename, quality=90)


LIGHT = not os.environ.get("COAT_PROOF")


def maple(height, seed, colour):
    """A leaning bole forks into unequal tiers of scalloped autumn canopy."""
    rng = np.random.default_rng(seed)
    profile = mf.circle_profile(1, 4)
    def branch(points, radii):
        return mf.sweep(profile, points, up=(0,0,1), scale=radii).box_uv()
    foliage = []
    n = 10 if height > 18 else 7
    tiers=[(.57,.26,.18),(.68,.23,.22),(.70,.26,.24),(.79,.19,.22),
           (.85,.17,.23),(.89,.14,.22),(.99,.04,.19)]
    if height<=18:
        tiers=[tiers[j] for j in (0,1,2,4,6)]
    spine_y=np.array([-.07,.31,.51,.74,.94])
    def centre(y):
        return np.array([np.interp(y,spine_y,[0,.02,-.035,.09,.12]),y,
                         np.interp(y,spine_y,[0,-.01,.025,.04,0])])
    nodes=np.unique(np.round(np.r_[spine_y,[y-.25 for y,_,_ in tiers]],5))
    widths=np.interp(nodes,spine_y,[.061,.039,.027,.016,.006])
    bole=branch([centre(y) for y in nodes],widths)
    wood=[bole]
    for i, (y, reach, radius) in enumerate(tiers):
        a = i*2.39 + rng.uniform(-.28,.28)
        endpoint = np.array([reach*math.cos(a)+.06,y,reach*math.sin(a)])
        attachment=y-.25
        start=centre(attachment)
        elbow=start+(endpoint-start)*[.56,.22,.56]
        fork=branch([start,elbow,endpoint],[.025,.019,.0075])
        # Carry a vertex of the new limb into the outside of the parent ring.
        # Sharing this knot gives the branch and bole one connected surface.
        j=int(np.argmin(abs(nodes-attachment)))
        ring=bole.P[j*5:j*5+4]
        distances=np.linalg.norm(fork.P[:4,None,:]-ring[None,:,:],axis=2)
        src,dst=np.unravel_index(np.argmin(distances),distances.shape)
        duplicates=np.linalg.norm(fork.P-fork.P[src],axis=1)<1e-6
        fork.P[duplicates]=ring[dst]
        wood.append(fork.recompute_normals(True))
        theta = np.arange(n)*(2*np.pi/n) + a
        r = radius*rng.uniform(.74,1.27,n)
        x, z = r*np.cos(theta), r*np.sin(theta)*.84
        rim = rng.uniform(-.048,.038,n) - .021*(np.arange(n)%2)
        points = [[-.016,-.124,.018]]
        for scale, offset in [(.79,-.078),(1,0),(.64,.106)]:
            points.extend(np.c_[x*scale+.19*offset, rim+offset+rng.uniform(-.022,.022,n), z*scale-.23*offset])
        points.append([.025,.167,-.033])
        rings = 2
        if LIGHT:                                                # same dice, one ring fewer: crowns are not solid
            points = points[:1] + points[1+n:]; rings = 1
        pts = np.array(points)
        faces = []
        for j in range(n):
            k = (j+1) % n
            faces += [(0,1+j,1+k)]
            for base in (1, 1+n)[:rings]:
                faces += [(base+j,base+j+n,base+k+n),(base+j,base+k+n,base+k)]
            faces += [(1+rings*n+j,len(pts)-1,1+rings*n+k)]
        faces = np.array(faces)
        for k, tri in enumerate(faces):
            p = pts[tri]
            if np.cross(p[1]-p[0],p[2]-p[0]) @ (p.mean(0)-[0,.015,0]) < 0:
                faces[k] = tri[::-1]
        leaf = mf.Mesh(pts, faces)
        leaf.box_uv()
        leaf.gradient(bottom=(.65,.41,.29),top=(1,1,.94))
        leaf.color(colour).jitter_color(.075,seed+i).move(*endpoint)
        foliage.append(leaf)
    return concat(wood).scale(height).box_uv(), concat(foliage).scale(height).box_uv()


def dial_floor(scene, x, y, z, patina, brass):
    """Flush radial inlays mark the public plaza and point out its two exits."""
    for ro, ri, mat in [(8.35,8.04,patina),(7.83,7.73,brass),(4.92,4.70,brass),(2.12,1.85,patina)]:
        scene.add(mf.ring(ro,ri,56).move(x,y,z),mat,collide=None,shadows=False)
    for i in range(16):
        a = i*math.pi/8
        outer = 7.58 if i%4==0 else 6.62 if i%2==0 else 5.72
        rz = [5.08,(outer+5.08)*.5,outer,(outer+5.08)*.5]
        rx = [0,.31 if i%2==0 else .14,0,-.31 if i%2==0 else -.14]
        rx, rz = np.array(rx), np.array(rz)
        p = np.column_stack((x+np.cos(a)*rx+np.sin(a)*rz,np.full(4,y),
                             z-np.sin(a)*rx+np.cos(a)*rz))
        scene.add(mf.Mesh(p,[(0,2,1),(0,3,2)]).double_sided(),brass if i%4==0 else patina,collide=None,shadows=False)


def fern_fronds(seed):
    """Pinnate woodland leaves, with open air between the opposite leaflets."""
    rng=np.random.default_rng(seed)
    pts=[]; faces=[]; colours=[]
    def panel(q, color):
        base=len(pts)
        pts.extend(q)
        colours.extend([color]*len(q))
        faces.extend((base,base+i,base+i+1) for i in range(1,len(q)-1))
    for i in range(4):
        a=i*math.pi/2+rng.uniform(-.38,.38)
        d=np.array([math.sin(a),0,math.cos(a)])
        side=np.array([d[2],0,-d[0]])
        length=rng.uniform(.65,1.15); height=rng.uniform(.48,.77)
        def stem(t):
            return d*(length*t)+[0,height*(2.5*t-1.65*t*t),0]
        panel([stem(0),stem(.52)+.025*side,stem(1),stem(.52)-.025*side],(.63,.74,.44))
        for j,t in enumerate((.29,.51,.72)):
            width=(1.15-t)*.29
            for sign in (-1,1):
                panel([stem(t-.07),stem(t+.16)+sign*width*side-[0,.06,0],stem(t+.095)],
                      (.49+.065*j,.62+.08*j,.28+.04*j))
    m=mf.Mesh(pts,faces)
    tri=m.P[m.I]
    down=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])[:,1]<0
    m.I[down]=m.I[down,::-1]
    m.C[:,:3]=colours
    return m.recompute_normals(True).box_uv()


def bake_sunlight(scene, dynamic_materials):
    """Bake the broad shadows once. Keep crisp close shadows for the masonry."""
    from mapforge.raycast import BVH
    to_sun=np.asarray(scene.env.sun_dir(),float)
    casting=[i for i in scene.items if i.visible and i.shadows]
    static=[]
    for item in casting:
        m=item.mesh
        long_axis=max(np.ptp(m.P[:,0]),np.ptp(m.P[:,2]))
        # Broad decks, low parapets and lintels cast legible silhouettes nearby.
        if scene.mats[item.mat].name not in dynamic_materials or long_axis<7:
            static.append(item.mesh)
            item.shadows=False
    tree=BVH(np.concatenate([m.P[m.I] for m in static]))
    for it in scene.items:
        if not it.visible: continue
        m=it.mesh
        # Front-facing vertices receive the directional key. Back-facing
        # surfaces already get their shade from the game's lighting model.
        use=m.N@to_sun>0
        if not use.any(): continue
        origins=m.P[use]+.16*m.N[use]+.12*to_sun
        rays=np.broadcast_to(to_sun,origins.shape)
        blocked=tree.occluded(origins,rays,160)
        shadow=np.flatnonzero(use)[blocked]
        m.C[shadow,:3]*=[.61,.68,.80]
