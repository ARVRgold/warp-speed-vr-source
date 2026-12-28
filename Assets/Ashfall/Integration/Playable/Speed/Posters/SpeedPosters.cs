#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Posters that drop in front of you during play: point and pull the trigger to take one (you "shoot the one you
    /// want"), or press A for the first. Used by the race results (AGAIN), the ALL-NIGHTER's riffs, and tonight's cards.
    /// They hang on you, not on the map, so they work at 60 m/s; they never pause the game.
    /// </summary>
    public sealed class SpeedPosters : MonoBehaviour
    {
        public struct Card
        {
            public string Kicker, Title, Body, Stamp;
            public Color Tape;
            public Texture Art;
            /// <summary>The part of Art to show, and whether it is a cut-out on nothing (fitted) or a print (cropped).</summary>
            public Rect Uv; public bool Cutout;
            /// <summary>Art is the whole poster (512 x 768, with an empty band for the title and quiet paper for the body).</summary>
            public bool Full;
        }

        public const float Distance = 2.35f, Gap = .075f, ArmSeconds = .45f;
        const float PaperWidth = .60f, PaperHeight = .84f, FullWidth = .64f, FullHeight = .96f;
        float Width = PaperWidth, Height = PaperHeight;
        public static SpeedPosters Current { get; private set; }
        /// <summary>Posters are up: the trigger belongs to them.</summary>
        public static bool Open { get { return Current != null && !Current.taken; } }

        sealed class View { public Transform Root; public MeshRenderer Glow; public float Hover, Drop; public Quaternion Tilt; }

        R23VRRig rig; R23HandsWeapons hands;
        readonly List<View> views = new List<View>();
        Action<int> picked;
        Transform heading; TextMeshPro timer;
        Transform laser; MeshRenderer laserRenderer;
        Vector3 facing = Vector3.forward;
        float age, seconds, closeIn = -1f; int fallback, hover = -1, chosen = -1;
        bool taken, triggerHeld = true, buttonHeld = true;
        string takeSound = "riff_take", dealSound = "riff_deal";

        public int Count { get { return views.Count; } }
        public int Hovered { get { return hover; } }

        public static SpeedPosters Show(R23VRRig rig, R23HandsWeapons hands, IList<Card> cards, Action<int> picked, string title = null, float seconds = 0f, int fallback = 0, string deal = "riff_deal", string take = "riff_take")
        {
            if (Current != null) Current.Close();
            var p = new GameObject("Posters").AddComponent<SpeedPosters>();
            p.rig = rig; p.hands = hands; p.picked = picked; p.seconds = seconds; p.fallback = fallback; p.dealSound = deal; p.takeSound = take;
            p.Build(cards, title);
            Current = p;
            return p;
        }

        public void Close() { taken = true; if (Current == this) Current = null; Destroy(gameObject); }
        void OnDestroy() { if (Current == this) Current = null; foreach (var m in owned) if (m != null) Destroy(m); }
        readonly List<Material> owned = new List<Material>();
        Material Own(Material m) { owned.Add(m); return m; }

        void Build(IList<Card> cards, string title)
        {
            if (rig != null && rig.Head != null)
            {
                Vector3 f = rig.Head.transform.forward; f.y = 0f;
                facing = f.sqrMagnitude > 1e-3f ? f.normalized : Vector3.forward;
            }
            foreach (var card in cards) if (card.Full) { Width = FullWidth; Height = FullHeight; }
            float span = cards.Count * Width + (cards.Count - 1) * Gap;
            for (int i = 0; i < cards.Count; i++) views.Add(Poster(cards[i], i, -span * .5f + Width * .5f + i * (Width + Gap)));
            if (!string.IsNullOrEmpty(title))
            {
                heading = new GameObject("Heading").transform; heading.SetParent(transform, false); heading.localPosition = new Vector3(0f, Height * .5f + .135f, 0f);
                Strip(heading, "Heading", title, ZineFont.Anton, 2.1f, Color.white, Vector3.zero, .135f, 395, -.7f, 1);
            }
            if (seconds > 0f)
            {
                timer = ZineText.Create(transform, "Timer", "", ZineFont.BarlowBold, 1.15f, Distance, ZineTheme.Gold, 1.2f);
                timer.transform.localPosition = new Vector3(0f, -Height * .5f - .10f, 0f);
            }
            var b = new SpeedMeshBuilder { Shade = false };
            Color near = new Color(1f, .82f, .35f, .55f), far = new Color(1f, .82f, .35f, 0f);
            for (int k = 0; k < 2; k++)
            {
                Vector3 side = k == 0 ? new Vector3(.0022f, 0f, 0f) : new Vector3(0f, .0022f, 0f);
                b.QuadColors(-side, side, side + Vector3.forward, -side + Vector3.forward, near, near, far, far);
            }
            var go = new GameObject("Aim line"); laser = go.transform; laser.SetParent(transform, false);
            laserRenderer = SpeedGlowMaterials.Attach(go, b.Build("aim line"), SpeedGlowMaterials.Get(SpeedGlowMaterials.Mode.Additive));
            Follow(1f);
        }

        View Poster(Card card, int index, float x)
        {
            int seed = 400 + index * 13 + (card.Title ?? "").Length;
            var root = new GameObject("Poster " + (card.Title ?? index.ToString())).transform;
            root.SetParent(transform, false);
            root.localPosition = new Vector3(x, 0f, 0f);
            var v = new View { Root = root, Drop = -.11f * index, Tilt = Quaternion.Euler(0f, 0f, ((index * 37) % 5 - 2) * .8f) };
            Color tape = card.Tape.a > 0f ? card.Tape : ZineTheme.Pink;
            v.Glow = TornMesh.Attach(root, "Hot edge", TornMesh.Get(new Vector2(Width + .035f, Height + .035f), seed + 1, ZineEdge.Torn, tape), ZineMaterials.World, .014f, -2);
            v.Glow.enabled = false;
            if (card.Full && card.Art != null) { FullPoster(root, card, seed); return v; }
            TornMesh.Sheet(root, "Paper", new Vector2(Width, Height), seed, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .008f);
            root.Find("Paper shadow").localPosition += Vector3.forward * .008f; // out here, kilometers from zero, a millimeter is not enough: it came through the paper in black wedges
            // The print gives way to the words, never the other way round.
            float words = .035f + .022f + .085f + .03f + (string.IsNullOrEmpty(card.Kicker) ? 0f : KickerRoom) + (string.IsNullOrEmpty(card.Body) ? 0f : .145f);
            float artHeight = card.Art != null ? Mathf.Min(Width * .92f, Height - words) : Width * .40f;
            float top = Height * .5f - .035f;
            if (card.Art != null)
            {
                var material = Own(ZineMaterials.Photo(card.Art, 0f));
                var uv = card.Uv.width > 0f ? card.Uv : new Rect(0f, 0f, 1f, 1f);
                float have = uv.width * card.Art.width / Mathf.Max(1f, uv.height * card.Art.height), want = Width * .92f / artHeight, sx = uv.width, sy = uv.height;
                if (have > want == card.Cutout) sy *= have / want; else sx *= want / have;
                material.mainTextureScale = new Vector2(sx, sy); material.mainTextureOffset = new Vector2(uv.center.x - sx * .5f, uv.center.y - sy * .5f);
                var photo = TornMesh.Attach(root, "Print", TornMesh.Get(new Vector2(Width * .92f, artHeight), 0, ZineEdge.Clean, Color.white), material, -.002f, 1);
                photo.transform.localPosition = new Vector3(0f, top - artHeight * .5f, -.002f);
            }
            else
            {
                var block = TornMesh.Attach(root, "Block", TornMesh.Get(new Vector2(Width * .92f, artHeight), seed + 3, ZineEdge.Tape, tape), ZineMaterials.World, -.002f, 1);
                block.transform.localPosition = new Vector3(0f, top - artHeight * .5f, -.002f);
                var big = ZineText.Create(root, "Big", card.Title, ZineFont.Anton, 2.2f, Distance, ZineTheme.Toner, Width * .86f, TextAlignmentOptions.Center, true, artHeight * .92f);
                big.transform.localPosition = new Vector3(0f, top - artHeight * .5f, -.005f);
                Fit(big, 2.2f, artHeight * .92f);
            }
            float y = top - artHeight - .022f, room = y + Height * .5f - .03f;
            if (card.Art != null)
            {
                var name = ZineText.Create(root, "Title", card.Title, ZineFont.Anton, 1.35f, Distance, ZineTheme.Toner, Width * .90f);
                name.transform.localPosition = new Vector3(0f, y - .035f, -.003f); y -= .085f; room -= .085f;
            }
            if (!string.IsNullOrEmpty(card.Kicker))
            {
                Strip(root, "Kicker", card.Kicker, ZineFont.BarlowBold, .86f, tape, new Vector3(0f, y - .026f, -.003f), .058f, seed + 7, -1.2f, 2); y -= KickerRoom; room -= KickerRoom;
            }
            if (!string.IsNullOrEmpty(card.Body))
            {
                var body = ZineText.Create(root, "Body", card.Body, ZineFont.BarlowSemiBold, .92f, Distance, ZineTheme.Toner, Width * .88f, TextAlignmentOptions.Top, true, Mathf.Max(.05f, room));
                body.transform.localPosition = new Vector3(0f, y - room * .5f, -.003f);
                Fit(body, .92f, room);
            }
            Stamp(root, card.Stamp, seed);
            return v;
        }

        const float KickerRoom = .066f;
        /// <summary>Words on a strip of black tape: readable over any sky and on any paper.</summary>
        static TextMeshPro Strip(Transform parent, string name, string value, ZineFont font, float cap, Color ink, Vector3 at, float tall, int seed, float tilt, int order)
        {
            var text = ZineText.Create(parent, name, value, font, cap, Distance, ink, 4f); text.ForceMeshUpdate(); float wide = text.preferredWidth + tall * .9f; ZineText.SetCap(text, cap, Distance); var turn = Quaternion.Euler(0f, 0f, tilt);
            var tape = TornMesh.Attach(parent, name + " tape", TornMesh.Get(new Vector2(wide, tall), seed, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.World, at.z, order); tape.transform.localPosition = at; tape.transform.localRotation = turn; text.transform.localPosition = at + Vector3.back * .003f; text.transform.localRotation = turn; text.renderer.sortingOrder = order + 1; return text;
        }

        /// <summary>A print that is the poster: the title goes on its color band, the rule on the quiet paper below.</summary>
        void FullPoster(Transform root, Card card, int seed)
        {
            TornMesh.Attach(root, "Print", TornMesh.Get(new Vector2(Width, Height), 0, ZineEdge.Clean, Color.white), Own(ZineMaterials.Photo(card.Art, 0f)), -.003f, 1); // the backing is at 0: never on the same plane
            TornMesh.Sheet(root, "Backing", new Vector2(Width + .012f, Height + .012f), seed, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .010f);
            const float tall = 768f, wide = 512f;
            float band = Height * (.5f - 602f / tall), body = Height * (.5f - 703f / tall), bodyHeight = Height * 100f / tall;
            var name = ZineText.Create(root, "Title", card.Title, ZineFont.Anton, 1.55f, Distance, ZineTheme.Toner, Width * 440f / wide);
            for (float cap = 1.55f; cap > .9f && name.preferredWidth > Width * 440f / wide; cap -= .06f) { ZineText.SetCap(name, cap, Distance); name.ForceMeshUpdate(); }
            name.transform.localPosition = new Vector3(0f, band, -.004f);
            if (!string.IsNullOrEmpty(card.Body))
            {
                var rule = ZineText.Create(root, "Body", card.Body, ZineFont.BarlowBold, .86f, Distance, ZineTheme.Toner, Width * 452f / wide, TextAlignmentOptions.Center, true, bodyHeight);
                rule.transform.localPosition = new Vector3(0f, body, -.004f);
                Fit(rule, .86f, bodyHeight);
            }
            if (!string.IsNullOrEmpty(card.Kicker))
            {
                float w = Mathf.Min(Width * .8f, .05f + .026f * card.Kicker.Length);
                var strip = TornMesh.Attach(root, "Kicker tape", TornMesh.Get(new Vector2(w, .062f), seed + 7, ZineEdge.Tape, ZineTheme.Toner), ZineMaterials.World, -.006f, 2);
                strip.transform.localPosition = new Vector3(-Width * .5f + w * .5f - .02f, Height * .5f - .03f, -.006f); strip.transform.localRotation = Quaternion.Euler(0f, 0f, -3f);
                var text = ZineText.Create(strip.transform, "Kicker", card.Kicker, ZineFont.BarlowBold, .78f, Distance, card.Tape.a > 0f ? card.Tape : ZineTheme.Gold, w);
                text.transform.localPosition = new Vector3(0f, 0f, -.002f);
            }
            Stamp(root, card.Stamp, seed);
        }

        /// <summary>A place for something wide on the left of the posters; posters and guest are centered together in front of you.</summary>
        internal Transform Aside(float width, float tall)
        {
            float span = views.Count * Width + (views.Count - 1) * Gap, gap = Gap * 1.6f, shift = (width + gap) * .5f;
            foreach (var v in views) v.Root.localPosition += Vector3.right * shift; if (heading != null) heading.localPosition += Vector3.right * shift; if (timer != null) timer.transform.localPosition += Vector3.right * shift;
            if (heading != null) heading.localPosition = new Vector3(0f, Mathf.Max(heading.localPosition.y, tall * .5f + .115f), 0f); // over the whole spread
            var at = new GameObject("Aside").transform; at.SetParent(transform, false); at.localPosition = new Vector3(-(span + gap) * .5f, 0f, 0f); return at;
        }

        /// <summary>What you already hold, as a row of small prints under the posters. marks: 1 to 3 pips each.</summary>
        public void Holding(IList<Texture> prints, IList<int> stacks)
        {
            int n = Mathf.Min(prints.Count, 16); if (n == 0) return;
            const float size = .096f, step = .112f; float y = -Height * .5f - (timer != null ? .215f : .12f);
            if (timer != null) timer.transform.localPosition = new Vector3(0f, -Height * .5f - .075f, 0f);
            for (int i = 0; i < n; i++)
            {
                if (prints[i] == null) continue;
                var at = new Vector3((i - (n - 1) * .5f) * step, y, -.002f);
                var material = Own(ZineMaterials.Photo(prints[i], 0f));
                // The picture above the band, cropped to a square.
                material.mainTextureScale = new Vector2(.90f, .60f); material.mainTextureOffset = new Vector2(.05f, .345f);
                var print = TornMesh.Attach(transform, "Held " + i, TornMesh.Get(new Vector2(size, size), 0, ZineEdge.Clean, Color.white), material, -.002f, 1);
                print.transform.localPosition = at; print.transform.localRotation = Quaternion.Euler(0f, 0f, (i * 53 % 9 - 4) * .8f);
                TornMesh.Sheet(print.transform, "Edge", new Vector2(size + .012f, size + .012f), 700 + i, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .004f).transform.localPosition = new Vector3(0f, 0f, .0009f);
                for (int k = 0; k < Mathf.Clamp(stacks[i], 1, 3); k++)
                {
                    var pip = TornMesh.Attach(transform, "Pip", TornMesh.Get(new Vector2(.022f, .012f), 740 + k, ZineEdge.Tape, ZineTheme.Gold), ZineMaterials.World, -.004f, 2);
                    pip.transform.localPosition = at + new Vector3((k - (Mathf.Clamp(stacks[i], 1, 3) - 1) * .5f) * .028f, -size * .5f - .012f, -.004f);
                }
            }
        }

        void Stamp(Transform root, string stamp, int seed)
        {
            if (!string.IsNullOrEmpty(stamp))
            {
                var strip = TornMesh.Attach(root, "Stamp", TornMesh.Get(new Vector2(.09f + .022f * stamp.Length, .066f), seed + 5, ZineEdge.Tape, ZineTheme.Gold), ZineMaterials.World, -.006f, 2);
                strip.transform.localPosition = new Vector3(Width * .5f - .10f, Height * .5f - .045f, -.006f); strip.transform.localRotation = Quaternion.Euler(0f, 0f, 9f);
                var text = ZineText.Create(strip.transform, "Stamp text", stamp, ZineFont.Marker, .85f, Distance, ZineTheme.Toner, .09f + .022f * stamp.Length);
                text.transform.localPosition = new Vector3(0f, 0f, -.002f);
            }
        }

        static void Fit(TextMeshPro text, float cap, float height)
        {
            for (float c = cap; c >= .62f; c -= .08f) { ZineText.SetCap(text, c, Distance); text.ForceMeshUpdate(); if (!text.isTextTruncated && text.preferredHeight <= height) return; }
        }

        void Follow(float ease)
        {
            if (rig == null || rig.Head == null) return;
            Vector3 f = rig.Head.transform.forward; f.y = 0f;
            f = f.sqrMagnitude > 1e-3f ? f.normalized : facing;
            Vector3 eye = rig.Head.transform.position + Vector3.down * .06f; float half = (views.Count * Width + (views.Count - 1) * Gap) * .5f;
            bool now = ease >= 1f; if (now) wanted = f;
            // They stay put while you look from one to the next, and swing round only when you turn away, or when a wall or a pillar
            // gets in the way: then beside it, and only as a last resort closer, at the same size to the eye.
            float want = ClearSpot.Free(eye, wanted, half, Height * .5f, Distance, Least); bool away = Vector3.Angle(f, wanted) > 34f;
            if ((away || want < Tight) && (now || Time.unscaledTime >= nextLook))
            {
                nextLook = Time.unscaledTime + .25f; Vector3 way = f; float found = ClearSpot.Find(eye, ref way, half, Height * .5f, Distance, Least, Tight);
                if (away || found > want + .15f) { wanted = way; want = found; }
            }
            facing = now ? wanted : Vector3.Slerp(facing, wanted, ease * .35f).normalized;
            // In at once, out again slowly, so nothing flickers while you run along a wall.
            room = want < room || now ? want : Mathf.MoveTowards(room, want, ease * .25f);
            transform.position = eye + facing * room; transform.rotation = Quaternion.LookRotation(facing); transform.localScale = Vector3.one * (room / Distance);
        }
        const float Tight = 1.6f, Least = .55f; float room = Distance, nextLook; Vector3 wanted = Vector3.forward;

        bool Aim(out Vector3 origin, out Vector3 forward)
        {
            origin = Vector3.zero; forward = Vector3.forward;
            if (rig == null) return false;
            R23ShotPose pose;
            if (hands != null && hands.HasWeapon && !Networking.R24LanLoadout.Melee(hands.ActiveWeaponId) && hands.TryReadDisplayedShotPose(out pose))
            {
                origin = new Vector3(pose.Origin.X, pose.Origin.Y, pose.Origin.Z); forward = new Vector3(pose.Forward.X, pose.Forward.Y, pose.Forward.Z);
                if (forward.sqrMagnitude > .5f) { forward.Normalize(); return true; }
            }
            bool leftHanded = rig.PrimaryHand == 0;
            if (leftHanded ? rig.LeftAimTracked : rig.RightAimTracked)
            {
                origin = leftHanded ? rig.LeftAimPosition : rig.RightAimPosition;
                forward = (leftHanded ? rig.LeftAimRotation : rig.RightAimRotation) * Vector3.forward;
                return true;
            }
            if (rig.Head == null) return false;
            origin = rig.Head.transform.position; forward = rig.Head.transform.forward; return true;
        }

        void LateUpdate()
        {
            Animate(Mathf.Min(.05f, Time.unscaledDeltaTime));
        }

        // The pause menu (or the headset's own) is up: posters and aim line go away until it closes. They used to hang there frozen,
        // with a dead laser beside the menu's live one.
        readonly List<GameObject> put = new List<GameObject>(); bool aside; R23PlayableLoop loop;
        bool MenuUp
        {
            get
            {
                if (loop == null) loop = rig.GetComponentInParent<R23PlayableLoop>();
                if (loop == null || loop.UI == null) return false;
                switch (loop.UI.Page)
                {
                    case UI.R23UiPage.Pause: case UI.R23UiPage.Settings: case UI.R23UiPage.Weapons: case UI.R23UiPage.Appearance: case UI.R23UiPage.Maps:
                    case UI.R23UiPage.Loadout: case UI.R23UiPage.MatchRules: case UI.R23UiPage.Credits: return true;
                    default: return false;
                }
            }
        }
        void StandAside(bool away)
        {
            if (aside == away) return; aside = away;
            if (away) { put.Clear(); foreach (Transform t in transform) if (t.gameObject.activeSelf) { put.Add(t.gameObject); t.gameObject.SetActive(false); } return; }
            foreach (var g in put) if (g != null) g.SetActive(true); put.Clear(); Follow(1f);
        }

        internal void Animate(float dt)
        {
            if (rig == null) { Close(); return; }
            bool menu = MenuUp, waiting = menu || rig.Paused || !rig.SessionFocused && XRSettings.isDeviceActive;
            StandAside(waiting);
            if (waiting)
            {
                triggerHeld = buttonHeld = true;
                // Alone, the clock waits for you. In a room it does not: the others would sit there.
                if (menu && !taken && seconds > 0f && loop.LanSession != null && loop.LanSession.Lobby != null && (age += dt) >= seconds) { StandAside(false); Take(fallback); }
                return;
            }
            age += dt;
            Follow(dt * 10f);
            Vector3 origin, forward; bool aimed = Aim(out origin, out forward);
            int over = -1; float reach = Distance * Distance / Mathf.Max(.1f, room);
            if (aimed && !taken)
            {
                Vector3 o = transform.InverseTransformPoint(origin), d = transform.InverseTransformDirection(forward);
                if (d.z > .05f)
                {
                    float t = -o.z / d.z; Vector3 at = o + d * t;
                    if (t > 0f) for (int i = 0; i < views.Count; i++)
                        if (Mathf.Abs(at.x - views[i].Root.localPosition.x) < Width * .5f + Gap * .5f && Mathf.Abs(at.y) < Height * .5f + .08f) { over = i; reach = t; }
                }
            }
            if (over != hover) { hover = over; if (over >= 0) Buzz(.18f, .02f); }
            if (laser != null)
            {
                laserRenderer.enabled = aimed && !taken;
                if (aimed) { laser.position = origin; laser.rotation = Quaternion.LookRotation(forward); laser.localScale = new Vector3(1f, 1f, reach); }
            }
            for (int i = 0; i < views.Count; i++)
            {
                var v = views[i];
                bool was = v.Drop < 0f; v.Drop += dt;
                if (was && v.Drop >= 0f) SpeedModifierBus.RaiseSfx(dealSound, Vector3.zero, .55f);
                v.Hover = Mathf.MoveTowards(v.Hover, i == hover || i == chosen ? 1f : 0f, dt * 9f);
                // Slapped up: a hard drop from above with one small bounce.
                float k = Mathf.Clamp01(v.Drop / .16f), y = (1f - k) * (1f - k) * .9f + (k >= 1f ? .012f * Mathf.Exp(-(v.Drop - .16f) * 16f) * Mathf.Cos((v.Drop - .16f) * 60f) : 0f);
                float fall = chosen >= 0 && i != chosen ? Mathf.Clamp01((age - closeAt) / .28f) : 0f;
                v.Root.localPosition = new Vector3(v.Root.localPosition.x, y - fall * fall * 1.6f, -.05f * v.Hover);
                v.Root.localRotation = v.Tilt * Quaternion.Euler(fall * 40f, 0f, fall * (i % 2 == 0 ? 14f : -14f));
                float pulse = i == chosen ? 1f + .10f * Mathf.Clamp01((age - closeAt) / .3f) : 1f;
                v.Root.localScale = Vector3.one * ((1f + .055f * v.Hover) * pulse);
                v.Root.gameObject.SetActive(v.Drop >= 0f);
                v.Glow.enabled = v.Hover > .3f;
            }
            if (closeIn > 0f) { closeIn -= dt; if (closeIn <= 0f) Close(); return; }

            var hand = rig.PrimaryHand == 0 ? rig.LeftInput : rig.RightInput;
            bool trigger = hand.Tracked && hand.Trigger > .6f, button = hand.Tracked && hand.Primary;
            var kb = Keyboard.current;
            int key = kb == null ? -1 : kb.digit1Key.wasPressedThisFrame ? 0 : kb.digit2Key.wasPressedThisFrame ? 1 : kb.digit3Key.wasPressedThisFrame ? 2 : kb.digit4Key.wasPressedThisFrame ? 3 : -1;
            if (age > ArmSeconds)
            {
                if (key >= 0 && key < views.Count) Take(key);
                else if (trigger && !triggerHeld && hover >= 0) Take(hover);
                else if (button && !buttonHeld) Take(hover >= 0 ? hover : fallback);
                else if (seconds > 0f && age >= seconds) Take(fallback);
            }
            triggerHeld = trigger; buttonHeld = button;
            if (timer != null && !taken) ZineText.Set(timer, Mathf.CeilToInt(Mathf.Max(0f, seconds - age)).ToString());
        }

        float closeAt;
        /// <summary>Takes a card (also for tests and the simulated player).</summary>
        public void Take(int index)
        {
            if (taken || index < 0 || index >= views.Count) return;
            taken = true; chosen = index; closeAt = age; closeIn = .55f;
            if (Current == this) Current = null;
            if (heading != null) heading.gameObject.SetActive(false);
            if (timer != null) timer.gameObject.SetActive(false);
            SpeedModifierBus.RaiseSfx(takeSound, Vector3.zero, .9f);
            Buzz(.8f, .09f);
            var call = picked; picked = null;
            if (call != null) call(index);
        }

        void Buzz(float amplitude, float length)
        {
            var device = InputDevices.GetDeviceAtXRNode(rig != null && rig.PrimaryHand == 0 ? XRNode.LeftHand : XRNode.RightHand);
            if (device.isValid) device.SendHapticImpulse(0u, amplitude, length);
        }
    }
}
#endif
