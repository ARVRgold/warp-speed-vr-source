#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>One foe or prop on the stage: plays clips, blends them, turns the head, hands the bones to the shader and knows where every named point is.</summary>
    internal sealed class PitRig
    {
        internal readonly PitModel Model; internal readonly Transform Root; internal readonly MeshRenderer Renderer;
        /// <summary>Furniture of a room that is not drawn is not drawn either.</summary>
        internal void Sight(PitFloor floor) { bool off = !floor.Seen(Renderer.bounds); if (Renderer.forceRenderingOff != off) Renderer.forceRenderingOff = off; }
        internal Action<string> Happened; // a clip's event (strike, fire, step, land, open, shut)
        readonly Quaternion[] turn, fromTurn; readonly Vector3[] place, scale, fromPlace, fromScale; readonly Matrix4x4[] world; // world: bones in the root's space
        readonly Vector4[] rows; readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        int baseClip = -1, action = -1, hurtClip; float baseTime, actionTime, actionRate = 1f, blend = 1f, blendSeconds = .12f, hurtTime = 9f, hurtSize; bool posed;
        float aimYaw, aimPitch; internal Vector3? LookAt; internal float Flash, Freeze, Burn, Swell = 1f, Steel, Wear; internal Color Light = new Color(.8f, .8f, .8f), Tint = Color.white; internal float Glow = 1f;
        Vector3 lag, lastPlace; bool lagged; float sleepTimer; /// <summary>A thing in a hand (0.5.1): nothing on it comes late. The lips of the T-SHIRT CANNON trailed 6 cm behind its barrel.</summary>
        internal bool Stiff;
        /// <summary>THE CROWD (0.5.0). Beat: beats of the music, then every loop keeps time with it (written at 120 a minute). Lent: somebody else draws these bones (PitCrowd). Awake: they are wanted every frame although this renderer is off. Fresh: posed in the last step.</summary>
        internal float Beat = -1f; internal bool Lent, Awake, Fresh; internal Vector4[] Rows { get { return rows; } }
        static readonly int IdBones = Shader.PropertyToID("_Bones"), IdLight = Shader.PropertyToID("_Light"), IdFx = Shader.PropertyToID("_Fx"), IdLag = Shader.PropertyToID("_Lag"), IdTint = Shader.PropertyToID("_Tint"), IdWear = Shader.PropertyToID("_Wear");

        internal PitRig(PitModel model, Transform parent, string name, int look = 0)
        {
            Model = model; var go = new GameObject(name); Root = go.transform; Root.SetParent(parent, false); go.AddComponent<MeshFilter>().sharedMesh = model.Mesh; Renderer = go.AddComponent<MeshRenderer>();
            Renderer.sharedMaterial = model.Look(look); Renderer.shadowCastingMode = ShadowCastingMode.Off; Renderer.receiveShadows = false; Renderer.lightProbeUsage = LightProbeUsage.Off; Renderer.reflectionProbeUsage = ReflectionProbeUsage.Off; Renderer.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
            Renderer.localBounds = model.Reach; int n = model.Bones.Length;
            turn = new Quaternion[n]; fromTurn = new Quaternion[n]; place = new Vector3[n]; scale = new Vector3[n]; fromPlace = new Vector3[n]; fromScale = new Vector3[n]; world = new Matrix4x4[n]; rows = new Vector4[PitModel.MaxBones * 3];
            hurtClip = model.Clip("hurt"); SetBase("idle", 0f); Step(0f);
        }

        internal string Action { get { return action < 0 ? null : Model.Clips[action].Name; } }
        internal int ActionIndex { get { return action; } }
        internal float ActionTime { get { return actionTime; } }
        internal float ActionLeft { get { return action < 0 ? 0f : Mathf.Max(0f, (Model.Clips[action].Seconds - actionTime) / Mathf.Max(.01f, actionRate)); } }
        internal bool Busy { get { return action >= 0; } }
        internal string Base { get { return baseClip < 0 ? null : Model.Clips[baseClip].Name; } }

        /// <summary>The loop underneath (idle, move, stun).</summary>
        internal void SetBase(string clip, float fade = .15f)
        {
            int c = Model.Clip(clip); if (c < 0 || c == baseClip) return; if (action < 0) From(fade); baseClip = c; baseTime = 0f;
        }
        /// <summary>A clip on top; when it ends the loop comes back, unless it holds its last pose.</summary>
        internal bool Play(string clip, float rate = 1f, bool hold = false, float at = 0f, float fade = .1f) { return Play(Model.Clip(clip), rate, hold, at, fade); }
        internal bool Play(int clip, float rate, bool hold, float at, float fade = .1f)
        {
            if (clip < 0 || clip >= Model.Clips.Length) return false; From(fade); action = clip; actionTime = Mathf.Max(0f, at); actionRate = rate; Hold = hold; fired = actionTime > 0f ? actionTime : -1f; return true;
        }
        internal bool Hold; float fired;
        internal void Release(float fade = .15f) { if (action < 0) return; From(fade); action = -1; }
        internal void Hurt(float size) { hurtTime = 0f; hurtSize = Mathf.Clamp(size, .2f, 1.3f); Flash = Mathf.Max(Flash, .3f + .4f * hurtSize); }
        void From(float seconds)
        {
            if (!posed || seconds <= 0f) { blend = 1f; return; }
            Array.Copy(turn, fromTurn, turn.Length); Array.Copy(place, fromPlace, place.Length); Array.Copy(scale, fromScale, scale.Length); blend = 0f; blendSeconds = seconds;
        }

        /// <summary>ground: meters this foe really moved since the last step (the walk follows the floor).</summary>
        internal void Step(float dt, float ground = 0f, bool draw = true)
        {
            var clips = Model.Clips; if (clips.Length == 0) return;
            if (baseClip >= 0) { var b = clips[baseClip]; baseTime += b.Name == "move" ? ground / Model.StrideLength * b.Seconds : dt; if (b.Loop && Beat >= 0f) baseTime = Mathf.Repeat(Beat * .5f, b.Seconds); else if (b.Loop) baseTime = Mathf.Repeat(baseTime, b.Seconds); else baseTime = Mathf.Min(baseTime, b.Seconds); }
            if (action >= 0)
            {
                var a = clips[action]; float before = actionTime; actionTime += dt * actionRate; if (a.Loop && Beat >= 0f) { float off = Mathf.Repeat(Beat * .5f - actionTime + a.Seconds * .5f, a.Seconds) - a.Seconds * .5f; actionTime = Mathf.Max(before, actionTime + off * Mathf.Min(1f, dt * 6f)); } Fire(a, before, actionTime);
                if (action >= 0 && ReferenceEquals(a, clips[action]) && actionTime >= a.Seconds)
                {
                    if (a.Loop) { actionTime -= a.Seconds; fired = -1f; Fire(a, -1f, actionTime); }
                    else if (Hold) actionTime = a.Seconds; else { From(.15f); action = -1; }
                }
            }
            hurtTime += dt; Flash = Mathf.MoveTowards(Flash, 0f, dt * 7f); blend = blendSeconds <= 0f ? 1f : Mathf.Min(1f, blend + dt / blendSeconds);
            Fresh = false; if (!draw && !Awake && (Lent || !Renderer.isVisible) && (sleepTimer += dt) < .1f) return; sleepTimer = 0f; Fresh = true;
            Pose(dt); Show(dt);
        }
        void Fire(PitClip clip, float before, float after)
        {
            if (Happened == null) return; float edge = fired < 0f ? -1f : before;
            foreach (var e in clip.Events) if (e.At > edge && e.At <= after) { Happened(e.Name); if (action < 0 || !ReferenceEquals(Model.Clips[action], clip)) return; }
            fired = after;
        }

        static void Sample(PitClip clip, float time, int bones, int b, out Quaternion q, out Vector3 p, out Vector3 s)
        {
            float f = Mathf.Clamp01(time / clip.Seconds) * (clip.Frames - 1); int i = Mathf.Min((int)f, clip.Frames - 2); float t = f - i; int at = i * bones + b, next = at + bones;
            q = Quaternion.Lerp(clip.Turn[at], clip.Turn[next], t); p = Vector3.LerpUnclamped(clip.Place[at], clip.Place[next], t); s = Vector3.LerpUnclamped(clip.Scale[at], clip.Scale[next], t);
        }

        /// <summary>This part is off for good (a broken lock, a lost hat), whatever clip plays. false brings it back.</summary>
        internal void Hide(string bone, bool off = true) { int b = System.Array.IndexOf(Model.Bones, bone); if (b < 0 || gone.Contains(b) == off) return; if (off) gone.Add(b); else gone.Remove(b); } readonly System.Collections.Generic.List<int> gone = new System.Collections.Generic.List<int>();
        void Pose(float dt)
        {
            int n = turn.Length; var clip = action >= 0 ? Model.Clips[action] : baseClip >= 0 ? Model.Clips[baseClip] : null; float time = action >= 0 ? actionTime : baseTime;
            PitClip hurt = hurtClip >= 0 && hurtTime < Model.Clips[hurtClip].Seconds ? Model.Clips[hurtClip] : null; float ease = blend * blend * (3f - 2f * blend);
            for (int b = 0; b < n; b++)
            {
                Quaternion q; Vector3 p, s; if (clip == null) { q = Model.RestTurn[b]; p = Model.RestPlace[b]; s = Vector3.one; } else Sample(clip, time, n, b, out q, out p, out s);
                if (ease < 1f) { q = Quaternion.Slerp(fromTurn[b], q, ease); p = Vector3.LerpUnclamped(fromPlace[b], p, ease); s = Vector3.LerpUnclamped(fromScale[b], s, ease); }
                turn[b] = q; place[b] = p; scale[b] = s;
            }
            posed = true;
            // The hurt clip is laid on top, so a hit shows without breaking what the foe is doing.
            // It fades out over its last third: a clip that does not end where it began must not jump back.
            float felt = hurt == null ? 0f : hurtSize * Mathf.SmoothStep(0f, 1f, (hurt.Seconds - hurtTime) / Mathf.Max(.05f, hurt.Seconds * .34f)) * Mathf.Clamp01(hurtTime / .03f);
            if (hurt != null) for (int b = 0; b < n; b++)
                {
                    Quaternion q; Vector3 p, s; Sample(hurt, hurtTime, n, b, out q, out p, out s);
                    turn[b] = turn[b] * Quaternion.SlerpUnclamped(Quaternion.identity, Quaternion.Inverse(hurt.Turn[b]) * q, felt); place[b] += (p - hurt.Place[b]) * felt; var h = hurt.Scale[b];
                    scale[b] = Vector3.Scale(scale[b], Vector3.LerpUnclamped(Vector3.one, new Vector3(s.x / Mathf.Max(.01f, h.x), s.y / Mathf.Max(.01f, h.y), s.z / Mathf.Max(.01f, h.z)), felt));
                }
            for (int i = 0; i < gone.Count; i++) scale[gone[i]] = Vector3.one * .0005f;
            Link(0);
            if (Model.AimBone >= 0) Aim(dt);
        }
        void Link(int from)
        {
            for (int b = from; b < turn.Length; b++) { var local = Matrix4x4.TRS(place[b], turn[b], scale[b]); int parent = Model.Parent[b]; world[b] = parent < 0 ? local : world[parent] * local; }
        }
        // The head follows the player: turned in the root's space around the bone, inside its limits.
        void Aim(float dt)
        {
            float yaw = 0f, pitch = 0f; int b = Model.AimBone;
            if (LookAt.HasValue)
            {
                var to = Root.InverseTransformPoint(LookAt.Value) - (Vector3)world[b].GetColumn(3); float flat = new Vector2(to.x, to.z).magnitude;
                if (flat > .05f) { yaw = Mathf.Clamp(Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg, -Model.MostYaw, Model.MostYaw); pitch = Mathf.Clamp(-Mathf.Atan2(to.y, flat) * Mathf.Rad2Deg, -Model.MostPitch, Model.MostPitch); if (to.z < 0f) yaw *= .5f; }
            }
            float k = 1f - Mathf.Exp(-9f * dt); aimYaw = Mathf.Lerp(aimYaw, yaw, k); aimPitch = Mathf.Lerp(aimPitch, pitch, k); if (Mathf.Abs(aimYaw) + Mathf.Abs(aimPitch) < .2f) return;
            int parent = Model.Parent[b]; var above = parent < 0 ? Quaternion.identity : world[parent].rotation; var extra = Quaternion.Euler(aimPitch, aimYaw, 0f);
            turn[b] = Quaternion.Inverse(above) * extra * above * turn[b]; Link(b);
        }

        void Show(float dt)
        {
            for (int b = 0; b < world.Length; b++) { var m = world[b] * Model.Unbind[b]; rows[b * 3] = m.GetRow(0); rows[b * 3 + 1] = m.GetRow(1); rows[b * 3 + 2] = m.GetRow(2); }
            // Strings, cloth and antennas come late: a spring behind the root.
            var at = Root.position; if (Stiff || !lagged || dt > .2f) { lagged = true; lag = Vector3.zero; } else { lag += (at - lastPlace) * .8f; lag = Vector3.ClampMagnitude(lag, .35f * Mathf.Max(.4f, Model.Size)); lag *= Mathf.Exp(-7f * dt); } lastPlace = at;
            if (Lent) return; var local = Root.InverseTransformVector(lag);
            block.SetVectorArray(IdBones, rows); block.SetVector(IdLight, new Vector4(Light.r, Light.g, Light.b, Glow)); block.SetVector(IdFx, new Vector4(Flash, Freeze, Burn, Swell)); block.SetVector(IdLag, new Vector4(-local.x, -local.y, -local.z, Time.time)); block.SetColor(IdTint, new Color(Tint.r, Tint.g, Tint.b, 1f - Steel)); block.SetVector(IdWear, new Vector4(Wear, 7.5f / Mathf.Max(.6f, Model.Size), 0f, 0f)); Renderer.SetPropertyBlock(block);
        }

        internal Matrix4x4 BoneMatrix(int bone) { return Root.localToWorldMatrix * world[bone]; }
        internal Vector3 Point(string name) { PitPoint p; return Model.Points.TryGetValue(name, out p) ? Root.TransformPoint(world[p.Bone].MultiplyPoint3x4(p.At)) : Root.TransformPoint(new Vector3(0, Model.Height * .6f, 0)); }
        internal bool TryPoint(string name, out Vector3 at) { bool ok = Model.Points.ContainsKey(name); at = Point(name); return ok; }
        internal Quaternion PointTurn(string name) { PitPoint p; return Model.Points.TryGetValue(name, out p) ? Root.rotation * world[p.Bone].rotation : Root.rotation; }
        internal void Dispose() { if (Root != null) UnityEngine.Object.Destroy(Root.gameObject); }
    }
}
#endif
