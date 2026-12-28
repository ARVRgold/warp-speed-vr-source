using System;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.Consumables
{
    // STITCH ROLL (0.2.0): the four black tape strips of the sealed roll baked by tools/speed-items/build_consumables.py
    // (TAPE_R, TAPE_Y, TAPE_HALF there). At amount zero each strip lies on the roll; as it is ripped the bottom stays
    // stuck and the top curls out and down along the strip's middle direction.
    public static class R23BananaPeelGeometry
    {
        public const int Rings=25,Edges=7,VerticesPerStrip=24*6*6;
        public const double Radius=.0349,HalfLength=.096,HalfAngle=.30;
        public static Float3[] BuildStripGrid(int index,float amount)
        {
            if(index<0||index>3||Single.IsNaN(amount)||Single.IsInfinity(amount))throw new ArgumentOutOfRangeException();
            amount=Math.Max(0,Math.Min(1,amount));var rings=new Float3[Rings*Edges];
            const double length=2*HalfLength;
            double arc=amount*Math.PI*1.18,middle=index*Math.PI*.5+Math.PI*.25;
            for(int step=0;step<Rings;step++)
            {
                double t=step/24.0;
                double radial=arc>.00001?length*(1-Math.Cos(arc*t))/Math.Max(arc,.00001):0;
                double height=arc>.00001?length*Math.Sin(arc*t)/Math.Max(arc,.00001):length*t;
                for(int edge=0;edge<Edges;edge++)
                {
                    double angle=middle-HalfAngle+edge/6.0*2*HalfAngle;
                    rings[step*Edges+edge]=new Float3((float)(Math.Cos(middle)*radial+Math.Cos(angle)*Radius),(float)(-HalfLength+height),(float)(-Math.Sin(middle)*radial-Math.Sin(angle)*Radius));
                }
            }
            return rings;
        }

        public static Float3[] BuildStrip(int index,float amount)
        {
            var rings=BuildStripGrid(index,amount);
            var vertices=new Float3[VerticesPerStrip];int at=0;
            for(int row=0;row<Rings-1;row++)for(int column=0;column<Edges-1;column++)
            {
                int a=row*Edges+column,b=a+1,c=b+Edges,d=a+Edges;
                vertices[at++]=rings[a];vertices[at++]=rings[b];vertices[at++]=rings[c];
                vertices[at++]=rings[a];vertices[at++]=rings[c];vertices[at++]=rings[d];
            }
            return vertices;
        }
    }
}
