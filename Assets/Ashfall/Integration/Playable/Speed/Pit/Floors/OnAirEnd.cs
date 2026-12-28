#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// The end of level 0. The song goes out, the city sings; three posters say what there is to do in this game; a red button at the height of a hand. And then MISTER HUSH has had enough: lamp by lamp it gets dark, he takes the song apart, and you go down the trash chute, to where LOST AND FOUND begins.
    /// The fall is black, with sounds, buzzing hands and one line: nothing moves before anybody's eyes.
    /// </summary>
    internal sealed partial class OnAir
    {
        const int Posters = 3; static readonly string[] Poster = Names("poster", Posters); int posters; readonly bool[] askedPoster = new bool[Posters + 1]; int told; float black, blackTo, blackBy = 1f, thumpAt = -1f; int thumps; bool falling;
        void NoEnd() { posters = 0; told = 0; Array.Clear(askedPoster, 0, askedPoster.Length); black = blackTo = 0f; thumpAt = -1f; thumps = 0; falling = false; }

        /// <summary>Roof by roof the city switches its lights on and the crowds sing the last chorus.</summary>
        IEnumerator Encore()
        {
            Tell("hush", 0, 0); Tell("ending", 1); yield return 1.6f; Play(15, "last chorus"); Say("r_l0_10_listen"); Slam("ON AIR", "THE WHOLE CITY HEARS IT"); int crowds = 0; for (int i = 1; i <= 12; i++) { Tell("light", i); if (i % 2 == 0) Tell("crowd", ++crowds); yield return .9f; }
            Give(PitPowers.All); Vector3 kit = Mark("kit"); Stand("drumkit", "drumkit", kit, MarkYaw("kit")); Playable("drumkit"); for (int i = 1; i <= Posters && HasMark(Poster[i]); i++) Stand(Poster[i], i == 1 ? "poster_pit" : i == 2 ? "poster_circuit" : "poster_records", Mark(Poster[i]), MarkYaw(Poster[i]));
            Say("r_l0_10_posters"); Goal("TOUCH A POSTER"); Errand = Mark(Or("poster2", "kit")); told = 0; Tell("posters", 1); float idle = 0f, all = 0f; bool song = true;
            // Whoever does not touch any hears about them one after the other.
            while (told != 14 && all < 100f) { all += Dt; idle += Dt; if (idle > (told == 0 ? 14f : 8.5f)) for (int i = 1; i <= Posters; i++) if ((told & 1 << i) == 0) { About(i); break; } if (told != heard_) { heard_ = told; idle = 0f; } Ends(ref song); yield return null; }
            heard_ = 0; for (float t = 0f; t < 4.5f; t += Dt) { Ends(ref song); yield return null; } Tell("posters", 0); Errand = null;
            Say("r_l0_10_drums"); Goal("PLAY THE DRUMS"); bool stand = HasMark("buttontop"); string knob = stand && Run.FoeModels.ContainsKey("redbutton") ? "redbutton" : "lamp_red"; if (stand) Stand("buttonstand", "buttonstand", Mark("buttonstand"), MarkYaw("buttonstand")); Foe(knob, stand ? "buttontop" : "button", stand ? 1 : 0, 1f, null, false); float over = 0f;
            for (float t = 0f; t < 90f && Count(knob) > 0; t += Dt) { if (t > 5f && t - Dt <= 5f) { Slam("STAY AND PLAY", "RED BUTTON: END THE SHOW"); Goal("RED BUTTON: END THE SHOW"); } Ends(ref song); if (Run.Quiet || PitTest.Driving) { over += Dt; if (over > 8f) Smash(knob); } yield return null; }
            Goal(""); if (song) { Cue("song:end", true); Tell("fireworks", 1); yield return 2f; } yield return Blackout();
        }
        int heard_; /// <summary>The song has come to its last bars: the big end, and fireworks.</summary>
        void Ends(ref bool song) { if (song && Run.Score != null && Run.Score.SongPlays && Run.Score.SongBar < 40) { song = false; Cue("song:end", true); Tell("fireworks", 1); } }
        /// <summary>Host: what is this one about? One line, and the same in letters.</summary>
        void About(int i)
        {
            if (i < 1 || i > Posters || (told & 1 << i) != 0) return; told |= 1 << i; Tell("poster", i); if (i == 1) { Say("r_l0_10_pit"); Slam("THE PIT", "THE STORY, LEVEL BY LEVEL"); } else if (i == 2) { Say("r_l0_10_circuit"); Slam("THE CIRCUIT", "RACES AND MATCHES"); } else { Say("r_l0_10_records"); Slam("RECORDS", "YOUR LEVEL AND YOUR PRIZES"); } Goal(told == 14 ? "" : "TOUCH THE NEXT POSTER");
        }

        /// <summary>One lamp after the other, then the song, part by part, then you.</summary>
        IEnumerator Blackout()
        {
            Give(PitPowers.None); Slippery("the show is over"); Tell("fire0"); Play(15, "chorus"); yield return 2.2f; Say("h_l0_10_evening"); yield return 2f; for (int i = 12; i >= 1; i--) { Tell("dark", i); if (i == 9 || i == 7 || i == 5) Gone_(Poster[(11 - i) / 2]); if (i == 3) Gone_("buttonstand"); yield return .16f; } Dim(.32f, 2f); yield return 1.4f;
            Say("h_l0_10_apart"); Slam("LIGHTS OUT", "MISTER HUSH", false); yield return 2.4f; Play(14); Noise("lamp_out", Mark("kit")); Gone_("drumkit"); /* the drums, the bass, the voice */ yield return 1f; Play(12); Noise("lamp_out", Mark("kit")); yield return 1f; Play(8); yield return .9f; Tell("hush", 1, 1); Play(0); Cue("off"); Noise("silence_in", Mark("kit")); yield return 1.4f;
            Say("h_l0_10_trash"); yield return 2.2f; Tell("hush", 0, 0); Tell("black", 100, 70); yield return .9f; Tell("chute", 1); Say("r_l0_10_chute"); Slam("DOWN THE CHUTE", "HOLD ON", false); yield return 4.6f; Tell("school"); yield return .4f;
        }

        /// <summary>Host: he takes the show apart: one more thing goes up in a puff.</summary>
        void Gone_(string prop) { if (!HasMark(prop == "drumkit" ? "kit" : prop)) return; Tell("puff", 0, 0, Mark(prop == "drumkit" ? "kit" : prop)); Away(prop); }

        // ---------------------------------------------------------------- every machine

        bool Ending(string word, int a, int b, Vector3 v)
        {
            switch (word)
            {
                case "posters": posters = a; Array.Clear(askedPoster, 0, askedPoster.Length); return true;
                case "poster": if (a >= 1 && a <= Posters) { askedPoster[a] = true; Prop p; for (int i = 1; i <= Posters; i++) if (props.TryGetValue(Poster[i], out p) && p.Rig != null) { p.Rig.SetBase(i == a ? "lit" : "idle", .3f); if (i == a) p.Rig.Play("hit"); } if (!Run.Quiet) { var at = Place(Poster[a]) + Vector3.up * 1.4f; Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Burst(PitBit.Star, at, 18, 4f, .16f, .7f, gold, 2f); Run.Fx.Pop(PitBit.Ring, at, .6f, 3f, .4f, gold); } } return true;
                case "dark": if (a > 0 && a < litAt.Length) { lit &= ~(1 << a); if (!Run.Quiet) { var at = Place(Light[a]); Run.Sound.Play("lamp_out", at, 1f); Run.Fx.Pop(PitBit.Puff, at, 1f, 5f, .5f, new Color(.1f, .08f, .16f, .7f)); } foreach (var r in crowd) if (!r.Busy && r.Model.Has("hurt")) r.Play("hurt", .8f); } return true;
                case "puff": if (!Run.Quiet) { Run.Fx.Pop(PitBit.Puff, v + Vector3.up, 1f, 4f, .5f, new Color(.16f, .13f, .24f, .9f)); Run.Fx.Burst(PitBit.Puff, v + Vector3.up, 12, 4f, .5f, .8f, new Color(.2f, .17f, .3f, .8f), 1f); Run.Sound.Play("lamp_out", v, .9f); } return true;
                case "fire0": fire = 0f; return true;
                case "black": blackTo = a / 100f; blackBy = 100f / Mathf.Max(1, b); return true;
                case "chute": falling = a != 0; thumpAt = 1.1f; thumps = 0; if (!Run.Quiet) Run.Sound.Flat("whistle_fall", .8f); return true;
                case "school": if (!Run.Quiet && !PitTest.Driving && Me != null) { PlayerPrefs.SetInt(School, 1); PlayerPrefs.Save(); } return true;
            }
            return false;
        }
        void EndFrame(float dt)
        {
            black = Mathf.MoveTowards(black, blackTo, dt * blackBy); if (posters > 0) for (int i = 1; i <= Posters; i++)
            {
                if (askedPoster[i]) continue; Vector3 at; float yaw; if (!Spot(Poster[i], out at, out yaw)) continue; foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing || b is PitPuppet) continue; var you = b as PitSelf; bool near = PitNav.Flat(b.Feet - at).magnitude < .95f; if (you != null && !near) for (int h = 0; h < 2; h++) { var d = you.Hands[h].At - at; near |= PitNav.Flat(d).magnitude < .62f && d.y > .5f && d.y < 2.4f; } if (near) { askedPoster[i] = true; Request("poster", i, at, "", b); break; } }
            }
            if (!falling || thumps >= 4 || (thumpAt -= dt) > 0f) return; thumps++; thumpAt = thumps == 3 ? .9f : .55f + .1f * thumps; if (Run.Quiet) return; Run.Sound.Flat(thumps == 4 ? "boom" : "thump", thumps == 4 ? .6f : .9f); PitSelf.Buzz(thumps & 1, .9f, .14f); if (thumps == 4) PitSelf.Buzz(0, 1f, .25f);
        }
        void DrawEnd(PitFx fx, float beat)
        {
            if (posters > 0) for (int i = 1; i <= Posters; i++) { if (askedPoster[i]) continue; Vector3 at; float yaw; if (Spot(Poster[i], out at, out yaw)) Flat(fx, at + Vector3.up * .05f, .8f + .08f * beat, PitBit.Ring, Fade(gold, .8f)); }
            if (black <= .001f) return; var ink = new Color(.01f, .006f, .02f, Mathf.Clamp01(black)); /* right before the eyes: nothing anybody stands next to or holds shines through */ Vector3 r = Run.Gaze * Vector3.right * 1.6f, u = Run.Gaze * Vector3.up * 1.6f, c = Run.Eye + Run.Gaze * Vector3.forward * .07f; fx.Fill(c - r - u, c - r + u, c + r + u, c + r - u, ink);
        }
    }
}
#endif
