"""Orthographic depth + surface-id renders of an N-space mesh in the NB3 view pixel grids (moderngl, EGL)."""
import numpy as np
import moderngl
import nb3_source as N

_ctx = []


def ctx():
    if not _ctx: _ctx.append(moderngl.create_standalone_context(backend='egl'))
    return _ctx[0]


VS = """#version 330
in vec3 in_pos; in float in_id;
uniform int view; uniform vec2 c0w; uniform float H; uniform float Y0; uniform float S; uniform float CX;
out float v_id; out float v_d;
void main(){
  float row = Y0 - in_pos.y / S; float col; float d;
  if(view==0){col = CX - in_pos.x / S; d = -in_pos.z;}
  else if(view==1){col = CX + in_pos.x / S; d = in_pos.z;}
  else if(view==2){col = CX - in_pos.z / S; d = in_pos.x;}
  else {col = CX - in_pos.z / S; d = -in_pos.x;}
  gl_Position = vec4((col - c0w.x) / c0w.y * 2.0 - 1.0, 1.0 - row / H * 2.0, d * 0.5, 1.0);
  v_id = in_id; v_d = d;
}"""
FS = """#version 330
in float v_id; in float v_d; out vec2 o;
void main(){ o = vec2(v_d, v_id); }"""

VIEW_INDEX = {'front': 0, 'back': 1, 'side': 2, 'rside': 3}
VIEW_THIRD = {'front': 0, 'back': 2, 'side': 1, 'rside': 1}


def render(view, P, T, ids, scale=1.0):
    """P (n,3) N-space, T (m,3) int, ids (n,) float. Returns depth (h,w) [inf = empty], id (h,w) [-1 empty], c0.
    Pixel grid = the view's third of the source image at `scale`."""
    c = ctx()
    c0, c1 = N.THIRDS[VIEW_THIRD[view]]
    w = int(round((c1 - c0) * scale)); h = int(round(N.H * scale))
    prog = c.program(vertex_shader=VS, fragment_shader=FS)
    prog['view'].value = VIEW_INDEX[view]; prog['c0w'].value = (c0, c1 - c0); prog['H'].value = N.H
    prog['Y0'].value = N.Y0; prog['S'].value = N.S
    prog['CX'].value = {'front': N.CX_FRONT, 'back': N.CX_BACK, 'side': N.CZ_SIDE, 'rside': N.CZ_SIDE}[view]
    vbo = c.buffer(np.concatenate([P.astype('f4'), ids.astype('f4')[:, None]], 1).tobytes())
    ibo = c.buffer(T.astype('i4').tobytes())
    vao = c.vertex_array(prog, [(vbo, '3f 1f', 'in_pos', 'in_id')], ibo)
    tex = c.texture((w, h), 2, dtype='f4'); dep = c.depth_texture((w, h))
    fbo = c.framebuffer([tex], dep)
    fbo.use(); fbo.clear(1e9, -1.0, 0, 0, depth=1.0)
    c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE)
    vao.render(moderngl.TRIANGLES)
    out = np.frombuffer(tex.read(), 'f4').reshape(h, w, 2)[::-1]
    for o in (vao, vbo, ibo, tex, dep, fbo, prog): o.release()
    d = out[..., 0].copy(); i = out[..., 1].copy()
    d[i < -.5] = np.inf
    return d, i, c0
