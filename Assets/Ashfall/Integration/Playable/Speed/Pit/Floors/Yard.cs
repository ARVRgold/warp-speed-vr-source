#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>The test yard: any room of any floor, any foe, any thing. Only tests come here.</summary>
    internal sealed class Yard : PitScript
    {
        internal static string OnFloor = "lost-and-found", Room; internal static string[] Who = { "oddsock" }, With = new string[0], Kit = new string[0]; internal static bool Endless; /// <summary>How big the plain yard is.</summary>
        internal static float Wide = 16f, Deep = 20f;
        internal override string Slug { get { return "yard"; } } internal override string Floor { get { return OnFloor; } } internal override string Title { get { return "THE YARD"; } } internal override string[] Cast { get { return Who; } } internal override string[] Things { get { return With; } }
        protected override Beat[] Write() { return new[] { B(Room ?? Run.Floor.Rooms[0].Id, "yard", Play) }; }
        IEnumerator Play() { Tell("room", Index(Beats[0].Room)); foreach (string k in Kit) foreach (var b in Run.Bodies) if (b.Owned) b.Take(k, null); while (true) { yield return .5f; if (!Endless) continue; while (Run.Alive > 0) yield return .3f; int i = 0; foreach (string w in Who) Foe(w, "foe" + (1 + i++ % Mathf.Max(1, Marks("foe")))); } }
    }
}
#endif
