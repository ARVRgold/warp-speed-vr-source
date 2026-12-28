#if UNITY_6000_0_OR_NEWER
namespace Ashfall.Integration.Playable.Networking
{
    public sealed partial class R24LanRemoteAvatar
    {
        /// <summary>0.5.4: their headset shows the Quest menu, or lies on the table. The figure stays where it was, and its sign says so (until 0.5.3 friends vanished into thin air).</summary>
        public bool Away{get;private set;}
        internal void SetAway(bool now){Away=now;}
        /// <summary>What the sign over the head says right now (tests).</summary>
        public string SignText{get{return TeamNameVisible&&remoteName!=null?remoteName.text:"";}}
    }
}
#endif
