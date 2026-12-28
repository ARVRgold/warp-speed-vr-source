using System;
namespace Ashfall.Integration.Playable.Input
{
    // FIST (r23). Grip and trigger held together on a hand make a fist: a support-hand fist hides the tactical map and a
    // dominant-hand fist hides the build tool, so that hand can punch (host punch damage needs grip > .7, R24LanLobby.SampleFists).
    // A fist latches until its trigger is released, so letting go of the grip first never pops the map or a build preview back
    // (a released build preview would place a piece). A hand gripping a wall is never a fist (the author's exception).
    // Unity-free so the latch can be unit-tested.
    public sealed class R26FistGesture
    {
        public const float Grip=.7f,Trigger=.55f,Release=.3f;
        public bool Left {get;private set;}
        public bool Right {get;private set;}
        public void Step(float leftGrip,float leftTrigger,bool leftOnWall,float rightGrip,float rightTrigger,bool rightOnWall)
        {Left=Hand(Left,leftGrip,leftTrigger,leftOnWall);Right=Hand(Right,rightGrip,rightTrigger,rightOnWall);}
        public bool Hand(int hand){return hand==0?Left:Right;}
        public void Reset(){Left=Right=false;}
        static bool Hand(bool latched,float grip,float trigger,bool onWall)
        {
            if(onWall||Single.IsNaN(grip)||Single.IsNaN(trigger))return false;
            if(grip>=Grip&&trigger>=Trigger)return true;
            return latched&&trigger>=Release;
        }
    }
}
