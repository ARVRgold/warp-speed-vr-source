#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Speed;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// 0.2.0 HUD band (DESIGN §8, PLAN step 2; resized for FEEDBACK-b3 item 5): one head-locked strip of tape pieces at
    /// 1.5 m, centred 25° below the view centre, one 4.4° row, replacing the R23 combat HUD, the SPEED console, the
    /// compact score, the Waves badge and banner, the ghost notice and the warm-up line. Segments left to right:
    /// OBJECTIVE (only when there is one), HEALTH (number + big bar, shield tape over it), SPEED (m/s + the big
    /// BOOST/JET/RUN bar), STREAK, STATUS; kill feed stamps stack beside the band's right end. Event slams at +9°, radio
    /// subtitles and objective prompts in one slot under the band (v0.2.1; were at −9°). Nothing is drawn within 4° of the crosshair. Tape at queue 4010, inks 4011,
    /// text 4012: all before the death grey (4050), so the grey dims the whole band. Reads local state only (no network
    /// messages). Text is 1.05°-2.3° cap height (floor 1.0°). STREAK and STATUS fit their text; in a match the band is
    /// about 42° wide; a campaign OBJECTIVE piece adds 12°-28°. The build count is not here: see V020BuildEmitter.
    /// </summary>
    public sealed class ZineHudBand : MonoBehaviour
    {
        public const float Distance = ZineTheme.HudDistance;
        // FEEDBACK-b3 item 5 ("smaller and lower ... health and jet bars need to be bigger"): one 4.4° row at −25° (was
        // 7.2° at −18°), labels 1.15° (floor 1.0°), no HEALTH word, no build count (builds moved to the hand emitter),
        // health and jet bars 7° x 2° (were 3° x 1° and 2.6° x 0.7°). STREAK and STATUS fit their text.
        // v0.2.1 (assignment 3, "substantially reduce HUD and subtitle type"): every cap down about a fifth, labels at the
        // 1.0° floor; bars keep their size. Gap 0.5° -> 0.8° so torn tape edges of neighbouring pieces never touch.
        public const float SegmentHeight = 4.4f, Gap = .8f, LagSeconds = .15f, MaxLagDegrees = 8f;
        public const float LabelCap = 1.05f, NumberCap = 1.8f, SpeedCap = 1.8f, StatusCap = 1.4f, ObjectiveCap = 1.2f, SlamCap = 1.9f, RewardCap = 1.2f;
        public const float SlamSeconds = 1.2f, ObjectivePromptSeconds = 1.5f, ObjectiveDoneSeconds = .8f, KillSeconds = 6f;
        public const int KillRows = 3, ChargePips = 3;
        public const float LowHealth = .3f, LowMeter = .2f, KillWidth = 9f, KillHeight = 1.5f, RadioWidth = 30f;
        // v0.2.1 subtitles: below the band (never in the central view). Speaker row + at most RadioLines wrapped lines at
        // RadioCap; a longer card pages inside its own hold. RadioTop is the card's top edge, 0.8° under the band.
        // RadioRow is one Barlow line at RadioCap (TMP line height ~1.72 x cap) plus a little; the top sits 1.4° under the
        // band because a flat card's top corners rise toward the band away from its centre.
        public const float RadioCap = 1.15f, RadioRow = 2.15f, RadioTop = ZineTheme.HudBandBottom - 1.4f, RadioSpeakerRow = 1.4f;
        public const int RadioLines = 2;
        /// <summary>The hymn chip's slot in the radio card's speaker row (yaw centre, width, pitch centre).</summary>
        public const float ChipYaw = 4.65f, ChipWidth = 14f, ChipPitch = RadioTop - .35f - RadioSpeakerRow * .5f;
        public const float RadioHeight = .35f + RadioSpeakerRow + RadioLines * RadioRow + .2f + .25f;
        /// <summary>Half the yaw a flat piece <paramref name="widthDegrees"/> wide really spans at <paramref name="pitch"/>:
        /// a piece facing the eye below the horizon reaches further sideways than its nominal angle (r1 overlap).</summary>
        public static float YawHalf(float widthDegrees, float pitch = ZineTheme.HudBandCentre)
        {
            return Mathf.Atan(Mathf.Tan(widthDegrees * .5f * Mathf.Deg2Rad) / Mathf.Cos(pitch * Mathf.Deg2Rad)) * Mathf.Rad2Deg;
        }
        public const float RadioCentre = RadioTop - RadioHeight * .5f;
        // Rows inside a segment (degrees from its centre): two-row pieces use Top/Bottom, the objective uses three.
        const float Top = 1.1f, Bottom = -.95f;

        /// <summary>Base segment widths in degrees of yaw, left to right; STREAK and STATUS grow to fit their text.</summary>
        public static readonly float[] SegmentWidth = { 20f, 12f, 12.5f, 7f, 8f };
        public const float FitMaxWidth = 16f, RaceMaxWidth = 20f;
        public const int Objective = 0, Health = 1, Speed = 2, Streak = 3, Status = 4;
        public static readonly string[] SegmentNames = { "OBJECTIVE", "HEALTH", "SPEED", "STREAK", "STATUS" };

        sealed class Segment
        {
            public Transform Root;
            public MeshFilter Tape;
            public Vector2 Size;
            public int Seed;
            public Color Colour;
            public ZineEdge Edge = ZineEdge.Tape;
            public bool Visible = true;
            public float Width, Yaw = float.NaN;
            public void SetTape(Color colour, ZineEdge edge)
            {
                if (colour == Colour && edge == Edge && Tape.sharedMesh != null) return;
                Colour = colour; Edge = edge;
                Tape.sharedMesh = TornMesh.Get(Size, Seed, edge, ZineTheme.WithAlpha(colour, ZineTheme.HudTapeOpacity));
            }
            public void Show(bool on) { if (Visible == on) return; Visible = on; Root.gameObject.SetActive(on); }
            public void Resize(float widthDegrees, float yaw)
            {
                if (Mathf.Approximately(widthDegrees, Width) && Mathf.Approximately(yaw, Yaw)) return;
                bool sizeChanged = !Mathf.Approximately(widthDegrees, Width);
                Width = widthDegrees; Yaw = yaw;
                var rot = Quaternion.Euler(-ZineTheme.HudBandCentre, yaw, 0f);
                Root.localRotation = rot; Root.localPosition = rot * new Vector3(0f, 0f, Distance);
                if (!sizeChanged && Tape.sharedMesh != null) return;
                Size = new Vector2(M(widthDegrees), M(SegmentHeight));
                Tape.sharedMesh = null; SetTape(Colour, Edge);
            }
        }

        sealed class Bar
        {
            public Transform Fill, Track;
            public MeshFilter FillMesh;
            public float Left, Width, Height;
            public Color Colour;
            public float Value = -1f;
            public void Set(float value, Color colour)
            {
                value = Mathf.Clamp01(float.IsNaN(value) ? 0f : value);
                if (Mathf.Abs(value - Value) < .0005f && colour == Colour) return;
                Value = value;
                if (colour != Colour) { Colour = colour; FillMesh.sharedMesh = TornMesh.Get(new Vector2(Width, Height), 5, ZineEdge.Clean, colour); }
                bool on = value > .001f;
                if (Fill.gameObject.activeSelf != on) Fill.gameObject.SetActive(on);
                Fill.localScale = new Vector3(Mathf.Max(.0001f, value), 1f, 1f);
                var p = Fill.localPosition; p.x = Left + Width * value * .5f; Fill.localPosition = p;
            }
            public void Show(bool on)
            {
                if (Track.gameObject.activeSelf != on) Track.gameObject.SetActive(on);
                if (!on && Fill.gameObject.activeSelf) Fill.gameObject.SetActive(false);
                if (!on) Value = -1f;
            }
        }

        Transform head, pivot;
        Quaternion lagged;
        bool lagReady;
        R23VRRig rig;
        readonly Segment[] segments = new Segment[5];
        readonly List<TextMeshPro> texts = new List<TextMeshPro>();
        readonly Dictionary<TextMeshPro, Color> inks = new Dictionary<TextMeshPro, Color>();

        // OBJECTIVE
        TextMeshPro objectiveLabel, objectiveText, objectivePrevious;
        Transform objectiveStrike, previousStrike;
        string objective = "", previousObjective = "";
        float objectiveDistance = -1f, objectiveDoneAt = -1f;
        // HEALTH
        TextMeshPro healthNumber, healthLabel, downNumber, downNote;
        Bar healthBar, shieldBar;
        // SPEED
        TextMeshPro speedNumber, speedUnit, speedExtra, meterLabel, meterLow;
        Bar meterBar;
        readonly MeshFilter[] chargePips = new MeshFilter[ChargePips];
        // STREAK
        TextMeshPro streakLabel, streakBig, streakNote;
        readonly MeshFilter[] tallies = new MeshFilter[6];
        // STATUS
        TextMeshPro statusLabel, statusMain, statusSub, statusWide;
        // Kill feed
        readonly Transform[] killRows = new Transform[KillRows];
        readonly TextMeshPro[] killTexts = new TextMeshPro[KillRows];
        readonly string[] killCaptions = new string[KillRows];
        readonly bool[] killCrew = new bool[KillRows];
        readonly float[] killAt = new float[KillRows];
        int kills;
        // Slam (+9°)
        Transform slamRoot;
        MeshFilter slamTape;
        TextMeshPro slamTitle, slamSub;
        float slamStarted = -1f, slamLength; bool slamPosters;
        // Radio and objective prompt (one slot under the band)
        Transform radioRoot, promptRoot;
        TextMeshPro radioSpeaker, radioLine, promptText;
        MeshFilter radioSpeakerInk;
        readonly Transform[] signalBars = new Transform[3];
        float radioUntil = -1f, promptUntil = -1f;
        readonly Queue<RadioLine> radioQueue = new Queue<RadioLine>();
        struct RadioLine { public string Speaker, Line; public Color Ink; }

        // State fed by R23VrUI.
        float health = 100f, maxHealth = 100f, shield = -1f, maxShield = 100f, stamina = -1f, maxStamina = 1f;
        int buildCharges = -1;
        string streakReady = "", streakActive = "";
        R24CompactMatchHudState match;
        int level;
        bool waves, waveBreather;
        int wave, waveAlive, waveTotal, waveLives, waveMaxLives, waveBreatherSeconds;
        bool warmup;
        string warmupLine = "";
        string lifeState;
        float lifeRemaining;
        bool wasDown, statusOn = true;

        public Transform Root { get { return pivot; } }
        public IList<TextMeshPro> Texts { get { return texts; } }
        public Transform SegmentRoot(int index) { return segments[index].Root; }
        public bool SegmentVisible(int index) { return segments[index].Visible && segments[index].Root.gameObject.activeInHierarchy; }
        public float SegmentYaw(int index) { return segments[index].Yaw; }
        public float SegmentSpan(int index) { return segments[index].Width; }
        public string HealthCaption { get { return Downed ? downNumber.text : healthNumber.text; } }
        public string SpeedCaption { get { return speedNumber.text; } }
        public string MeterCaption { get { return meterLabel.text; } }
        public float MeterFill { get { return meterBar.Value; } }
        public bool MeterLow { get { return meterLow.gameObject.activeSelf; } }
        public string StreakCaption { get { return (streakLabel.text + " " + streakBig.text).Trim(); } }
        public string StreakHint { get { return streakNote.text; } }
        public bool StreakReady { get { return streakReady.Length > 0; } }
        public string StatusLabel { get { return statusLabel.text; } }
        public string StatusMain { get { return statusMain.text; } }
        public string StatusSub { get { return statusWide.gameObject.activeSelf ? statusWide.text : statusSub.text; } }
        public bool StatusVisible { get { return SegmentVisible(Status); } }
        public string ObjectiveCaption { get { return objectiveText.text; } }
        public string SlamCaption { get { return slamRoot.gameObject.activeSelf ? slamTitle.text : ""; } }
        public string RadioCaption { get { return radioRoot.gameObject.activeSelf ? radioLine.text : ""; } }
        public string DownCaption { get { return Downed ? downNumber.text + " / " + downNote.text : ""; } }
        public bool Downed { get { return IsDown(lifeState); } }
        public bool WarmupShown { get { return warmup; } }
        /// <summary>A campaign objective, a campaign level or a waves run is on the band (no lobby START MATCH then).</summary>
        public bool StoryOrWaves { get { return objective.Length > 0 || previousObjective.Length > 0 || level > 0 || waves; } }
        public int KillFeedCount { get { int n = 0; foreach (var r in killRows) if (r.gameObject.activeSelf) n++; return n; } }
        public string KillFeedCaption(int row) { return killRows[row].gameObject.activeSelf ? killTexts[row].text : ""; }
        /// <summary>Yaw span (left, right) of the visible segments, in degrees.</summary>
        public Vector2 BandSpan { get; private set; }

        static float M(float degrees) { return ZineTheme.Deg(Mathf.Abs(degrees), Distance) * Mathf.Sign(degrees); }

        /// <summary>Builds the band under the head camera transform. Call once; activate with the gameplay page.</summary>
        public static ZineHudBand Create(Transform headTransform, R23VRRig vrRig)
        {
            var go = new GameObject("Zine HUD band");
            go.layer = ZineText.UiLayer;
            go.transform.SetParent(headTransform, false);
            var band = go.AddComponent<ZineHudBand>();
            band.head = headTransform;
            band.rig = vrRig;
            band.Build();
            return band;
        }

        public void SetRig(R23VRRig vrRig) { rig = vrRig; }

        // ------------------------------------------------------------------ build

        void Build()
        {
            pivot = transform;
            for (int i = 0; i < segments.Length; i++) segments[i] = MakeSegment(i);
            BuildObjective(); BuildHealth(); BuildSpeed(); BuildStreak(); BuildStatus(); BuildKillFeed(); BuildSlam(); BuildRadio();
            SpeedModifierBus.OnKillConfirmed += OnKill;
            Refresh();
        }

        void OnDestroy() { SpeedModifierBus.OnKillConfirmed -= OnKill; }

        Transform Place(string name, Transform parent, float yaw, float pitch)
        {
            var t = new GameObject(name).transform;
            t.gameObject.layer = ZineText.UiLayer;
            t.SetParent(parent, false);
            var rot = Quaternion.Euler(-pitch, yaw, 0f);
            t.localRotation = rot;
            t.localPosition = rot * new Vector3(0f, 0f, Distance);
            return t;
        }

        Segment MakeSegment(int i)
        {
            var s = new Segment { Seed = 4100 + i * 13 };
            s.Root = Place("HUD " + SegmentNames[i], pivot, 0f, ZineTheme.HudBandCentre);
            // Tape pieces are flat; the eye sees each one square-on, and sizes are measured at its centre.
            var r = TornMesh.Attach(s.Root, "Tape", null, ZineMaterials.HudTape, 0f, 0);
            s.Tape = r.GetComponent<MeshFilter>();
            s.Colour = i == Speed || i == Status ? ZineTheme.Toner : i == Objective ? ZineTheme.MaskTapeShown : ZineTheme.PaperShown;
            s.Resize(SegmentWidth[i], 0f);
            return s;
        }

        TextMeshPro Text(Transform parent, string name, ZineFont font, float cap, Color colour, float x, float y, float width,
            TextAlignmentOptions align = TextAlignmentOptions.Left, bool wrap = false, float height = 0f)
        {
            var t = ZineText.Create(parent, name, "", font, cap, Distance, colour, M(width), align, wrap, height > 0f ? M(height) : 0f, true);
            t.transform.localPosition = new Vector3(M(x), M(y), -.002f);
            texts.Add(t);
            inks[t] = colour;
            return t;
        }

        /// <summary>Centre x (degrees) of a box of <paramref name="width"/> starting <paramref name="inset"/> from the segment's left edge.</summary>
        static float X(int segment, float inset, float width) { return -SegmentWidth[segment] * .5f + inset + width * .5f; }

        Bar MakeBar(Transform parent, string name, float leftDeg, float widthDeg, float yDeg, float heightDeg, Color track, Color fill)
        {
            float w = M(widthDeg), h = M(heightDeg), left = M(leftDeg);
            var trackR = TornMesh.Attach(parent, name + " track", TornMesh.Get(new Vector2(w, h), 3, ZineEdge.Clean, track), ZineMaterials.HudInk, -.001f, 1);
            trackR.transform.localPosition = new Vector3(left + w * .5f, M(yDeg), -.001f);
            var fillR = TornMesh.Attach(parent, name + " fill", TornMesh.Get(new Vector2(w, h * .8f), 5, ZineEdge.Clean, fill), ZineMaterials.HudInk, -.0015f, 2);
            fillR.transform.localPosition = new Vector3(left + w * .5f, M(yDeg), -.0015f);
            return new Bar { Fill = fillR.transform, Track = trackR.transform, FillMesh = fillR.GetComponent<MeshFilter>(), Left = left, Width = w, Height = h * .8f, Colour = fill };
        }

        Transform Ink(Transform parent, string name, Vector2 sizeDeg, int seed, ZineEdge edge, Color colour, float x, float y, float tilt = 0f)
        {
            var r = TornMesh.Attach(parent, name, TornMesh.Get(new Vector2(M(sizeDeg.x), M(sizeDeg.y)), seed, edge, colour), ZineMaterials.HudInk, -.0015f, 2);
            r.transform.localPosition = new Vector3(M(x), M(y), -.0015f);
            r.transform.localRotation = Quaternion.Euler(0, 0, tilt);
            return r.transform;
        }

        void BuildObjective()
        {
            var p = segments[Objective].Root;
            float w = SegmentWidth[Objective] - 1.2f, x = X(Objective, .6f, w);
            objectiveLabel = Text(p, "Objective label", ZineFont.BarlowBold, LabelCap, ZineTheme.Toner, x, Top, w);
            // One row below the label: the live objective, or (once it is done and nothing new is set) the struck one.
            objectiveText = Text(p, "Objective", ZineFont.Marker, ObjectiveCap, ZineTheme.Toner, x, Bottom, w);
            objectivePrevious = Text(p, "Previous objective", ZineFont.Barlow, LabelCap, ZineTheme.Faded, x, Bottom, w);
            objectiveStrike = Ink(p, "Objective done strike", new Vector2(w, .22f), 7, ZineEdge.Clean, ZineTheme.Toner, x, Bottom, -1.5f);
            previousStrike = Ink(p, "Previous objective strike", new Vector2(w * .6f, .18f), 8, ZineEdge.Clean, ZineTheme.Faded, X(Objective, .6f, w * .6f), Bottom, -1.5f);
            objectiveStrike.gameObject.SetActive(false);
            previousStrike.gameObject.SetActive(false);
        }

        void BuildHealth()
        {
            // Number on the left, a big paper-strip bar beside it; the shield is a strip of silver tape over the bar.
            var p = segments[Health].Root;
            float bl = 5.0f, bw = SegmentWidth[Health] - bl - .5f;
            healthLabel = Text(p, "Health label", ZineFont.BarlowBold, LabelCap, ZineTheme.Toner, X(Health, .4f, 3.6f), Top, 3.6f);
            healthNumber = Text(p, "Health", ZineFont.Anton, NumberCap, ZineTheme.Toner, X(Health, .3f, 4.5f), -.1f, 4.5f, TextAlignmentOptions.Center);
            healthBar = MakeBar(p, "Health bar", -SegmentWidth[Health] * .5f + bl, bw, -.45f, 2.4f, ZineTheme.Faded, ZineTheme.Toner);
            shieldBar = MakeBar(p, "Shield tape", -SegmentWidth[Health] * .5f + bl, bw, 1.35f, .8f, ZineTheme.Faded, ZineTheme.Silver);
            // DOWN notice (HEALTH widens over SPEED's slot while down).
            float dw = SegmentWidth[Health] + Gap + SegmentWidth[Speed] - 1f;
            downNumber = Text(p, "Down", ZineFont.Anton, NumberCap, ZineTheme.Toner, 0f, .6f, dw, TextAlignmentOptions.Center);
            downNote = Text(p, "Down note", ZineFont.BarlowSemiBold, LabelCap, ZineTheme.Toner, 0f, -1.45f, dw, TextAlignmentOptions.Center);
            downNumber.gameObject.SetActive(false); downNote.gameObject.SetActive(false);
        }

        void BuildSpeed()
        {
            // m/s number on the left (unit under it); the meter (BOOST / JET / RUN) is the big bar, its name above it.
            var p = segments[Speed].Root;
            float left = -SegmentWidth[Speed] * .5f, bl = 4.2f, bw = SegmentWidth[Speed] - bl - 1.3f;
            speedNumber = Text(p, "Speed", ZineFont.Anton, SpeedCap, ZineTheme.Paper, X(Speed, .3f, 3.5f), .4f, 3.5f, TextAlignmentOptions.Right);
            speedUnit = Text(p, "Speed unit", ZineFont.BarlowBold, 1.05f, ZineTheme.Faded, X(Speed, .3f, 3.5f), -1.45f, 3.5f, TextAlignmentOptions.Right);
            ZineText.Set(speedUnit, "M/S");
            meterLabel = Text(p, "Meter label", ZineFont.BarlowBold, LabelCap, ZineTheme.Gold, X(Speed, bl, 4.2f), Top + .25f, 4.2f);
            speedExtra = Text(p, "Momentum damage", ZineFont.BarlowBold, LabelCap, ZineTheme.Gold, X(Speed, bl + 4.2f, bw - 4.2f), Top + .25f, bw - 4.2f, TextAlignmentOptions.Right);
            meterBar = MakeBar(p, "Meter bar", left + bl, bw, -.6f, 2.2f, ZineTheme.Shadow, ZineTheme.Gold);
            // TRIPLE charges: gold pips stacked at the bar's right end (no text needed); "!" there when the meter runs low.
            for (int i = 0; i < ChargePips; i++)
            {
                var pip = Ink(p, "Charge " + i, new Vector2(.7f, .42f), 21 + i, ZineEdge.Clean, ZineTheme.Gold, left + bl + bw + .65f, -1.45f + i * .62f);
                chargePips[i] = pip.GetComponent<MeshFilter>();
                pip.gameObject.SetActive(false);
            }
            meterLow = Text(p, "Meter low tick", ZineFont.Anton, 1.6f, ZineTheme.Gold, X(Speed, bl + bw + .1f, 1.0f), 1.15f, 1.0f, TextAlignmentOptions.Center);
            ZineText.Set(meterLow, "!");
        }

        void BuildStreak()
        {
            // Top: the next reward (or READY + reward). Bottom: tallies toward it and the count, or the deploy input.
            var p = segments[Streak].Root;
            float w = FitMaxWidth - 1f;
            streakLabel = Text(p, "Streak label", ZineFont.BarlowBold, LabelCap, ZineTheme.Toner, 0f, Top, w);
            streakBig = Text(p, "Streak reward", ZineFont.Anton, RewardCap, ZineTheme.Toner, 0f, Top, w);
            streakNote = Text(p, "Streak note", ZineFont.BarlowSemiBold, LabelCap, ZineTheme.Toner, 0f, Bottom, w);
            for (int i = 0; i < tallies.Length; i++)
                tallies[i] = Ink(p, "Tally " + i, new Vector2(.32f, 1.5f), 11 + i, ZineEdge.Clean, ZineTheme.Toner, 0f, Bottom, -18f).GetComponent<MeshFilter>();
        }

        void BuildStatus()
        {
            // Top: clock / wave / mode (left) and the personal line (right). Bottom: the score in Anton.
            var p = segments[Status].Root;
            float w = FitMaxWidth - 1f;
            statusLabel = Text(p, "Status label", ZineFont.BarlowBold, LabelCap, ZineTheme.Faded, 0f, Top, w);
            statusSub = Text(p, "Status detail", ZineFont.BarlowSemiBold, LabelCap, ZineTheme.Paper, 0f, Top, w, TextAlignmentOptions.Right);
            statusMain = Text(p, "Status", ZineFont.Anton, StatusCap, ZineTheme.Paper, 0f, Bottom, w);
            // Sentences (the warm-up host line) take the bottom row.
            statusWide = Text(p, "Status line", ZineFont.BarlowSemiBold, LabelCap, ZineTheme.Toner, 0f, Bottom, w);
            statusWide.gameObject.SetActive(false);
            for (int i = 0; i < lifeHearts.Length; i++)
            {
                lifeHearts[i] = TornMesh.Attach(p, "Life " + i, Heart(M(HeartDeg), ZineTheme.Pink), ZineMaterials.HudInk, -.0015f, 2).GetComponent<MeshFilter>();
                lifeHearts[i].gameObject.SetActive(false);
            }
        }

        // Lives left: a heart each, the last one red, the lost ones only an outline.
        const float HeartDeg = 1.05f, HeartStep = 1.2f;
        readonly MeshFilter[] lifeHearts = new MeshFilter[6]; int heartsShown;
        static readonly Dictionary<(Color, float), Mesh> heartMeshes = new Dictionary<(Color, float), Mesh>();

        void ShowHearts(int count, int left)
        {
            heartsShown = count;
            for (int i = 0; i < lifeHearts.Length; i++)
            {
                bool on = i < count; if (lifeHearts[i].gameObject.activeSelf != on) lifeHearts[i].gameObject.SetActive(on);
                if (on) lifeHearts[i].sharedMesh = Heart(M(HeartDeg), i >= left ? ZineTheme.Gaffer : left == 1 ? ZineTheme.Enemy : ZineTheme.Pink);
            }
        }

        internal static Mesh Heart(float size, Color ink)
        {
            Mesh m; if (heartMeshes.TryGetValue((ink, size), out m) && m != null) return m;
            const int n = 22; var v = new Vector3[n + 1]; var c = new Color[n + 1]; var uv = new Vector2[n + 1]; var t = new int[n * 3];
            for (int i = 0; i <= n; i++)
            {
                float a = i * Mathf.PI * 2f / n, s = Mathf.Sin(a), x = i == n ? 0f : s * s * s, y = i == n ? 0f : (13f * Mathf.Cos(a) - 5f * Mathf.Cos(2f * a) - 2f * Mathf.Cos(3f * a) - Mathf.Cos(4f * a)) / 16f + .1f;
                v[i] = new Vector3(x, y, 0f) * (size * .5f); c[i] = ink; uv[i] = new Vector2(.5f + x * .5f, .5f + y * .5f);
                if (i < n) { t[i * 3] = n; t[i * 3 + 1] = i; t[i * 3 + 2] = (i + 1) % n; }
            }
            m = new Mesh { name = "Zine heart", vertices = v, colors = c, uv = uv, triangles = t }; m.RecalculateBounds(); heartMeshes[(ink, size)] = m; return m;
        }

        void BuildKillFeed()
        {
            for (int i = 0; i < KillRows; i++)
            {
                var row = Place("Kill feed " + i, pivot, 0f, ZineTheme.HudBandCentre + (KillHeight + .1f) * (1 - i));
                TornMesh.Attach(row, "Stamp", TornMesh.Get(new Vector2(M(KillWidth), M(KillHeight)), 31 + i, ZineEdge.Torn, ZineTheme.WithAlpha(ZineTheme.Toner, ZineTheme.HudTapeOpacity)), ZineMaterials.HudTape, 0f, 0);
                killTexts[i] = Text(row, "Kill", ZineFont.BarlowBold, 1.0f, ZineTheme.Enemy, 0f, 0f, KillWidth - .6f, TextAlignmentOptions.Center);
                killRows[i] = row;
                row.gameObject.SetActive(false);
            }
        }

        void BuildSlam()
        {
            slamRoot = Place("Event slam", pivot, 0f, ZineTheme.HudSlamCentre);
            var r = TornMesh.Attach(slamRoot, "Slam tape", null, ZineMaterials.HudTape, 0f, 0);
            slamTape = r.GetComponent<MeshFilter>();
            slamTitle = Text(slamRoot, "Slam", ZineFont.Anton, SlamCap, ZineTheme.Toner, 0f, .9f, 30f, TextAlignmentOptions.Center);
            slamSub = Text(slamRoot, "Slam detail", ZineFont.BarlowSemiBold, LabelCap, ZineTheme.Toner, 0f, -2.0f, 30f, TextAlignmentOptions.Center);
            slamRoot.gameObject.SetActive(false);
        }

        void BuildRadio()
        {
            // v0.2.1: a dark torn card under the band (top 0.8° below it), 34° wide: speaker row, then at most two wrapped
            // lines at 1.25°. Was a 38° x 9° card at −9°, in the middle of the view.
            const float height = RadioHeight;
            radioRoot = Place("Radio", pivot, 0f, RadioCentre);
            TornMesh.Attach(radioRoot, "Radio tape", TornMesh.Get(new Vector2(M(RadioWidth), M(height)), 51, ZineEdge.Torn, ZineTheme.WithAlpha(ZineTheme.Toner, ZineTheme.HudTapeOpacity)), ZineMaterials.HudTape, 0f, 0);
            float textLeft = -RadioWidth * .5f + 1.2f, textWidth = RadioWidth - 2.4f, speakerY = height * .5f - .35f - RadioSpeakerRow * .5f;
            radioSpeakerInk = Ink(radioRoot, "Speaker ink", new Vector2(.45f, 1.2f), 57, ZineEdge.Clean, ZineTheme.Crew, textLeft + .2f, speakerY).GetComponent<MeshFilter>();
            // Speaker on the left 10°; the campaign's hymn chip (CampaignRadio) uses the rest of this row.
            radioSpeaker = Text(radioRoot, "Radio speaker", ZineFont.BarlowBold, LabelCap, ZineTheme.Crew, textLeft + .8f + 5f, speakerY, 10f);
            for (int i = 0; i < 3; i++)
                signalBars[i] = Ink(radioRoot, "Signal " + i, new Vector2(.4f, .45f + i * .35f), 58 + i, ZineEdge.Clean, ZineTheme.Paper, RadioWidth * .5f - 2.2f + i * .6f, speakerY - .35f + i * .175f);
            // Lines start under the speaker row; the box holds exactly RadioLines rows (paging handles the rest).
            float boxTop = speakerY - RadioSpeakerRow * .5f, boxH = RadioLines * RadioRow + .2f;
            radioLine = Text(radioRoot, "Radio line", ZineFont.BarlowSemiBold, RadioCap, ZineTheme.Paper, 0f, boxTop - boxH * .5f, textWidth, TextAlignmentOptions.TopLeft, true, boxH);
            radioLine.lineSpacing = 0f;
            radioRoot.gameObject.SetActive(false);

            // Objective prompt: marker on mask tape in the same slot under the band for 1.5 s (never with a radio line),
            // then it settles in the OBJECTIVE segment.
            promptRoot = Place("Objective prompt", pivot, 0f, RadioTop - 1.6f);
            TornMesh.Attach(promptRoot, "Prompt tape", TornMesh.Get(new Vector2(M(26f), M(3.2f)), 61, ZineEdge.Tape, ZineTheme.WithAlpha(ZineTheme.MaskTapeShown, ZineTheme.HudTapeOpacity)), ZineMaterials.HudTape, 0f, 0);
            promptText = Text(promptRoot, "Objective prompt", ZineFont.Marker, ObjectiveCap, ZineTheme.Toner, 0f, 0f, 24.5f, TextAlignmentOptions.Center);
            promptRoot.gameObject.SetActive(false);
        }

        // ------------------------------------------------------------------ inputs

        public void SetVitals(float healthValue, float maxHealthValue, float shieldValue, float maxShieldValue, float staminaValue, float maxStaminaValue, int build)
        {
            health = healthValue; maxHealth = maxHealthValue; shield = shieldValue; maxShield = maxShieldValue;
            stamina = staminaValue; maxStamina = maxStaminaValue;
            buildCharges = build; // kept for callers; the count is shown on the build-hand emitter, not the band
            RefreshHealth();
        }

        /// <summary>Killstreak strings from SpeedHudOverlay (progress, ready prompt with input tag, live streak).</summary>
        public void SetStreakFeed(string progress, string ready, string active)
        {
            ready = ready ?? ""; active = active ?? "";
            bool becameReady = ready.Length > 0 && streakReady.Length == 0;
            streakReady = ready; streakActive = active;
            if (becameReady && !SpeedModifierBus.FpvControlActive && SpeedModifierBus.ReadyKillstreak != SpeedKillstreakKind.None)
                Slam(RewardName(SpeedModifierBus.ReadyKillstreak) + " READY", StreakInputHint(), ZineTheme.Gold, ZineTheme.Toner);
            RefreshStreak();
        }

        public void SetMatch(R24CompactMatchHudState state) { match = state; RefreshStatus(); }
        public void SetLevel(int value) { if (level == value) return; level = value; RefreshStatus(); }

        /// <summary>Last-minute match timer ("0:42", "9"): the STATUS label turns enemy red. Null clears.</summary>
        public void SetClockWarning(string digits) { digits = digits ?? ""; if (digits == clockWarning) return; clockWarning = digits; RefreshStatus(); }
        string clockWarning = "";

        public void SetWaves(bool active, int waveNumber, int alive, int total, int lives, int maxLives, bool breather, float breatherRemaining, int nextCount, bool announceStart)
        {
            int seconds = breather ? Mathf.Max(0, Mathf.CeilToInt(breatherRemaining)) : 0;
            bool cleared = active && breather && !waveBreather;
            bool started = active && announceStart && slammedWave != waveNumber;
            if (active == waves && waveNumber == wave && alive == waveAlive && total == waveTotal && lives == waveLives && maxLives == waveMaxLives && breather == waveBreather && seconds == waveBreatherSeconds && !started) return;
            waves = active; wave = waveNumber; waveAlive = alive; waveTotal = total; waveLives = lives; waveMaxLives = maxLives;
            waveBreather = breather; waveBreatherSeconds = seconds;
            if (cleared && NightOn) { if (waveNumber > 0 && Playable.Speed.SpeedGigRun.Active == null) Slam("WAVE " + waveNumber + " DOWN", null, ZineTheme.PaperShown, ZineTheme.Toner); }
            else if (started && NightOn) { slammedWave = waveNumber; Slam(nightTitle ?? "WAVE " + waveNumber, nightLine, ZineTheme.PaperShown, ZineTheme.Enemy, 2.2f); }
            else if (cleared) Slam("WAVE " + waveNumber + " CLEARED", "next wave: " + nextCount + (nextCount == 1 ? " bot" : " bots"), ZineTheme.PaperShown, ZineTheme.Toner);
            else if (started) { slammedWave = waveNumber; Slam("WAVE " + waveNumber, Mathf.Max(1, total) + (total == 1 ? " hostile incoming" : " hostiles incoming"), ZineTheme.PaperShown, ZineTheme.Enemy); }
            RefreshStatus();
        }

        int slammedWave = -1;
        string nightLabel, nightMain, nightTitle, nightLine;
        public bool NightOn { get { return nightLabel != null; } }
        /// <summary>The ALL-NIGHTER's words for the wave piece and the slam (null: the plain ones).</summary>
        public void SetNight(string label, string main, string title, string line)
        {
            if (label == nightLabel && main == nightMain && title == nightTitle && line == nightLine) return;
            bool changed = label != nightLabel || main != nightMain; nightLabel = label; nightMain = main; nightTitle = title; nightLine = line;
            if (label == null) slammedWave = -1;
            if (changed && waves) RefreshStatus();
        }

        public void SetWarmup(bool on, string line) { if (warmup == on && warmupLine == (line ?? "")) return; warmup = on; warmupLine = line ?? ""; RefreshStatus(); }

        /// <summary>Local match life ("downed", "respawning", "eliminated", "dead"; null or "alive" = up).</summary>
        public void SetLife(string state, float remainingSeconds) { lifeState = state; lifeRemaining = remainingSeconds; RefreshDowned(); }

        public void SetObjective(string text, float distanceMetres = -1f)
        {
            text = text ?? "";
            if (text == objective && Mathf.Approximately(distanceMetres, objectiveDistance)) return;
            bool fresh = text != objective;
            // A new objective while the last one is being struck: the struck one becomes the previous line now.
            if (fresh && objectiveDoneAt >= 0f && objective.Length > 0) previousObjective = objective;
            objective = text; objectiveDistance = distanceMetres; objectiveDoneAt = -1f;
            if (fresh && text.Length > 0)
            {
                ZineText.Set(promptText, text.ToUpperInvariant());
                promptUntil = Time.unscaledTime + ObjectivePromptSeconds;
                promptRoot.gameObject.SetActive(!radioRoot.gameObject.activeSelf);
            }
            RefreshObjective();
        }

        /// <summary>Strike-through for 0.8 s, then the objective moves to the "previous" line.</summary>
        public void CompleteObjective()
        {
            if (objective.Length == 0) return;
            objectiveDoneAt = Time.unscaledTime;
            RefreshObjective();
            ZineFeedback.Play(ZineCue.Stamp, -1);
        }

        /// <summary>Queues a radio line (held max(2.5 s, 0.07 s per character), never overlapping).</summary>
        public void Say(string speaker, Color ink, string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            radioQueue.Enqueue(new RadioLine { Speaker = speaker ?? "", Ink = ink, Line = line });
            if (!radioRoot.gameObject.activeSelf) NextRadioLine();
        }

        /// <summary>Shows a radio line now, dropping anything still queued (live race chatter that is stale a second later).</summary>
        internal void SayNow(string speaker, Color ink, string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            radioQueue.Clear();
            radioQueue.Enqueue(new RadioLine { Speaker = speaker ?? "", Ink = ink, Line = line });
            NextRadioLine();
        }

        public void Slam(string title, string sub, Color tape, Color ink, float seconds = SlamSeconds)
        {
            bool hasSub = !string.IsNullOrEmpty(sub);
            slamUntil = Time.unscaledTime + seconds + .25f;
            ZineText.Set(slamTitle, title ?? "");
            ZineText.Set(slamSub, sub ?? "");
            slamTitle.color = ink; slamSub.color = ZineTheme.Toner;
            slamSub.gameObject.SetActive(hasSub);
            float titleWidth = Mathf.Max(slamTitle.preferredWidth, hasSub ? slamSub.preferredWidth : 0f);
            float w = Mathf.Clamp(ZineTheme.Angle(titleWidth, Distance) + 3f, 12f, 32f);
            slamTape.sharedMesh = TornMesh.Get(new Vector2(M(Mathf.Round(w)), M(hasSub ? 6.6f : 4.6f)), 71, ZineEdge.Torn, ZineTheme.WithAlpha(tape, ZineTheme.HudTapeOpacity));
            slamTitle.transform.localPosition = new Vector3(0f, M(hasSub ? .95f : 0f), -.002f);
            slamStarted = Time.unscaledTime; slamLength = seconds; slamPosters = Playable.Speed.SpeedPosters.Open;
            slamRoot.gameObject.SetActive(true);
            slamAt = SlamHome; PlaceSlam(slamAt, 1f);
            ZineFeedback.Play(ZineCue.Slam, -1);
        }

        static float slamUntil;
        /// <summary>A banner is up and d (from the eye) points at it: whatever floats there steps aside until it is gone.</summary>
        public static bool SlamCovers(Transform eye, Vector3 d)
        {
            return Time.unscaledTime < slamUntil && eye != null && Vector3.Angle(d, Quaternion.AngleAxis(-SlamHome, eye.right) * eye.forward) < 17f;
        }

        // Riff posters fill the middle of the view: a title that lands meanwhile goes above their heading.
        float slamAt = ZineTheme.HudSlamCentre;
        static float SlamHome { get { return Playable.Speed.SpeedPosters.Open ? 21f : ZineTheme.HudSlamCentre; } }
        void PlaceSlam(float pitch, float scale)
        {
            var rot = Quaternion.Euler(-pitch, 0f, 0f);
            slamRoot.localRotation = rot; slamRoot.localPosition = rot * new Vector3(0f, 0f, Distance);
            slamRoot.localScale = Vector3.one * scale;
        }

        public void AddKill(string victim, bool crewKiller)
        {
            for (int i = KillRows - 1; i > 0; i--) { killCaptions[i] = killCaptions[i - 1]; killCrew[i] = killCrew[i - 1]; killAt[i] = killAt[i - 1]; }
            killCaptions[0] = "× " + VictimName(victim); killCrew[0] = crewKiller; killAt[0] = Time.unscaledTime;
            kills = Mathf.Min(KillRows, kills + 1);
            for (int i = 0; i < KillRows; i++)
            {
                bool on = i < kills && killCaptions[i] != null;
                killRows[i].gameObject.SetActive(on);
                if (!on) continue;
                ZineText.Set(killTexts[i], killCaptions[i]);
                killTexts[i].color = Downed ? ZineTheme.Faded : killCrew[i] ? ZineTheme.Crew : ZineTheme.Enemy;
            }
        }

        void OnKill(string killer, string victim, Vector3 position, bool headshot)
        {
            // The existing local kill event (local scorer and LAN kill relay); killer "player" is this player.
            AddKill(victim, killer == "player");
        }

        static string VictimName(string id)
        {
            if (string.IsNullOrEmpty(id)) return "?";
            if (id == "lan") return "RIVAL";
            var bots = BotMove.R26BotRuntime.Active; string spoken = bots != null ? bots.SpokenName(id) : null; if (spoken != null) return spoken;
            string name = id.Replace('_', ' ').ToUpperInvariant();
            return name.Length > 12 ? name.Substring(0, 12) : name;
        }

        // ------------------------------------------------------------------ refresh

        void Refresh() { RefreshHealth(); RefreshSpeed(); RefreshStreak(); RefreshStatus(); RefreshObjective(); RefreshDowned(); Layout(); }

        static bool IsDown(string state) { return state == "downed" || state == "fallen" || state == "respawning" || state == "eliminated" || state == "dead"; }

        /// <summary>THE PIT: no wings, no rewards from the air; those pieces stay off.</summary>
        internal static bool OnFoot;

        /// <summary>Centres the visible segments on the view (0.5° gaps); the kill feed stacks over the right end.</summary>
        void Layout()
        {
            bool down = Downed;
            float total = 0f; int count = 0;
            for (int i = 0; i < segments.Length; i++)
            {
                bool on = i == Objective ? objective.Length > 0 || previousObjective.Length > 0 : i == Speed ? !down && !OnFoot : i == Status ? statusOn : i == Health ? raceTime == null /* nobody has health in a race (0.5.6) */ : i != Streak || raceTime == null && !OnFoot;
                segments[i].Show(on);
                if (!on) continue;
                total += 2f * YawHalf(Width(i, down)); count++;
            }
            total += Gap * Mathf.Max(0, count - 1);
            float x = -total * .5f;
            for (int i = 0; i < segments.Length; i++)
            {
                if (!segments[i].Visible) continue;
                float w = Width(i, down), half = YawHalf(w);
                segments[i].Resize(w, x + half);
                // Content is laid out for the base width; a widened piece keeps it left-aligned.
                x += 2f * half + Gap;
            }
            BandSpan = new Vector2(-total * .5f, total * .5f);
            // Kill stamps stack at the band's right end, newest on top (kept off the radio box above the band).
            float right = total * .5f + Gap;
            for (int i = 0; i < KillRows; i++)
            {
                float pitch = ZineTheme.HudBandCentre + (KillHeight + .1f) * (1 - i);
                var rot = Quaternion.Euler(-pitch, right + YawHalf(KillWidth, pitch), 0f);
                killRows[i].localRotation = rot; killRows[i].localPosition = rot * new Vector3(0f, 0f, Distance);
            }
        }

        float Width(int i, bool down) { return i == Objective ? objectiveWidth : i == Health && down ? SegmentWidth[Health] + Gap + SegmentWidth[Speed] : i == Streak ? streakWidth : i == Status ? statusWidth : SegmentWidth[i]; }

        float streakWidth = SegmentWidth[Streak], statusWidth = SegmentWidth[Status];

        float TextDegrees(TextMeshPro t) { return t.gameObject.activeSelf && t.text.Length > 0 ? ZineTheme.Angle(t.preferredWidth, Distance) : 0f; }

        /// <summary>Puts a text box at <paramref name="inset"/> degrees from the left edge of a piece <paramref name="width"/> wide.</summary>
        void PlaceText(TextMeshPro t, float width, float inset, float box, float y)
        {
            t.rectTransform.sizeDelta = new Vector2(M(box), t.rectTransform.sizeDelta.y);
            t.transform.localPosition = new Vector3(M(-width * .5f + inset + box * .5f), M(y), -.002f);
        }

        /// <summary>STREAK fits its two rows (7°-16°): top = reward, bottom = tallies + count or the deploy input.</summary>
        void FitStreak(int tallyCount)
        {
            float tallyRun = tallyCount > 0 ? .55f + tallyCount * .62f + .25f : .55f;
            float top = Mathf.Max(TextDegrees(streakLabel), TextDegrees(streakBig)), bottom = tallyRun + TextDegrees(streakNote);
            float width = Mathf.Clamp(Mathf.Ceil(Mathf.Max(top + 1.1f, bottom + 1.0f) * 2f) * .5f, SegmentWidth[Streak], FitMaxWidth);
            streakWidth = width;
            PlaceText(streakLabel, width, .55f, width - 1.1f, Top);
            PlaceText(streakBig, width, .55f, width - 1.1f, Top);
            PlaceText(streakNote, width, tallyRun, width - tallyRun - .5f, Bottom);
            for (int i = 0; i < tallies.Length; i++)
                tallies[i].transform.localPosition = new Vector3(M(-width * .5f + .55f + .31f + i * .62f), M(Bottom), -.0015f);
        }

        /// <summary>STATUS fits its rows (8°-16°): top = label left + personal line right, bottom = score or the warm-up line.</summary>
        void FitStatus()
        {
            float top = TextDegrees(statusLabel) + (heartsShown > 0 ? .9f + heartsShown * HeartStep : statusSub.text.Length > 0 ? .9f + TextDegrees(statusSub) : 0f);
            float bottom = Mathf.Max(TextDegrees(statusMain), TextDegrees(statusWide));
            // A race has more to say than a match: what is going on gets the top row to itself, lap and clock sit beside the place.
            bool race = raceTime != null;
            if (race) { top = TextDegrees(statusLabel); bottom = TextDegrees(statusMain) + 1.2f + TextDegrees(statusSub); }
            float width = Mathf.Clamp(Mathf.Ceil((Mathf.Max(top, bottom) + 1.1f) * 2f) * .5f, SegmentWidth[Status], race ? RaceMaxWidth : FitMaxWidth);
            statusWidth = width;
            float inner = width - 1.1f;
            PlaceText(statusLabel, width, .55f, inner, Top);
            PlaceText(statusSub, width, .55f, inner, race ? Bottom : Top);
            PlaceText(statusMain, width, .55f, inner, Bottom);
            PlaceText(statusWide, width, .55f, inner, Bottom);
            for (int i = 0; i < heartsShown; i++) lifeHearts[i].transform.localPosition = new Vector3(M(width * .5f - .55f - HeartDeg * .5f - (heartsShown - 1 - i) * HeartStep), M(Top), -.002f);
        }

        float objectiveWidth = SegmentWidth[Objective];
        public const float ObjectiveMinWidth = 12f, ObjectiveMaxWidth = 28f;

        /// <summary>OBJECTIVE grows to fit its marker line (12°–28°); texts stay centred, strikes rescale.</summary>
        void FitObjective()
        {
            float need = 0f;
            foreach (var t in new[] { objectiveLabel, objectiveText, objectivePrevious }) if (t.text.Length > 0 && t.gameObject.activeSelf) need = Mathf.Max(need, t.preferredWidth);
            float width = Mathf.Clamp(Mathf.Ceil(ZineTheme.Angle(need, Distance) + 1.6f), ObjectiveMinWidth, ObjectiveMaxWidth);
            float inner = width - 1.2f, baseInner = SegmentWidth[Objective] - 1.2f;
            // The done line's strike covers its own text, not the whole row.
            float prevW = Mathf.Min(inner, ZineTheme.Angle(objectivePrevious.preferredWidth, Distance) + .4f);
            previousStrike.localScale = new Vector3(prevW / (baseInner * .6f), 1f, 1f);
            previousStrike.localPosition = new Vector3(M(-width * .5f + .6f + prevW * .5f), previousStrike.localPosition.y, previousStrike.localPosition.z);
            if (Mathf.Approximately(width, objectiveWidth)) return;
            objectiveWidth = width;
            foreach (var t in new[] { objectiveLabel, objectiveText, objectivePrevious }) t.rectTransform.sizeDelta = new Vector2(M(inner), t.rectTransform.sizeDelta.y);
            objectiveStrike.localScale = new Vector3(inner / baseInner, 1f, 1f);
        }

        void RefreshHealth()
        {
            if (Downed) return;
            float ratio = maxHealth > 0f ? Mathf.Clamp01(health / maxHealth) : 0f;
            ZineText.Set(healthNumber, Mathf.CeilToInt(Mathf.Max(0f, health)).ToString());
            bool low = ratio < LowHealth && health > 0f;
            healthNumber.color = low ? ZineTheme.Enemy : ZineTheme.Toner;
            healthBar.Set(ratio, low ? ZineTheme.Enemy : ZineTheme.Toner);
            bool hasShield = shield >= 0f;
            shieldBar.Show(hasShield);
            if (hasShield) shieldBar.Set(maxShield > 0f ? Mathf.Clamp01(shield / maxShield) : 0f, ZineTheme.Silver);
            // Low health: the HEALTH tape tears at the edges (no full-screen red).
            segments[Health].SetTape(ZineTheme.PaperShown, low ? ZineEdge.Torn : ZineEdge.Tape);
        }

        float CurrentSpeed()
        {
            float s = SpeedModifierBus.AirSpeedMps;
            if (rig != null) s = Mathf.Max(s, rig.MotionVelocity.magnitude);
            return float.IsNaN(s) || float.IsInfinity(s) ? 0f : s;
        }

        // The WARP prompt: a gold tag over the band while a full meter waits (Speed/Heat/WarpPrompt.cs).
        Transform warpRoot, warpFill; TextMeshPro warpMove;
        public bool WarpPromptShown { get { return warpRoot != null && warpRoot.gameObject.activeSelf; } }
        void StepWarpPrompt(float now)
        {
            float fill = Playable.Speed.WarpPrompt.Fill;
            bool on = (Playable.Speed.WarpPrompt.On && slamStarted < 0f || fill > 0f) && !Downed && !Playable.Speed.SpeedPosters.Open;
            if (!on) { if (WarpPromptShown) warpRoot.gameObject.SetActive(false); return; }
            if (warpRoot == null)
            {
                const float tall = 5f, wide = 21f;
                warpRoot = Place("Warp prompt", pivot, 0f, ZineTheme.HudBandTop + .7f + tall * .5f);
                TornMesh.Attach(warpRoot, "Warp tape", TornMesh.Get(new Vector2(M(wide), M(tall)), 83, ZineEdge.Torn, ZineTheme.WithAlpha(ZineTheme.Gold, ZineTheme.HudTapeOpacity)), ZineMaterials.HudTape, 0f, 0);
                Text(warpRoot, "Warp ready", ZineFont.Anton, SlamCap, ZineTheme.Toner, 0f, 1.0f, wide - 1.5f, TextAlignmentOptions.Center).text = "WARP READY";
                warpMove = Text(warpRoot, "Warp move", ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, 0f, -1.35f, wide - 1.2f, TextAlignmentOptions.Center);
                warpFill = TornMesh.Attach(warpRoot, "Warp fill", TornMesh.Get(new Vector2(M(wide - 1.4f), M(.55f)), 84, ZineEdge.Clean, ZineTheme.Pink), ZineMaterials.HudTape, 0f, 1).transform; warpFill.localPosition = new Vector3(0f, -M(2.15f), -.001f);
            }
            warpFill.localScale = new Vector3(Mathf.Max(.001f, fill), 1f, 1f);
            ZineText.Set(warpMove, SpeedControlsConfig.WarpMove());
            if (!warpRoot.gameObject.activeSelf) warpRoot.gameObject.SetActive(true);
            warpRoot.localScale = Vector3.one * (ZineFeedback.ReduceMotion ? 1f : 1f + .045f * Mathf.Abs(Mathf.Sin(now * 5f)));
        }

        void RefreshSpeed()
        {
            float speed = CurrentSpeed();
            ZineText.Set(speedNumber, Mathf.RoundToInt(speed).ToString());
            float multiplier = SpeedModifierBus.MomentumDamageMultiplier;
            if (float.IsNaN(multiplier) || multiplier < 1f) multiplier = 1f;
            int tenths = speed > SpeedHudOverlay.MomentumBadgeSpeed && multiplier >= 1.05f ? Mathf.RoundToInt(multiplier * 10f) : 0;
            bool ready = SpeedHeat.Live && SpeedHeat.Meter.Ready, warping = SpeedHeat.Warping;
            ZineText.Set(speedExtra, tenths > 0 ? "×" + (tenths / 10f).ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) : "");
            // HEAT lives on the gloves; the band only says so when there is a WARP to spend.
            if (warping || ready) ZineText.Set(speedExtra, "");
            int charges = Mathf.Clamp(SpeedModifierBus.BoostCharges, 0, ChargePips);
            for (int i = 0; i < ChargePips; i++) { bool on = i < charges; if (chargePips[i].gameObject.activeSelf != on) chargePips[i].gameObject.SetActive(on); }

            // Meter: the live boost when one runs, else jet fuel in the air, else sprint. Never an empty decoration.
            var kind = SpeedModifierBus.ActiveBoostKind;
            float remaining = SpeedModifierBus.ActiveBoostRemaining, duration = Mathf.Max(.01f, SpeedModifierBus.ActiveBoostDuration);
            bool boosting = kind != SpeedBoostKind.None && remaining > 0f;
            bool fuel = !boosting && rig != null && rig.ShowJetpackFuel;
            float value; string label; Color colour;
            if (boosting) { value = remaining / duration; label = "BOOST"; colour = ZineTheme.Gold; }
            else if (fuel) { value = rig.JetpackFuel; label = "JET"; colour = ZineTheme.Silver; }
            else if (stamina >= 0f && maxStamina > 0f) { value = Mathf.Clamp01(stamina / maxStamina); label = "RUN"; colour = ZineTheme.Silver; }
            else { value = 0f; label = ""; colour = ZineTheme.Silver; }
            ZineText.Set(meterLabel, warping || ready ? "WARP!" : label);
            meterLabel.color = boosting || warping || ready ? ZineTheme.Gold : ZineTheme.Paper;
            meterBar.Show(label.Length > 0);
            if (label.Length > 0) meterBar.Set(value, colour);
            bool low = label.Length > 0 && value < LowMeter;
            if (meterLow.gameObject.activeSelf != low) meterLow.gameObject.SetActive(low);
        }

        static string RewardName(SpeedKillstreakKind kind)
        {
            switch (kind)
            {
                case SpeedKillstreakKind.Uav: return "UAV";
                case SpeedKillstreakKind.GroundDrone: return "GROUND DRONE";
                case SpeedKillstreakKind.FpvDrone: return "ULTRALIGHT";
                default: return "";
            }
        }

        /// <summary>The real deploy input from the Controller Mapping setting, in words (default: either empty hand at the ear, squeeze grip).</summary>
        public static string StreakInputHint()
        {
            switch (SpeedControlsConfig.KillstreakTrigger)
            {
                case SpeedKillstreakTrigger.HandToEarGrip: return "hand to ear + grip";
                case SpeedKillstreakTrigger.Off: return "streak input is off";
                default: return SpeedControlsConfig.KillstreakTriggerLabel().ToLowerInvariant();
            }
        }

        void RefreshStreak()
        {
            if (Downed) return;
            bool ready = streakReady.Length > 0;
            bool piloting = SpeedModifierBus.FpvControlActive;
            int killsNow = SpeedModifierBus.CurrentKillstreak;
            // The ladder lives in SpeedKillstreakManager (UAV 3, GROUND DRONE 4, ULTRALIGHT 6 since FEEDBACK-b3 item 8).
            int slots = SpeedKillstreakManager.LadderLength, next = slots;
            for (int i = 1; i < slots; i++) if (killsNow < SpeedKillstreakManager.UnlockKills(i)) { next = i; break; }
            int from = next < slots ? SpeedKillstreakManager.UnlockKills(next - 1) : 0, to = next < slots ? SpeedKillstreakManager.UnlockKills(next) : 0;
            segments[Streak].SetTape(ready || piloting ? ZineTheme.Gold : ZineTheme.PaperShown, ZineEdge.Tape);
            string label, big, note;
            if (piloting) { label = "ULTRALIGHT · EXIT"; big = ""; note = SpeedControlsConfig.KillstreakTrigger == SpeedKillstreakTrigger.HandToEarGrip ? "pull handle or ear + grip" : "pull handle or " + StreakInputHint(); }
            else if (ready) { label = ""; big = RewardName(SpeedModifierBus.ReadyKillstreak) + " READY"; note = StreakInputHint(); }
            else
            {
                label = streakActive.Length > 0 ? streakActive.ToUpperInvariant() + " LIVE" : next < slots ? RewardName((SpeedKillstreakKind)next) : "STREAK";
                big = "";
                note = next < slots ? killsNow + "/" + to : killsNow.ToString();
            }
            int need = to - from, have = Mathf.Clamp(killsNow - from, 0, need);
            bool talliesOn = !ready && !piloting && need > 0;
            int shown = talliesOn ? Mathf.Min(need, tallies.Length) : 0;
            bool changed = label != streakLabel.text || big != streakBig.text || note != streakNote.text || shown != shownTallies || have != haveTallies;
            if (!changed) return;
            ZineText.Set(streakLabel, label);
            ZineText.Set(streakBig, big);
            ZineText.Set(streakNote, note);
            shownTallies = shown; haveTallies = have;
            // Tallies toward the next reward, then the count ("1/3").
            for (int i = 0; i < tallies.Length; i++)
            {
                bool on = i < shown;
                if (tallies[i].gameObject.activeSelf != on) tallies[i].gameObject.SetActive(on);
                if (on) tallies[i].sharedMesh = TornMesh.Get(new Vector2(M(.32f), M(1.5f)), 11 + i, ZineEdge.Clean, i < have ? ZineTheme.Toner : ZineTheme.Faded);
            }
            float before = streakWidth;
            FitStreak(shown);
            if (!Mathf.Approximately(before, streakWidth)) Layout();
        }

        int shownTallies = -1, haveTallies = -1;

        string raceTime, raceSplit, raceLabel = "SKYJACK";
        internal void SetRaceClock(string time, string split, string label = "SKYJACK")
        {
            if (time == raceTime && split == raceSplit && label == raceLabel) return;
            raceTime = time; raceSplit = split; raceLabel = label;
            RefreshStatus();
        }

        void RefreshStatus()
        {
            string label = "", main = "", sub = "", wide = "";
            Color subColour = ZineTheme.Paper;
            bool paper = false; int hearts = 0;
            if (raceTime != null) { label = raceLabel; main = raceTime; sub = raceSplit; }
            else if (warmup) { label = "WARM-UP"; wide = warmupLine.ToLowerInvariant(); paper = true; }
            else if (waves)
            {
                if (NightOn) { label = nightLabel; main = nightMain; }
                else if (waveBreather) { label = "CLEARED"; main = "NEXT " + waveBreatherSeconds + " s"; }
                else { label = "WAVE " + wave; main = waveAlive + " / " + Mathf.Max(1, waveTotal); }
                hearts = waveMaxLives > 1 && waveMaxLives <= lifeHearts.Length ? waveMaxLives : 0;
                sub = hearts > 0 ? "" : waveMaxLives > 1 ? waveLives + (waveLives == 1 ? " life" : " lives") : "one life";
                // Red only on the last of several lives (the old badge was red in every one-life mode).
                if (waveLives <= 1 && waveMaxLives > 1) subColour = ZineTheme.Enemy;
            }
            else if (match != null && match.Visible)
            {
                // The clock reads on its own ("06:52"; red in the last minute): the word TIME was dead space.
                string clock = match.Clock.StartsWith("TIME ") ? match.Clock.Substring(5) : match.Clock;
                label = clockWarning.Length > 0 ? clockWarning : clock.Length > 0 ? clock : match.Matchup.Length > 0 ? match.Matchup : match.TeamRevive ? "ALIVE" : "SCORE";
                if (Playable.Speed.SpeedRush.On) label += "   X2";
                main = match.Left + " - " + match.Right;
                sub = match.Kills > 0 ? "× " + match.Kills : "";
                if (match.Deaths > 0) sub += (sub.Length > 0 ? "   " : "") + "down " + match.Deaths;
            }
            if (level > 0 && !warmup)
            {
                if (label.Length == 0) { label = "LEVEL"; main = level + " / 5"; }
                else sub = sub.Length > 0 ? "level " + level + "/5  " + sub : "level " + level + " / 5";
            }
            statusOn = label.Length > 0 || main.Length > 0 || sub.Length > 0 || wide.Length > 0;
            if (statusOn)
            {
                if (!Downed) segments[Status].SetTape(paper ? ZineTheme.PaperShown : ZineTheme.Toner, ZineEdge.Tape);
                SetInk(statusLabel, paper ? ZineTheme.Toner : clockWarning.Length > 0 && !waves ? ZineTheme.Enemy : ZineTheme.Faded);
                SetInk(statusMain, ZineTheme.Paper);
                SetInk(statusSub, subColour);
                ZineText.Set(statusLabel, label);
                ZineText.Set(statusMain, main);
                ZineText.Set(statusSub, sub);
                ZineText.Set(statusWide, wide);
                bool wideOn = wide.Length > 0;
                if (statusWide.gameObject.activeSelf != wideOn) statusWide.gameObject.SetActive(wideOn);
                ShowHearts(hearts, waveLives);
                FitStatus();
            }
            Layout();
        }

        void SetInk(TextMeshPro text, Color colour) { inks[text] = colour; text.color = Downed ? ZineTheme.Faded : colour; }

        void RefreshObjective()
        {
            bool on = objective.Length > 0 || previousObjective.Length > 0;
            if (on)
            {
                // A race (or whatever drives the tape live) says what comes next; a match has an objective.
                string word = LiveObjective != null ? "NEXT" : "OBJECTIVE";
                ZineText.Set(objectiveLabel, objective.Length > 0 && objectiveDistance >= 0f ? word + " · " + Mathf.RoundToInt(objectiveDistance) + " M" : word);
                ZineText.Set(objectiveText, objective.ToUpperInvariant());
                ZineText.Set(objectivePrevious, previousObjective.ToLowerInvariant());
                bool struck = objectiveDoneAt >= 0f;
                if (objectiveStrike.gameObject.activeSelf != struck) objectiveStrike.gameObject.SetActive(struck);
                bool prev = previousObjective.Length > 0 && objective.Length == 0;
                if (previousStrike.gameObject.activeSelf != prev) previousStrike.gameObject.SetActive(prev);
                if (objectivePrevious.gameObject.activeSelf != prev) objectivePrevious.gameObject.SetActive(prev);
                FitObjective();
            }
            Layout();
        }

        void RefreshDowned()
        {
            bool down = Downed;
            if (down)
            {
                // Desaturate: every piece goes to paper, inks to faded; HEALTH widens over SPEED's slot with the notice.
                for (int i = 0; i < segments.Length; i++) segments[i].SetTape(i == Health ? ZineTheme.PaperShown : ZineTheme.PaperDarkShown, ZineEdge.Tape);
                foreach (var t in texts) if (t.transform.IsChildOf(pivot) && !t.transform.IsChildOf(radioRoot) && !t.transform.IsChildOf(slamRoot) && !t.transform.IsChildOf(promptRoot)) t.color = ZineTheme.Faded;
                int seconds = Mathf.CeilToInt(Mathf.Max(0f, lifeRemaining));
                ZineText.Set(downNumber, lifeState == "eliminated" || lifeState == "dead" ? "OUT" : lifeState == "respawning" ? "DOWN · " + seconds + " s" : "DOWN");
                ZineText.Set(downNote, lifeState == "downed" ? "crew can pick you up" : lifeState == "fallen" ? "back to the last door" : lifeState == "respawning" ? "back in the air soon" : "wait for the next round");
                downNumber.color = ZineTheme.Toner; downNote.color = ZineTheme.Toner;
                for (int i = 0; i < tallies.Length; i++) if (tallies[i].gameObject.activeSelf) tallies[i].sharedMesh = TornMesh.Get(new Vector2(M(.32f), M(1.5f)), 11 + i, ZineEdge.Clean, ZineTheme.Faded);
                SetHealthChildren(false);
            }
            else if (wasDown)
            {
                SetHealthChildren(true);
                foreach (var t in texts) { Color c; if (inks.TryGetValue(t, out c)) t.color = c; }
                for (int i = 0; i < KillRows; i++) killTexts[i].color = killCrew[i] ? ZineTheme.Crew : ZineTheme.Enemy;
                segments[Objective].SetTape(ZineTheme.MaskTapeShown, ZineEdge.Tape);
                segments[Speed].SetTape(ZineTheme.Toner, ZineEdge.Tape);
                segments[Status].SetTape(warmup ? ZineTheme.PaperShown : ZineTheme.Toner, ZineEdge.Tape);
                healthBar.Value = -1f; shieldBar.Value = -1f;
                wasDown = false;
                Refresh();
                return;
            }
            wasDown = down;
            Layout();
        }

        void SetHealthChildren(bool alive)
        {
            healthLabel.gameObject.SetActive(alive); healthNumber.gameObject.SetActive(alive);
            healthBar.Show(alive); shieldBar.Show(alive && shield >= 0f);
            downNumber.gameObject.SetActive(!alive); downNote.gameObject.SetActive(!alive);
        }

        void NextRadioLine()
        {
            if (radioQueue.Count == 0) { radioRoot.gameObject.SetActive(false); radioUntil = -1f; return; }
            var line = radioQueue.Dequeue();
            ZineText.Set(radioSpeaker, line.Speaker.Length > 0 ? line.Speaker.ToUpperInvariant() : "RADIO");
            radioSpeaker.color = line.Ink;
            radioSpeakerInk.sharedMesh = TornMesh.Get(new Vector2(M(.5f), M(1.5f)), 57, ZineEdge.Clean, line.Ink);
            radioRoot.gameObject.SetActive(true);
            promptRoot.gameObject.SetActive(false);
            Paginate(line.Line);
            radioUntil = Time.unscaledTime + Mathf.Max(2.5f, .07f * line.Line.Length);
            ShowRadioPage(0);
        }

        // A card that wraps past RadioLines rows is split at row starts into pages shown in turn inside the card's hold.
        readonly List<string> radioPages = new List<string>(4);
        readonly List<float> radioPageEnds = new List<float>(4);
        int radioPage;
        float radioStarted;

        /// <summary>Pages of the current radio card (tests): each is at most <see cref="RadioLines"/> wrapped rows.</summary>
        public int RadioPageCount { get { return radioPages.Count; } }

        void Paginate(string text)
        {
            radioPages.Clear(); radioPageEnds.Clear();
            text = text ?? "";
            // Measure with overflow on (ellipsis would report only the rows that fit).
            radioLine.overflowMode = TextOverflowModes.Overflow;
            radioLine.text = text;
            radioLine.ForceMeshUpdate();
            var info = radioLine.textInfo;
            int lines = info.lineCount;
            if (lines <= RadioLines || text.Length == 0) radioPages.Add(text);
            else
            {
                for (int first = 0; first < lines; first += RadioLines)
                {
                    int a = info.characterInfo[info.lineInfo[first].firstCharacterIndex].index;
                    int next = first + RadioLines;
                    int b = next < lines ? info.characterInfo[info.lineInfo[next].firstCharacterIndex].index : text.Length;
                    string page = text.Substring(a, Mathf.Clamp(b - a, 0, text.Length - a)).Trim();
                    if (page.Length > 0) radioPages.Add(page);
                }
                if (radioPages.Count == 0) radioPages.Add(text);
            }
            radioLine.overflowMode = TextOverflowModes.Ellipsis;
            // Each page holds for its share of the characters.
            float total = 0f, acc = 0f;
            foreach (var p in radioPages) total += Mathf.Max(1, p.Length);
            foreach (var p in radioPages) { acc += Mathf.Max(1, p.Length); radioPageEnds.Add(acc / total); }
        }

        void ShowRadioPage(int index)
        {
            radioPage = index;
            if (index == 0) radioStarted = Time.unscaledTime;
            radioLine.text = "";
            ZineText.Set(radioLine, radioPages.Count == 0 ? "" : radioPages[Mathf.Clamp(index, 0, radioPages.Count - 1)]);
        }

        void StepRadioPage(float now)
        {
            if (radioPages.Count <= 1 || radioUntil <= radioStarted) return;
            float k = (now - radioStarted) / (radioUntil - radioStarted);
            int want = 0;
            while (want < radioPageEnds.Count - 1 && k >= radioPageEnds[want]) want++;
            if (want != radioPage) ShowRadioPage(want);
        }

        // ---- live objective (v0.2.1: navigation's R23PlayableLoop.TryGetCampaignObjective) ----
        public delegate bool ObjectiveSource(out Vector3 world, out string action, out float metres);
        /// <summary>The campaign's live destination (bound by the campaign's lit tell); polled 10 times a second so the
        /// OBJECTIVE metres follow the player both ways, stage changes, death and restart. Null outside the campaign.</summary>
        public ObjectiveSource LiveObjective;
        /// <summary>Editor captures only: stands in for <see cref="LiveObjective"/> while set.</summary>
        public static ObjectiveSource ObjectiveOverride;
        float nextObjectivePoll;
        bool labelCampaign;
        public float ObjectiveMetres { get { return objectiveDistance; } }
        /// <summary>The OBJECTIVE tape's label line ("NEXT · 318 M" while a live source is bound).</summary>
        public string ObjectiveLabelCaption { get { return objectiveLabel.text; } }
        /// <summary>Campaign pieces still on the band (objective, previous line, prompt, radio card or queue, live source).</summary>
        public bool HasCampaignState { get { return LiveObjective != null || objective.Length > 0 || previousObjective.Length > 0 || promptRoot.gameObject.activeSelf || radioRoot.gameObject.activeSelf || radioQueue.Count > 0; } }

        /// <summary>
        /// v0.2.2 mode teardown: the campaign has ended (home, map change, Quick Match). Drops everything only the
        /// campaign puts on the band: the live objective source, objective and previous line, the objective prompt and
        /// the radio card with its queued lines. Health, speed, streak, status, kill feed and slams are left alone.
        /// </summary>
        public void ClearCampaign()
        {
            LiveObjective = null;
            SetRaceClock(null, null);
            objective = ""; previousObjective = ""; objectiveDistance = -1f; objectiveDoneAt = -1f;
            promptUntil = -1f; promptRoot.gameObject.SetActive(false);
            radioQueue.Clear(); radioUntil = -1f; radioPages.Clear(); radioPageEnds.Clear(); radioPage = 0;
            radioRoot.gameObject.SetActive(false);
            objectiveStrike.gameObject.SetActive(false); previousStrike.gameObject.SetActive(false); objectivePrevious.gameObject.SetActive(false);
            ZineText.Set(objectiveText, ""); ZineText.Set(objectivePrevious, ""); ZineText.Set(objectiveLabel, "OBJECTIVE");
            RefreshObjective();
        }

        void PollLiveObjective(float now)
        {
            if (now < nextObjectivePoll) return;
            nextObjectivePoll = now + .1f;
            // v0.2.2: the tape's mode word follows the bound source even while the metres stand still.
            bool campaignBound = LiveObjective != null;
            if (campaignBound != labelCampaign) { labelCampaign = campaignBound; RefreshObjective(); }
            var source = ObjectiveOverride ?? LiveObjective;
            if (source == null || objectiveDoneAt >= 0f) return;
            Vector3 world; string action; float metres;
            bool live = false;
            try { live = source(out world, out action, out metres); }
            catch { live = false; action = ""; metres = -1f; }
            if (live)
            {
                // The navigation action is authoritative (it adds steps such as PICK UP HESTER); the band follows it.
                if (!string.IsNullOrEmpty(action) && !string.Equals(action, objective, System.StringComparison.OrdinalIgnoreCase))
                {
                    // Same step reworded while its prompt is still up: swap the words quietly. A new step prompts.
                    if (objective.Length > 0 && promptUntil > now)
                    {
                        objective = action; objectiveDistance = metres;
                        ZineText.Set(promptText, action.ToUpperInvariant());
                        RefreshObjective();
                    }
                    else SetObjective(action, metres);
                    return;
                }
                if (Mathf.RoundToInt(metres) != Mathf.RoundToInt(objectiveDistance)) { objectiveDistance = metres; RefreshObjective(); }
            }
            else if (objectiveDistance >= 0f) { objectiveDistance = -1f; RefreshObjective(); }
        }

        // ------------------------------------------------------------------ per frame

        void LateUpdate()
        {
            float now = Time.unscaledTime, dt = Time.unscaledDeltaTime;
            FollowHead(dt);
            if (!Downed) RefreshSpeed();
            StepWarpPrompt(now);
            if (SpeedModifierBus.FpvControlActive || streakReady.Length > 0 || streakActive.Length > 0) RefreshStreak();

            if (slamStarted >= 0f)
            {
                float t = now - slamStarted;
                // Posters just opened under a title that was already up: it leaves now.
                bool posters = Playable.Speed.SpeedPosters.Open; if (posters && !slamPosters && t > .3f) slamLength = Mathf.Min(slamLength, t); slamPosters = posters;
                float leave = posters ? .12f : .25f; if (t >= slamLength + leave) { slamStarted = -1f; slamRoot.gameObject.SetActive(false); }
                else if (t > slamLength)
                {
                    // Shrinks down into the band (a quarter second); with reduce motion it simply ends.
                    float k = ZineFeedback.ReduceMotion ? 1f : (t - slamLength) / leave;
                    // Over open posters it goes up and out instead, never across them.
                    PlaceSlam(posters ? slamAt + 12f * k : Mathf.Lerp(slamAt, ZineTheme.HudBandTop, k), Mathf.Lerp(1f, .35f, k));
                }
                else PlaceSlam(slamAt = Mathf.MoveTowards(slamAt, SlamHome, Time.unscaledDeltaTime * 70f), ZineFeedback.ReduceMotion ? 1f : 1f + .12f * Mathf.Clamp01(1f - t / .12f));
            }

            if (radioUntil >= 0f && now >= radioUntil) NextRadioLine();
            else if (radioUntil >= 0f) StepRadioPage(now);
            PollLiveObjective(now);
            if (promptUntil >= 0f && now >= promptUntil) { promptUntil = -1f; promptRoot.gameObject.SetActive(false); }
            if (objectiveDoneAt >= 0f && now - objectiveDoneAt >= ObjectiveDoneSeconds)
            {
                previousObjective = objective; objective = ""; objectiveDoneAt = -1f; objectiveDistance = -1f;
                RefreshObjective();
            }
            for (int i = 0; i < KillRows; i++)
                if (killRows[i].gameObject.activeSelf && now - killAt[i] > KillSeconds) { killRows[i].gameObject.SetActive(false); if (i < kills) kills = i; }
            if (radioRoot.gameObject.activeSelf)
                for (int i = 0; i < signalBars.Length; i++) signalBars[i].gameObject.SetActive(ZineFeedback.ReduceMotion || ((int)(now * 4f) + i) % 5 != 0);
        }

        /// <summary>Head-locked with a soft 0.15 s rotation lag, clamped to 8°; none with reduce motion.</summary>
        void FollowHead(float dt)
        {
            if (head == null) return;
            var target = head.rotation;
            if (!lagReady || ZineFeedback.ReduceMotion || dt <= 0f) { lagged = target; lagReady = true; }
            else
            {
                lagged = Quaternion.Slerp(lagged, target, 1f - Mathf.Exp(-dt / LagSeconds));
                if (Quaternion.Angle(lagged, target) > MaxLagDegrees) lagged = Quaternion.RotateTowards(target, lagged, MaxLagDegrees);
            }
            pivot.localRotation = Quaternion.Inverse(head.rotation) * lagged;
            pivot.localPosition = Vector3.zero;
        }

        void OnEnable() { lagReady = false; }
    }
}
#endif
