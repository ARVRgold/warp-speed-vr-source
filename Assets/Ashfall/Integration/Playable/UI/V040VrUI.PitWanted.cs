#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>The pictures of THE PIT (Resources/Warp030/pit, made by tools/speed-pit/menu_art.py): one sheet with every foe, and a picture of each floor.</summary>
    internal static class PitArt
    {
        [Serializable] internal sealed class Shot { public string id, name, line; public float x, y, w, h; public bool ready; [NonSerialized] public Sheet from; }
        [Serializable] internal sealed class Sheet { public string texture = "foes"; public float width = 1, height = 1; public Shot[] places; }
        static Dictionary<string, Shot> shots; static readonly string[] sheets = { "foes", "foes_tour" }; // levels 0 to 3, and the WORLD TOUR

        internal static Texture2D Foes(Shot s) { return s == null ? null : WarpArt.Art("pit", s.from.texture); }
        internal static Texture2D Floor(int i) { return WarpArt.Art("pit", PitCareer.Secret(i) ? "secret" : i == PitCareer.PartyRow ? Speed.Pit.Floors.AfterParty.Name : PitFloors.All[Mathf.Clamp(i, 0, PitFloors.All.Length - 1)]); }
        internal static Shot Find(string id)
        {
            if (shots == null)
            {
                shots = new Dictionary<string, Shot>(StringComparer.Ordinal);
                foreach (string name in sheets) { var text = Resources.Load<TextAsset>("Warp030/pit/" + name); try { if (text != null) { var sheet = JsonUtility.FromJson<Sheet>(text.text); foreach (var s in sheet.places) { s.from = sheet; shots[s.id] = s; } } } catch (Exception e) { Debug.LogWarning("PIT pictures " + name + ": " + e.Message); } }
            }
            Shot shot; return id != null && shots.TryGetValue(id, out shot) ? shot : null;
        }
        internal static Rect Uv(Shot s) { return new Rect(s.x / s.from.width, 1f - (s.y + s.h) / s.from.height, s.w / s.from.width, s.h / s.from.height); }
    }

    /// <summary>One card on the wall: who, one dry line, and what helps.</summary>
    internal sealed class PitCard
    {
        internal string Id, Name, Line, Weak; internal int Floor;
        PitCard(int floor, string row) { var p = row.Split('|'); Floor = floor; Id = p[0]; Name = p[1]; Line = p[2]; Weak = p[3]; var shot = PitArt.Find(Id); if (shot != null && !string.IsNullOrEmpty(shot.line) && shot.line.Length <= 46) Line = shot.line; } // its maker's own line, if it is short enough
        /// <summary>For the small cards: two short words are easier to read than a long one.</summary>
        internal string Stacked { get { return Id == "staplegator" ? "STAPLE GATOR" : Id == "ghostwriter" ? "GHOST WRITER" : Id == "brollybat" ? "BROLLY BAT" : Name; } }
        static PitCard[][] all;
        internal static PitCard[] On(int floor) { if (all == null) { all = new PitCard[rows.Length][]; for (int f = 0; f < rows.Length; f++) { int n = f; all[f] = Array.ConvertAll(rows[f], r => new PitCard(n, r)); } } return all[floor]; }
        internal static PitCard Find(string id) { for (int f = 0; f < rows.Length; f++) foreach (var c in On(f)) if (c.Id == id) return c; return null; }
        internal static int Count { get { int n = 0; for (int f = 0; f < rows.Length; f++) if (!PitCareer.Secret(f)) n += rows[f].Length; return n; } }
        internal static int Met { get { int n = 0; for (int f = 0; f < rows.Length; f++) n += MetOn(f); return n; } }
        internal static int MetOn(int floor) { int n = 0; var p = ProgressionRuntime.Service.Profile; foreach (var c in On(floor)) if (p.PitFoeCount(c.Id) > 0) n++; return n; }

        // In the order you meet them, the boss last. What helps is what the brains in Speed/Pit/Brains really do.
        static readonly string[][] rows =
        {
            new[]
            {
                "pigeon|CARRIER PIGEON|Delivers. Mostly on your head.|SHOOT THE LEADER", "spotter|SPOTTER|Saw you first. Will tell everyone.|BREAK THE LAMP", "dish|COLD DISH|Best served from far away.|GET BEHIND IT",
                "cableguy|CABLE GUY|Comes between eight and never.|LET GO, THEN CUT HIM", "hotair|HOT AIR|Self inflated.|OPEN THE FOUR VALVES", "headliner|THE HEADLINER|Goes on last. Goes on and on.|THE FUSE BOXES ON HIS BACK",
            },
            new[]
            {
                "oddsock|ODD SOCK|Lost its twin in the dryer. Blames you.|HIT IT WHEN IT DUCKS", "binbelly|BIN BELLY|Eats everything. Keeps nothing down.|POP HIM FROM AFAR", "brollybat|BROLLY BAT|Brings its own bad weather.|WAIT UNTIL IT FOLDS",
                "popstar|POP STAR|Full of itself. Handle with tacks.|BAT IT BACK", "jackrat|JACK RATS|Two rats, one cable. Do not trip.|LOW: JUMP. HIGH: DUCK", "klepto|KLEPTO|Has your time. And your gun.|SWAT HIM WHEN HE GLOATS",
                "lockjaw|LOCKJAW|What goes in stays in.|HIT THE TONGUE", "boxershorts|BOXER SHORTS|Undefeated. Unwashed.|AFTER THE HOOK HE IS OPEN", "cartblanche|CART BLANCHE|No brakes. No list. No mercy.|STEP ASIDE, HIT THE BELLY",
                "stompers|STOMPERS|Left and wrong.|JUMP THE RING", "moptop|MOP TOP|Wipes the floor with you.|LET HIM GET DIZZY", "sircuddles|SIR CUDDLES|He only wants a hug. A long one.|PUNCH THE SEAM",
                "bside|B-SIDE|It plays the other one.|HIT THE NECK WHILE IT PLAYS", "coatcheck|COAT CHECK|May I take your coat? And your arms?|SHOOT THE HAT OFF", "baggageclaim|BAGGAGE CLAIM|Keep your hands and feet with you.|HIT THE OPEN LIDS",
                "sucker|SUCKER|It never forgets a crumb.|FEED IT A BALLOON", "mamahoard|MAMA HOARD|She keeps everything. You are next.|BREAK THE THREE LOCKS",
            },
            new[]
            {
                "sunnyside|SUNNY SIDE|Best served on your face.|HIT IT IN THE AIR", "popper|POPPER|Medium rare, fully loaded.|BAT THE TOAST BACK", "knifeblock|KNIFE BLOCK|Five knives. One idea. Then no knives.|RUSH IT WHEN IT IS EMPTY",
                "icescream|ICE SCREAM|Dropped once. Never got over it.|HIT IT WHILE IT HOWLS", "hotdog|HOT DOG|Best in show. Worst in stomach.|JUMP, THEN HIT THE HEAD", "coldsnap|COLD SNAP|Keeps everything. Forgives nothing.|SHOOT THE LAMP INSIDE",
                "nigiri|NIGIRI|Small rice. Big sword. Bigger ego.|BLOCK ON THE BEAT", "wokstar|WOK STAR|Thirty years a master. Never washed up.|STOP THREE CUTS", "silverservice|SILVER SERVICE|Would sir care for a bomb?|WAIT UNTIL HE SERVES",
                "calamari|CALAMARI DAMAGE|He was here before the plumbing.|CUT THREE ARMS", "discjockey|DISC JOCKEY|Takes requests. Never plays them.|DUCK THE SLICE TWICE", "kernel|KERNEL|Drafted yesterday. Popping today.|KNOCK HIM AWAY",
                "colonelkernel|COLONEL KERNEL|Never popped under pressure.|SHOOT THE COLONEL FIRST", "pinch|PINCH|You are on the menu.|GET BEHIND HIM", "hothead|HOTHEAD|Rated five peppers. Wanted six.|STEP BACK WHEN HE BURSTS",
                "wobble|WOBBLE|Dessert. Yours or his.|CUT HIM. BULLETS STICK", "smoothie|SMOOTHIE OPERATOR|Everyone gets drawn to him.|SHOOT INTO THE JAR", "cordonbleugh|CORDON BLEUGH|Eight arms, no hygiene.|CUT THE ARMS, THEN THE HAT",
            },
            new[]
            {
                "yesman|YES MAN|Agrees with everyone. Mostly his boss.|KNOCK HIS HEAD OFF", "staplegator|STAPLEGATOR|Holds things together. Your feet, say.|JUMP ON ITS BACK", "copycat|COPYCAT|Never had an idea of its own.|THE WARM BELLY IS REAL",
                "groupie|GROUPIE|Has stood behind you all evening.|NEVER LOOK AWAY", "spindoctor|SPIN DOCTOR|Nobody lost. They came second to last.|HIT HIM FIRST", "talkinghead|TALKING HEAD|More after the break. There is no break.|LOW: JUMP. HIGH: DUCK",
                "tapeworm|TAPEWORM|Recorded over your birthday.|LOOK UP. HIT IT HARD", "loanshark|LOAN SHARK|Low rates. Many teeth.|CLIMB ON THE FURNITURE", "boybanned|BOY BANNED|Four faces, one haircut.|DROP ALL FOUR AT ONCE",
                "mrtick|MR TICK|Always on time. Never invited.|BLOCK ON FOUR", "subwoofer|SUB WOOFER|His bark is worse. Much worse.|HIT HIM WHEN HE INHALES", "bouncer|THE BOUNCER|Not with those shoes.|RUN ROUND HIM",
                "levels|THE LEVELS|Up and down, up and down.|HIT THE BAR THAT IS UP", "ghostwriter|GHOSTWRITER|Wrote all your hits. Wants them back.|HIT IT WHILE IT WRITES", "cease|CEASE|Objects to everything you fire.|USE A BLADE",
                "desist|DESIST|Objects to everything that touches him.|USE A GUN", "hush|MISTER HUSH|Took your voice. Will not say why.|WAKE THE AMPS", "bighush|THE BIG HUSH|Ssssssh.|LOUDER",
            },
            new[]
            {
                "pufferpunk|PUFFER PUNK|Blows up over nothing.|BAT IT WHILE IT IS ROUND", "moray|MORAY MI|When an eel bites your heel.|LISTEN FOR THE HOLE THAT HUMS", "bottombouncer|BOTTOM BOUNCER|You are not on his list. Nobody is.|CUT THE HOSE ON HIS BACK",
                "hammerhead|HAMMERHEAD|Every problem looks like you.|LET IT HIT THE WALL", "jellyroll|JELLY ROLL|Shocking taste in music.|PASS WHEN IT IS DARK", "school|SCHOOL OF ROCK|Forty small fish. One big opinion.|USE A SHOTGUN",
                "pearl|PEARL CLUTCHER|How dare you. How very dare you.|HIT THE PEARL WHEN IT IS RED", "hungerpang|HUNGER PANG|It rings for dinner. You are dinner.|HIT THE GONG BEFORE IT RINGS", "butterflies|BUTTERFLIES|You always get them when you are nervous.|SWAT THEM. SHAKE YOUR HAND",
                "angler|THE ANGLER|He can make you huge, kid.|HIT THE LURE. FEED HIM MINES",
            },
            new[]
            {
                "ufo|FRYING OBJECT|Unidentified. Smells of breakfast.|BAT IT FROM BELOW", "cosmonaught|COSMO-NAUGHT|Shaken. Never once stirred.|BREAK THE GLASS WHEN HE LAUGHS", "moonwalker|MOONWALKER|Always leaving. Never gone.|HIT THE FACE WHEN HE TURNS",
                "cometbro|COMET ME BRO|Skips leg day. Has no legs.|LET HIM RUN OUT OF BREATH", "masshysteria|MASS HYSTERIA|Five small worlds, one big panic.|FEED IT SOMETHING HEAVY", "rover|ROVER|Good boy. On the wrong planet.|THROW SOMETHING, HIT HIS BACK",
                "ringmaster|RINGMASTER|Put a ring on it. Then threw it.|HIT HIM WHEN HIS RINGS ARE OUT", "supernova|SUPER NOVA|Nova does not do mornings.|THE CROWN, THEN MOONS",
            },
            new[]
            {
                "fan|FAN CLUB|In the queue since they died.|HIT THE GREEN EAR", "bellhop|DEAD RINGER|One ring and the whole hotel is up.|SHOOT THE COFFIN LID", "splitends|SPLIT ENDS|Braided together till death. Then some.|CUT THE BRAID",
                "pallbearer|PALLBEARER|He bears. It is a living.|HIT THE COFFIN WHILE HE LOADS", "deadhead|DEADHEAD|Loses his head at every show.|CATCH THE HEAD, THROW IT AWAY", "gravedancer|GRAVE DANCER|Two left feet. Neither of them his.|SHOOT HIS SHOES",
                "misterblister|MISTER BLISTER|He is on a roll. Mind the toes.|A SHOP WINDOW, THEN THE ZIP", "earworm|THE EARWORM|Once in, never out.|SHOOT THE PLUGS, CUT THE LOOPS",
            },
            new[]
            {
                "tolltroll|TOLL TROLL|Exact change only. Or your gun.|SHOOT THE DRAWER WHEN IT OPENS", "sirrender|SIR RENDER|He gives up. Give him a second.|HIT THE HAND WITH THE FLAG", "elfesteem|ELF ESTEEM|Fairest of them all. Just ask him.|BREAK HIS MIRROR",
                "shortfuse|SHORT FUSE|Here for a good time, not a long time.|BAT HIM BACK TO HIS FRIENDS", "catapult|CATAPULT|First the fur balls. Then the cat.|A FIRE ARROW INTO THE ROPE", "spellingbee|SPELLING BEE|Spells anything. Even you.|DUCK. IT HITS HER FRIENDS",
                "treasurejest|TREASURE JEST|You open it. It opens you.|HIT THE JESTER WHEN HE LAUGHS", "knight_e|SIR PLUS|The fifth of four knights.|SHOOT THE RED CREST", "roundtable|THE ROUND TABLE|Everybody gets a turn.|PULL THE LANCE, HIT THE MIDDLE",
                "hoardrock|HOARD ROCK|Has it all. Plays none of it.|FUSES FIRST, THEN HIS BARE CHEST",
            },
            new[]
            {
                "taxidermy|TAXIDERMY|The meter is running. So should you.|HOOK HIS DOOR, HIT THE METER", "jaywalker|JAYWALKER|Looks neither left nor right.|LET HIM WALK INTO THE OTHERS", "alleygator|ALLEY GATOR|Eats out every night.|FEED HIM, THEN HIT THE BELLY",
                "firehydra|FIRE HYDRA|Three heads. One water bill.|HOOK A HEAD, TIE THE KNOT", "watch|NEIGHBORHOOD WATCH|Saw everything. To the second.|HIT HIM ON THE BEAT", "skyscraper|SKY SCRAPER|Four hands. No insurance.|SHOOT THE KNOT IN THE ROPE",
                "trafficjam|TRAFFIC JAM|Strawberry. Thirty cars per jar.|GREEN LIGHT TWICE, THEN THE LID", "kingconga|KING CONGA|Nobody ever asked him to join a band.|HIS FINGERS, THEN THE BOW TIE",
            },
            new[]
            {
                "dustbunny|DUST BUNNY|Allergic to himself.|HIS NOSE, OR ONE BIG BANG", "termite|TERM MITE|Eats the contract, then your cover.|STEP ASIDE, THEN HIS BACK", "sparkplug|SPARK PLUG|Has not been himself since the car.|THE CLICK TURNS HIM OFF TOO",
                "moth|MOTH BALL|Your sweater was delicious.|STEP ASIDE, THEN HER LAMP", "remote|REMOTE CONTROLLER|Six buttons. None of them is OFF.|THE LIT BUTTON, THEN HIS BATTERIES", "clip|PAPER CLIPPER|He bends into anything. He never helps.|HIT HIM WHILE HE BENDS",
                "vacuumtube|VACUUM TUBE|Cleans up. Starts with you.|INTO THE WALL, THEN THE VALVES", "offswitch|THE OFF SWITCH|Your fun has been paused.|BREAK THE RING, HIT THE FACE",
            },
        };
    }

    /// <summary>WANTED: everybody you met in THE PIT, a page for each floor.</summary>
    public sealed partial class R23VrUI
    {
        int wantedFloor = -1; string wantedFoe; bool wantedFromDone;
        /// <summary>For captures and tests.</summary>
        public void OpenWanted(int floor, string foe) { wantedFloor = floor; wantedFoe = foe; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Wanted); }

        static readonly Color[][] pitInks = { new[] { ZineTheme.Hex(0x3B8FDB), ZineTheme.Hex(0xF0862E), ZineTheme.Hex(0xE8498C) }, new[] { ZineTheme.Hex(0xE2A126), ZineTheme.Hex(0xE8498C), ZineTheme.Hex(0x7F9440) }, new[] { ZineTheme.Hex(0x2FA59A), ZineTheme.Hex(0xE4573D), ZineTheme.Hex(0xE8B23A) }, new[] { ZineTheme.Hex(0x7A4BE0), ZineTheme.Hex(0xA9CF2A), ZineTheme.Hex(0x3E3A5C) }, /* the tour: sea, space, graves, dragons, city, ? */ new[] { ZineTheme.Hex(0x1FA7A0), ZineTheme.Hex(0x2C5FC9), ZineTheme.Hex(0xF2B53A) }, new[] { ZineTheme.Hex(0x7A4BE0), ZineTheme.Hex(0xF06CA8), ZineTheme.Hex(0x35C2C9) }, new[] { ZineTheme.Hex(0x7FA63A), ZineTheme.Hex(0xE8822C), ZineTheme.Hex(0x6B4A9C) }, new[] { ZineTheme.Hex(0xC8442F), ZineTheme.Hex(0x3F8F55), ZineTheme.Hex(0xE2B04A) }, new[] { ZineTheme.Hex(0xF0B429), ZineTheme.Hex(0x2E7BD6), ZineTheme.Hex(0xE4487E) }, new[] { ZineTheme.Hex(0xE8498C), ZineTheme.Hex(0x4AB56A), ZineTheme.Hex(0xE8B23A) } };

        /// <summary>A foe cut out and stuck on; whoever was not met yet is a black shape.</summary>
        MeshRenderer FoePicture(Transform parent, string id, bool met, Vector3 at, Vector2 box, float tilt = 0f)
        {
            var shot = PitArt.Find(id); var sheet = PitArt.Foes(shot); if (shot == null || sheet == null) return null; var r = CutOut(parent, sheet, PitArt.Uv(shot), at, box); r.name = "Foe " + id; r.transform.localRotation = Quaternion.Euler(0, 0, tilt); if (met) return r;
            var m = r.sharedMaterial; m.SetFloat("_Silhouette", 1f); m.SetFloat("_Halftone", 1f); m.SetColor("_HalftoneInk", ZineTheme.OffInk); m.SetColor("_HalftonePaper", ZineTheme.OffInk); return r;
        }

        static readonly Dictionary<string, string[]> pitGuests = new Dictionary<string, string[]> { { "Pit sheet", new[] { "hotair", "binbelly", "sunnyside", "yesman", "pufferpunk", "cosmonaught", "bellhop", "elfesteem", "jaywalker", "dustbunny" } }, { "Wanted sheet", new[] { "pigeon", "popstar", "hothead", "spindoctor", "hammerhead", "moonwalker", "gravedancer", "tolltroll", "watch", "moth" } }, { "Pit results", new[] { "cableguy", "sircuddles", "wobble", "mrtick", "jellyroll", "rover", "fan", "shortfuse", "firehydra", "clip" } }, { "Pit pause sheet", new[] { "spotter", "oddsock", "popper", "groupie", "moray", "ufo", "deadhead", "spellingbee", "skyscraper", "termite" } } };
        /// <summary>Somebody from the floor on show looks over the edge of the sheet; a black shape until you have met.</summary>
        void PitGuest(Transform root, string sheet, Vector2 size, float along)
        {
            string[] ids; if (!pitGuests.TryGetValue(sheet, out ids)) return; var last = sheet == "Pit results" && PitCareer.Report != null ? PitCareer.Report.Last : null; int floor = sheet == "Wanted sheet" ? wantedFloor : sheet == "Pit sheet" ? pitFloor : last != null ? last.Floor.Index : sheet == "Pit pause sheet" && PitNow != null && PitNow.Index >= 0 ? PitNow.Index : PitCareer.Current; if (floor < 0 || floor >= ids.Length) floor = 0; if (PitCareer.Secret(floor)) floor--; string id = ids[floor]; const float tall = .42f; var known = ProgressionRuntime.Service.Profile;
            if (known.PitFoeCount(id) == 0) foreach (var c in PitCard.On(floor)) if (known.PitFoeCount(c.Id) > 0) { id = c.Id; break; } // rather somebody you know
            var at = new Vector3(size.x * .5f * along, size.y * .5f + tall * .22f, .012f);
            bool met = known.PitFoeCount(id) > 0; var r = FoePicture(root, id, met, at, new Vector2(tall, tall)); if (r == null) return;
            if (!met) { var rim = FoePicture(r.transform, id, false, new Vector3(0, 0, .0015f), new Vector2(tall, tall) * 1.09f); var m = rim.sharedMaterial; m.SetColor("_HalftoneInk", ZineTheme.PaperShown); m.SetColor("_HalftonePaper", ZineTheme.PaperShown); rim.sortingOrder = -3; rim.name = "Rim"; } r.name = "Peeking " + id; r.sortingOrder = -2; r.gameObject.AddComponent<V030Peek>().Hang(id, at, new Vector3(0, -tall * .8f, 0), 0f, tall * .4f);
        }

        void BuildWantedSheet()
        {
            title.text = ""; if (wantedFloor < 0) wantedFloor = PitCareer.Current; if (PitCareer.Secret(wantedFloor)) wantedFloor--; /* no faces from there yet */ HangSetlist("V040 wanted", SheetDrop); var size = new Vector2(CircuitWidth, SheetHeight); var profile = ProgressionRuntime.Service.Profile; var sheet = Poster("Wanted sheet", new Vector3(0, SheetHeight * .5f, 0), size, ZineTheme.PaperShown, 641);
            var cards = PitCard.On(wantedFloor); var shown = PitCard.Find(wantedFoe); if (shown == null || shown.Floor != wantedFloor) { shown = cards[0]; foreach (var c in cards) if (profile.PitFoeCount(c.Id) > 0) shown = c; }
            float pad = SetlistPad, y = pad, chipH = W(BottomDeg), gridW = 1.51f, gap = W(.45f); int columns = cards.Length > 10 ? 6 : cards.Length > 8 ? 5 : cards.Length > 6 ? 4 : 3, lines = cards.Length > 10 ? 3 : 2; // a page of few has big pictures
            PosterFit(sheet, size, new[] { "WANTED" }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, gridW * .27f); PosterFit(sheet, size, new[] { PitFloors.Titles[wantedFloor] }, ZineFont.Anton, 1.7f, ZineTheme.Toner, pad + gridW * .27f, y + W(.6f), gridW * .38f, TextAlignmentOptions.Top); PosterFit(sheet, size, new[] { PitCard.Met + " OF " + PitCard.Count + " BEATEN" }, ZineFont.Anton, 1.7f, ZineTheme.Pink, pad + gridW * .65f, y + W(.6f), gridW * .35f, TextAlignmentOptions.TopRight); y += Adv(2.6f) + W(.3f);
            float bottom = size.y - pad - chipH - W(1.3f), cw = (gridW - gap * (columns - 1)) / columns, ch = (bottom - y - gap * (lines - 1)) / lines;
            for (int i = 0; i < cards.Length; i++) WantedCard(sheet, size, cards[i], cards[i] == shown, i, pad + i % columns * (cw + gap), y + i / columns * (ch + gap), new Vector2(cw, ch));
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.25f, chipH), ZineZone.Wall, 642)); back.Activated += delegate { ShowWall(wantedFromDone && PitCareer.Report != null ? WallView.PitDone : WallView.Pit); }; Place(back, size, pad, size.y - pad - chipH, back.Size);
            // Five tabs are as many as are wide enough to hit: with more floors they are a window that moves along, and an arrow says that there is more.
            int all = PitFloors.All.Length - (PitCareer.Secret(PitFloors.All.Length - 1) ? 1 : 0), seen = Mathf.Min(5, all), from = Mathf.Clamp(wantedFloor - seen / 2, 0, all - seen); float tabs = pad + .25f + W(.8f), tab = (gridW - .25f - W(.8f) - gap * (seen - 1)) / seen;
            for (int k = 0; k < seen; k++) { int floor = from + k; string says = k == 0 && floor > 0 ? "<  " + floor : k == seen - 1 && floor < all - 1 ? floor + "  >" : "LEVEL " + floor; var chip = Track(ZineChip.Create(sheet, says, new Vector2(tab, chipH), ZineZone.Wall, 643 + k)); chip.name = "Wanted level " + floor; FitCaption(chip, says.Length > 5 ? 1.2f : 1.45f, 1.12f); /* room for the ring round the chosen one */ chip.SetChosen(floor == wantedFloor); chip.Activated += delegate { wantedFloor = floor; wantedFoe = null; Build(); }; Place(chip, size, tabs + k * (tab + gap), size.y - pad - chipH, chip.Size); }
            WantedPanel(sheet, size, shown, pad + gridW + W(1.1f), pad); LayerHomeWall();
        }

        void WantedCard(Transform sheet, Vector2 size, PitCard c, bool chosen, int index, float x, float y, Vector2 box)
        {
            int count = ProgressionRuntime.Service.Profile.PitFoeCount(c.Id); bool met = count > 0; float m = W(.3f), names = Adv(1.2f) * 2f - W(.3f), print = box.y - m * 2f - names; int seed = 650 + index;
            var root = Child(sheet, "Wanted " + c.Id); root.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.003f);
            TornMesh.Sheet(root, "Card paper", box, seed, ZineEdge.Torn, chosen ? ZineTheme.Lit(ZineTheme.Gaffer) : met ? ZineTheme.PaperShown : ZineTheme.Lit(ZineTheme.Faded), ZineMaterials.World, .0015f); var ink = chosen ? ZineTheme.PaperShown : met ? ZineTheme.Toner : ZineTheme.OffInk;
            var block = TornMesh.Attach(root, "Card print", TornMesh.Get(new Vector2(box.x - m * 2f, print), seed + 20, ZineEdge.Clean, ZineTheme.Lit(met ? pitInks[c.Floor][index % 3] : ZineTheme.Hex(0x7B756A))), ZineMaterials.World, -.0012f, 1); block.transform.localPosition = new Vector3(0, box.y * .5f - m - print * .5f, -.0012f);
            FoePicture(root, c.Id, met, new Vector3(0, box.y * .5f - m - print * .5f, -.002f), new Vector2(box.x - m * 2f - W(.2f), print - W(.2f)), index % 2 == 0 ? 1.5f : -2f);
            string name = met ? c.Stacked : "?"; int cut = name.LastIndexOf(' '); float ty = m + print + W(.3f);
            if (cut > 0) { PosterFit(root, box, new[] { name.Substring(0, cut) }, ZineFont.Anton, 1.2f, ink, m, ty, box.x - m * 2f, TextAlignmentOptions.Top); PosterFit(root, box, new[] { name.Substring(cut + 1) }, ZineFont.Anton, 1.2f, ink, m, ty + Adv(1.1f), box.x - m * 2f, TextAlignmentOptions.Top); }
            else PosterFit(root, box, new[] { name }, ZineFont.Anton, 1.3f, ink, m, ty + Adv(.5f), box.x - m * 2f, TextAlignmentOptions.Top);
            if (met) NameScrap(root, box, new[] { Thousands(count) }, box.x - W(1.0f), W(.9f), W(4.4f), seed + 40, -5f, ZineFont.Anton, 1.15f);
            PosterTarget(root, box, c.Id, 0, 0, box, seed + 60, delegate { wantedFoe = c.Id; Build(); });
        }

        void WantedPanel(Transform sheet, Vector2 size, PitCard c, float x, float y)
        {
            var profile = ProgressionRuntime.Service.Profile; int count = profile.PitFoeCount(c.Id); bool met = count > 0; float w = size.x - x - SetlistPad, h = size.y - y - SetlistPad, m = W(.7f), inner = w - m * 2f, tx = x + m, ty = y + m;
            var paper = TornMesh.Attach(sheet, "Wanted panel", TornMesh.Get(new Vector2(w, h), 646, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1); paper.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            bool two = met && c.Name.Length > 11 && c.Name.IndexOf(' ') > 0; float art = inner * (two ? .92f : 1.08f); int index = Array.IndexOf(PitCard.On(c.Floor), c); /* a name in two lines: the picture gives way, not what they say */ var at = new Vector3(-size.x * .5f + tx + inner * .5f, size.y * .5f - ty - art * .5f, -.002f);
            TornMesh.Attach(sheet, "Wanted print", TornMesh.Get(new Vector2(inner, art), 647, ZineEdge.Clean, ZineTheme.Lit(met ? pitInks[c.Floor][index % 3] : ZineTheme.Hex(0x7B756A))), ZineMaterials.World, -.002f, 1).transform.localPosition = at; FoePicture(sheet, c.Id, met, at + new Vector3(0, 0, -.001f), new Vector2(inner - W(.8f), art - W(.8f)));
            ty += art + W(.8f); PosterFit(sheet, size, new[] { met ? "BEATEN " + (count == 1 ? "ONCE" : count == 2 ? "TWICE" : Thousands(count) + " TIMES") : "NOT BEATEN YET" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.25f);
            string name = met ? c.Name : "WHO IS THIS?"; int cut = name.LastIndexOf(' '); if (cut > 0 && name.Length > 11) { PosterFit(sheet, size, new[] { name.Substring(0, cut) }, ZineFont.Anton, 2.1f, ZineTheme.Gold, tx, ty, inner); ty += Adv(1.95f); PosterFit(sheet, size, new[] { name.Substring(cut + 1) }, ZineFont.Anton, 2.1f, ZineTheme.Gold, tx, ty, inner); } else PosterFit(sheet, size, new[] { name }, ZineFont.Anton, 2.3f, ZineTheme.Gold, tx, ty, inner); ty += Adv(2.1f) + W(.3f);
            float foot = met ? W(.4f) + Adv(1.15f) + W(4.9f) : 0f, room = y + h - m - foot - ty; PosterWrap(sheet, size, met ? c.Line : "Somewhere on level " + c.Floor + ". It has heard of you.", ZineFont.Marker, 1.35f, ZineTheme.PaperShown, tx, ty, inner, Mathf.Min(room, W(8.4f))); if (!met) return;
            ty = y + h - m - foot + W(.4f); PosterText(sheet, size, "WHAT HELPS", ZineFont.BarlowBold, 1.15f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.15f) + W(.1f); PosterWrap(sheet, size, c.Weak, ZineFont.Anton, 1.75f, ZineTheme.PaperShown, tx, ty, inner, W(4.9f));
        }
    }
}
#endif
