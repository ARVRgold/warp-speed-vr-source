using System;
namespace Ashfall.Integration.Playable.Input
{
    // TACMAP-POINT (r23.5). Unity-free placement math for opening the tactical map along the summoning hand's
    // laser/pointer ray at the r23.1 comfortable viewing distance (.84 m), facing the player's eyes and kept level,
    // with yaw, elevation and floor-clearance clamps so the board can never land in the floor or behind the player.
    // 0.2.1 (v021 assignment 2): restored exactly from v0.1.0 b2 (160c338) after the 0.2.0 hand-held sheet; the board is
    // world-locked where it opens and then follows the body (R26TacticalMapFollow), never the hand or its distance.
    public static class R26TacticalMapPlacement
    {
        public const float BoardDistance=.84f;
        public const float MinHandClearance=.25f;
        public const float MaxHeadDistance=1.15f;
        public const float MaxYawDegrees=65f;
        public const float MinElevationDegrees=-35f;
        public const float MaxElevationDegrees=25f;
        public const float MinCenterAboveFloor=.40f;

        static bool Finite(float v){return !Single.IsNaN(v)&&!Single.IsInfinity(v);}

        public static bool Solve(
            float headX,float headY,float headZ,
            float headForwardX,float headForwardZ,
            float floorY,
            float rayOriginX,float rayOriginY,float rayOriginZ,
            float rayDirX,float rayDirY,float rayDirZ,
            out float boardX,out float boardY,out float boardZ,
            out float faceX,out float faceY,out float faceZ)
        {
            boardX=boardY=boardZ=faceX=faceY=faceZ=0;
            if(!Finite(headX)||!Finite(headY)||!Finite(headZ)||!Finite(headForwardX)||!Finite(headForwardZ)||!Finite(floorY)||
                !Finite(rayOriginX)||!Finite(rayOriginY)||!Finite(rayOriginZ)||!Finite(rayDirX)||!Finite(rayDirY)||!Finite(rayDirZ))return false;
            double hfLen=Math.Sqrt((double)headForwardX*headForwardX+(double)headForwardZ*headForwardZ);
            double rLen=Math.Sqrt((double)rayDirX*rayDirX+(double)rayDirY*rayDirY+(double)rayDirZ*rayDirZ);
            if(hfLen<1e-5||rLen<1e-5)return false;
            double hfx=headForwardX/hfLen,hfz=headForwardZ/hfLen;
            // Unity left-handed horizontal right = Cross(up, headForward) = (hfz, 0, -hfx).
            double hrx=hfz,hrz=-hfx;
            double rx=rayDirX/rLen,ry=rayDirY/rLen,rz=rayDirZ/rLen;

            // Intersect the hand laser ray with the comfortable viewing sphere around the head.
            double ox=(double)rayOriginX-headX,oy=(double)rayOriginY-headY,oz=(double)rayOriginZ-headZ;
            double b=ox*rx+oy*ry+oz*rz;
            double c=ox*ox+oy*oy+oz*oz-(double)BoardDistance*BoardDistance;
            double disc=b*b-c;
            double t;
            if(c<0)t=Math.Max(-b+Math.Sqrt(Math.Max(0,disc)),MinHandClearance);
            else if(disc>=0&&-b-Math.Sqrt(disc)>=MinHandClearance)t=-b-Math.Sqrt(disc);
            else t=MinHandClearance;

            double px=(double)rayOriginX+t*rx,py=(double)rayOriginY+t*ry,pz=(double)rayOriginZ+t*rz;
            double vx=px-headX,vy=py-headY,vz=pz-headZ;
            double vLen=Math.Sqrt(vx*vx+vy*vy+vz*vz);
            double dist=Math.Max(BoardDistance,Math.Min(MaxHeadDistance,vLen));

            double vFwd=vx*hfx+vz*hfz,vRight=vx*hrx+vz*hrz;
            double horiz=Math.Sqrt(vFwd*vFwd+vRight*vRight);
            double yaw;
            if(horiz<.05)
            {
                double rFwd=rx*hfx+rz*hfz,rRight=rx*hrx+rz*hrz;
                yaw=Math.Sqrt(rFwd*rFwd+rRight*rRight)>=.05?Math.Atan2(rRight,rFwd):0;
            }
            else yaw=Math.Atan2(vRight,vFwd);

            double maxYaw=MaxYawDegrees*Math.PI/180.0;
            if(yaw<-maxYaw)yaw=-maxYaw;else if(yaw>maxYaw)yaw=maxYaw;

            double minElev=MinElevationDegrees*Math.PI/180.0,maxElev=MaxElevationDegrees*Math.PI/180.0;
            double elev=Math.Atan2(vy,Math.Max(horiz,1e-4));
            if(elev<minElev)elev=minElev;else if(elev>maxElev)elev=maxElev;

            double minBoardY=(double)floorY+MinCenterAboveFloor;
            if(headY+dist*Math.Sin(elev)<minBoardY)
            {
                double req=(minBoardY-headY)/dist;
                if(req<-1)req=-1;else if(req>1)req=1;
                double floorElev=Math.Asin(req);
                if(floorElev>maxElev)floorElev=maxElev;
                if(floorElev>elev)elev=floorElev;
            }

            double cy=Math.Cos(yaw),sy=Math.Sin(yaw),ce=Math.Cos(elev),se=Math.Sin(elev);
            double flatX=hfx*cy+hrx*sy,flatZ=hfz*cy+hrz*sy;
            double dx=flatX*ce,dy=se,dz=flatZ*ce;
            double outX=headX+dx*dist,outY=headY+dy*dist,outZ=headZ+dz*dist;
            if(outY<minBoardY)
            {
                outY=minBoardY;
                double fx=outX-headX,fy=outY-headY,fz=outZ-headZ,fl=Math.Sqrt(fx*fx+fy*fy+fz*fz);
                if(fl>1e-4){dx=fx/fl;dy=fy/fl;dz=fz/fl;}else{dx=flatX;dy=0;dz=flatZ;}
            }
            boardX=(float)outX;boardY=(float)outY;boardZ=(float)outZ;
            faceX=(float)dx;faceY=(float)dy;faceZ=(float)dz;
            return true;
        }

        /// <summary>Elevation of a point seen from the head, degrees (negative = below the eye line). Tests only.</summary>
        public static float Elevation(float headX,float headY,float headZ,float x,float y,float z)
        {
            double dx=x-headX,dy=y-headY,dz=z-headZ;return (float)(Math.Atan2(dy,Math.Sqrt(dx*dx+dz*dz))*180/Math.PI);
        }
    }
}
