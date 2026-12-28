using System;
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Modules.HealthStates;
using Ashfall.Modules.Sessions;

namespace Ashfall.Integration.Playable.Networking
{
    // Warp Speed playtest 1: health drops on death, host-authoritative. DropDeathInventory adds one health banana
    // (id "<actor>/health/<n>", Speed.SpeedHealthDrops) to every member's death loot (players and host bots) when the
    // host's setting is on. The host detects touches from its own raw tracking (body line swept between the last two
    // samples, or a tracked hand), heals the toucher through GainHost and retires the banana as an unowned consumed
    // tombstone, so every peer's world copy hides. Gripping it instead makes it a normal banana. No new packets.
    public sealed partial class R24LanLobby
    {
        readonly List<string> healthDrops=new List<string>(16);
        double nextHealthDropTick;

        void ClearHealthDrops(){healthDrops.Clear();nextHealthDropTick=0;}

        void TickHealthDrops()
        {
            if(healthDrops.Count==0||State!=R24LanLobbyState.Hosting||hostHealth==null||clock.Now<nextHealthDropTick)return;
            nextHealthDropTick=clock.Now+.05;
            for(int i=healthDrops.Count-1;i>=0;i--)
            {
                string id=healthDrops[i];R24LanFoodState food;
                if(!foods.TryGetValue(id,out food)||food.Consumed||food.Owner!=""){healthDrops.RemoveAt(i);continue;}
                string toucher=HealthDropToucher(food.Position);
                if(toucher==null||!GainHost(toucher,Speed.SpeedHealthDrops.HealAmount,0))continue;
                deathDrops.Remove(id);
                RetireWorldFood(id);
                healthDrops.RemoveAt(i);
            }
        }

        string HealthDropToucher(Float3 drop)
        {
            foreach(var row in rawTracking)
            {
                var latest=row.Value.Latest;
                if(latest==null||clock.Now-latest.Time>.5||!Touching(drop,latest,row.Value.Previous))continue;
                // Health snapshots allocate: read them only for an actor that is actually touching the drop.
                var member=sessions.Get(row.Key);
                if(member==null||member.Life!=SessionLife.Alive)continue;
                var health=hostHealth.Read(member.CanonicalActorId);
                if(health==null||health.Life!=LifeState.Alive||health.Health>=HealthService.MaxHealth-.5f)continue;
                return row.Key;
            }
            return null;
        }

        static bool Touching(Float3 drop,R24LanRawTrackingSample latest,R24LanRawTrackingSample previous)
        {
            const float hand2=Speed.SpeedHealthDrops.HandReach*Speed.SpeedHealthDrops.HandReach,body2=Speed.SpeedHealthDrops.BodyReach*Speed.SpeedHealthDrops.BodyReach;
            var pose=latest.Pose;
            if((pose.Flags&2)!=0&&Distance2(pose.Left.Position,drop)<=hand2)return true;
            if((pose.Flags&4)!=0&&Distance2(pose.Right.Position,drop)<=hand2)return true;
            Float3 body=Up(pose.Root.Position,.9f);
            if(SegmentDistance2(drop,body,pose.Head.Position)<=body2)return true;
            return previous!=null&&latest.Time-previous.Time<.5&&SegmentDistance2(drop,Up(previous.Pose.Root.Position,.9f),body)<=body2;
        }

        static Float3 Up(Float3 a,float y){return new Float3(a.X,a.Y+y,a.Z);}

        static float SegmentDistance2(Float3 p,Float3 a,Float3 b)
        {
            float abx=b.X-a.X,aby=b.Y-a.Y,abz=b.Z-a.Z;
            float len2=abx*abx+aby*aby+abz*abz;
            float t=len2>1e-6f?((p.X-a.X)*abx+(p.Y-a.Y)*aby+(p.Z-a.Z)*abz)/len2:0f;
            t=t<0?0:t>1?1:t;
            float dx=a.X+abx*t-p.X,dy=a.Y+aby*t-p.Y,dz=a.Z+abz*t-p.Z;
            return dx*dx+dy*dy+dz*dz;
        }
    }
}
