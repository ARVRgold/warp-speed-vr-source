using System;
namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>0.4.0 AXE: the shock chord. Three hits in rhythm and the guitar rings out: everybody within Radius stands still for Seconds.</summary>
    public static class R33Chord
    {
        public const string Kind="chord";
        public const float Radius=3f,Seconds=.8f,Rest=2.5f; // Rest: after a chord nobody can be held again for this long (host), so two axes cannot lock a player.
        public const float Fastest=.5f,Slowest=1.6f;        // the gap between two hits of one rhythm, in seconds
        /// <summary>Walls and panels do not keep time: only somebody who feels it does.</summary>
        public static bool Counts(string target){return !String.IsNullOrEmpty(target)&&!target.StartsWith("panel/",StringComparison.Ordinal);}
        /// <summary>The host's answer to a shot that left while its shooter was already held (a quarter second of grace for the way).</summary>
        public static bool Holds(double from,double until,double stamp){return stamp>from+.25&&stamp<until;}
    }
    /// <summary>Counts hits whose gaps are between Fastest and Slowest. A hit out of time starts again at one.</summary>
    public struct R33ChordCount
    {
        int beats;float last;bool any;public bool Rang;
        public void Hit(float now,int every){float gap=now-last;beats=any&&gap>=R33Chord.Fastest-.001f&&gap<=R33Chord.Slowest?beats+1:1;last=now;any=true;if(beats>=every){beats=0;any=false;Rang=true;}}
        public int Beats(float now){return any&&now-last<=R33Chord.Slowest?beats:0;}
    }
}
