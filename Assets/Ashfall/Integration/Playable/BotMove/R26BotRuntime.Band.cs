#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    // 0.3.0: the band is in every match. The five rivals you race also turn up in fights, each with a temper of their own;
    // behind them comes the road crew. In an ALL-NIGHTER the crowd is named after what it does.
    public sealed partial class R26BotRuntime
    {
        static readonly string[] BandNames = { "TREBLE", "BASS", "ALTO", "TENOR", "REED", "SPLICE", "HISS", "FLUTTER", "ROADIE", "DITTO", "SMUDGE", "WOW" };
        static readonly SpeedBotArchetype[] BandTempers = { SpeedBotArchetype.SkyAce, SpeedBotArchetype.TacticalAnchor, SpeedBotArchetype.FlankStalker, SpeedBotArchetype.GroundRusher, SpeedBotArchetype.CoverSniper };

        /// <summary>The name a bot goes by, on every screen and every device.</summary>
        public static string BandName(int index) { return index >= 0 && index < BandNames.Length ? BandNames[index] : "BOT " + (index + 1); }

        /// <summary>The five of the band always play like themselves; the crew is dealt a temper per match.</summary>
        SpeedBotPersonality Temper(Bot bot, int salt = 0)
        {
            int seed = (int)(boundEpoch & 0x7FFFFFFF) ^ boundRound * 31 ^ salt;
            return bot.Index < BandTempers.Length && !IsWaveMatch ? SpeedBotPersonality.CreatePinned(BandTempers[bot.Index], bot.Index, seed) : SpeedBotPersonality.Create(bot.Index, Team(bot), seed);
        }

        /// <summary>"botmove/3" as people say it: a band name, or what they are tonight.</summary>
        public string SpokenName(string id)
        {
            const string prefix = "botmove/"; int index;
            if (id == null || !id.StartsWith(prefix, System.StringComparison.Ordinal) || !int.TryParse(id.Substring(prefix.Length), out index)) return null;
            if (night != null && index >= 0 && index < bots.Count) return NightName(bots[index]);
            return BandName(index);
        }

        string NightName(Bot bot)
        {
            switch (bot.Role)
            {
                case NightRole.Rusher: return "DEADBEAT";
                case NightRole.Flyer: return "MOTH";
                case NightRole.Sniper: return "HECKLER";
                case NightRole.Rider: return "COURIER";
                case NightRole.Guest: string who = bot.Puppet is Speed.Boss.SpeedBoss boss ? boss.Id : nightWave.Guest; return who == "headliner" ? "HEADLINER" : NightPlan.GuestName(who); // the kill feed is short; two guests may be on at once
                default: return "CRASHER";
            }
        }

        // ------------------------------------------------------------------ rooftops

        /// <summary>A roof or a ledge with a view of you: high, flat, big enough to stand on, not too close.</summary>
        bool HighSite(R26BotRandom random, out R26Vec at)
        {
            at = R26Vec.Zero; if (loop == null || loop.Rig == null || loop.Map == null || night != null && night.Indoors) return false;
            Vector3 me = loop.Rig.FeetWorld, eye = loop.Rig.Head.transform.position; float best = 4f;
            // In a room a heckler looks for a view of somebody, not always of the host.
            if (onlineHost && humans.Count > 0) { var h = humans[Mathf.Min(humans.Count - 1, (int)random.Range(0f, humans.Count))]; me = h.Feet; eye = h.Head; } var bounds = loop.Map.Bounds;
            for (int i = 0; i < 18; i++)
            {
                float a = random.Range(-3.1416f, 3.1416f), r = random.Range(32f, 95f); var from = new Vector3(me.x + Mathf.Sin(a) * r, me.y + 70f, me.z + Mathf.Cos(a) * r);
                if (from.x < bounds.min.x + 2f || from.x > bounds.max.x - 2f || from.z < bounds.min.z + 2f || from.z > bounds.max.z - 2f) continue;
                RaycastHit top; if (!Physics.Raycast(from, Vector3.down, out top, 90f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) || top.normal.y < .85f || top.distance < 1f) continue;
                bool ledge = true;
                for (int k = 0; k < 4 && ledge; k++)
                {
                    RaycastHit side; Vector3 off = new Vector3(k == 0 ? .8f : k == 1 ? -.8f : 0f, 1f, k == 2 ? .8f : k == 3 ? -.8f : 0f);
                    ledge = Physics.Raycast(top.point + off, Vector3.down, out side, 1.6f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore);
                }
                if (!ledge) continue;
                float rise = Mathf.Min(38f, top.point.y - me.y); bool sees = !Physics.Linecast(top.point + Vector3.up * 1.6f, eye, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore);
                float score = rise + (sees ? 14f : 0f); if (rise < 4f || score <= best) continue;
                best = score; at = R26BotWorldUnity.V(top.point);
            }
            return best > 4f;
        }
    }
}
#endif
