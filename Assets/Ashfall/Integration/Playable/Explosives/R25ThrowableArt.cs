#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
namespace Ashfall.Integration.Playable.Explosives
{
    // Small reusable low-poly mesh vocabulary. One combined mesh per surface group.
    public sealed class R25ItemArtGeometry
    {
        readonly List<CombineInstance> pieces = new List<CombineInstance>();
        readonly List<Mesh> owned = new List<Mesh>();
        public void Box(Vector3 at, Vector3 size, Vector3 angles)
        {
            var mesh = new Mesh();
            mesh.vertices = new[]{new Vector3(-.5f,-.5f,-.5f),new Vector3(.5f,-.5f,-.5f),new Vector3(.5f,.5f,-.5f),new Vector3(-.5f,.5f,-.5f),new Vector3(-.5f,-.5f,.5f),new Vector3(.5f,-.5f,.5f),new Vector3(.5f,.5f,.5f),new Vector3(-.5f,.5f,.5f)};
            mesh.triangles = new[]{0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,3,7,6,3,6,2,0,4,7,0,7,3,1,2,6,1,6,5};
            Add(mesh, at, size, angles);
        }
        public void Ring(Vector3 at,float radius,float tube,Vector3 angles,int segments=16,int tubeSides=6)
        {
            var v=new Vector3[segments*tubeSides];var ix=new int[segments*tubeSides*6];int k=0;
            for(int i=0;i<segments;i++)for(int j=0;j<tubeSides;j++){
                float a=i*Mathf.PI*2/segments,b=j*Mathf.PI*2/tubeSides;
                v[i*tubeSides+j]=new Vector3(Mathf.Cos(a)*(radius+tube*Mathf.Cos(b)),tube*Mathf.Sin(b),Mathf.Sin(a)*(radius+tube*Mathf.Cos(b)));
                int n=((i+1)%segments)*tubeSides,m=(j+1)%tubeSides,c=i*tubeSides;
                ix[k++]=c+j;ix[k++]=n+m;ix[k++]=n+j;ix[k++]=c+j;ix[k++]=c+m;ix[k++]=n+m;
            }
            var mesh=new Mesh();mesh.vertices=v;mesh.triangles=ix;Add(mesh,at,Vector3.one,angles);
        }
        public void Cylinder(Vector3 at,float radius,float height,Vector3 angles,int segments=12,float taper=1)
        {
            var v=new Vector3[segments*2+2];var ix=new int[segments*12];int k=0;
            for(int i=0;i<segments;i++){
                float a=i*Mathf.PI*2/segments;v[i]=new Vector3(Mathf.Cos(a)*radius,-height/2,Mathf.Sin(a)*radius);
                v[i+segments]=new Vector3(Mathf.Cos(a)*radius*taper,height/2,Mathf.Sin(a)*radius*taper);
                int n=(i+1)%segments;ix[k++]=i;ix[k++]=n+segments;ix[k++]=n;ix[k++]=i;ix[k++]=i+segments;ix[k++]=n+segments;
                ix[k++]=segments*2;ix[k++]=i;ix[k++]=n;ix[k++]=segments*2+1;ix[k++]=n+segments;ix[k++]=i+segments;
            }
            v[segments*2]=Vector3.down*height/2;v[segments*2+1]=Vector3.up*height/2;
            var mesh=new Mesh();mesh.vertices=v;mesh.triangles=ix;Add(mesh,at,Vector3.one,angles);
        }
        public void Profile(int segments, params Vector2[] profile)
        {
            int rows = profile.Length, stride = segments + 1;
            var vertices = new Vector3[stride * rows];
            var uv = new Vector2[vertices.Length];
            var indices = new List<int>(segments * (rows - 1) * 6);
            for (int row = 0; row < rows; row++)
            for (int side = 0; side <= segments; side++)
            {
                float azimuth = (side % segments) * Mathf.PI * 2 / segments;
                float radius = profile[row].y;
                int a = row * stride + side;
                vertices[a] = new Vector3(radius * Mathf.Cos(azimuth), profile[row].x, radius * Mathf.Sin(azimuth));
                uv[a] = new Vector2((float)side / segments, profile[row].x * 6);
                if (row == rows - 1 || side == segments) continue;
                int b = a + 1, c = b + stride, d = a + stride;
                if (profile[row + 1].y > 0) { indices.Add(a); indices.Add(d); indices.Add(c); }
                if (radius > 0) { indices.Add(a); indices.Add(c); indices.Add(b); }
            }
            var mesh = new Mesh(); mesh.vertices = vertices; mesh.uv = uv; mesh.SetTriangles(indices, 0);
            Add(mesh, Vector3.zero, Vector3.one, Vector3.zero);
            var normals = mesh.normals;
            for (int row = 0; row < rows; row++)
            {
                int first = row * stride, last = first + segments;
                normals[first] = normals[last] = (normals[first] + normals[last]).normalized;
            }
            mesh.normals = normals;
        }
        public void BeveledPlate(Vector3 at, Vector3 size, Vector3 angles)
        {
            // The beveled faces catch the rim light without hard box corners.
            var inset = new Vector2(.32f, .42f);
            var outline = new[] { new Vector2(-inset.x,-.5f), new Vector2(inset.x,-.5f), new Vector2(.5f,-inset.y),
                new Vector2(.5f,inset.y), new Vector2(inset.x,.5f), new Vector2(-inset.x,.5f),
                new Vector2(-.5f,inset.y), new Vector2(-.5f,-inset.y) };
            var vertices = new Vector3[34];
            var faces = new List<int>(192);
            for (int row = 0; row < 4; row++)
            for (int side = 0; side < 8; side++)
            {
                bool bevel = row == 0 || row == 3;
                Vector2 point = outline[side] * (bevel ? .79f : 1f);
                float z = row == 0 ? -.5f : row == 1 ? -.32f : row == 2 ? .32f : .5f;
                int i = row * 8 + side, next = row * 8 + (side + 1) % 8;
                vertices[i] = new Vector3(point.x, point.y, z);
                if (row < 3) faces.AddRange(new[] { i, next, next + 8, i, next + 8, i + 8 });
                if (row == 0) faces.AddRange(new[] { 32, next, i });
                if (row == 3) faces.AddRange(new[] { 33, i, next });
            }
            vertices[32] = new Vector3(0, 0, -.5f); vertices[33] = new Vector3(0, 0, .5f);
            var mesh = new Mesh(); mesh.vertices = vertices; mesh.SetTriangles(faces, 0);
            Add(mesh, at, size, angles);
        }
        void Add(Mesh mesh,Vector3 at,Vector3 size,Vector3 angles)
        {mesh.RecalculateNormals();owned.Add(mesh);pieces.Add(new CombineInstance{mesh=mesh,transform=Matrix4x4.TRS(at,Quaternion.Euler(angles),size)});}
        public Mesh Build(string name)
        {var mesh=new Mesh();mesh.name=name;mesh.CombineMeshes(pieces.ToArray(),true,true);mesh.RecalculateBounds();foreach(var m in owned)Object.Destroy(m);owned.Clear();pieces.Clear();return mesh;}
        public static Transform Attach(Transform parent,string name,R25ItemArtGeometry geometry,Material material)
        {var go=new GameObject(name);go.layer=parent.gameObject.layer;go.transform.SetParent(parent,false);go.AddComponent<MeshFilter>().sharedMesh=geometry.Build(name);go.AddComponent<MeshRenderer>().sharedMaterial=material;return go.transform;}
        public static Material Surface(Color color,float metallic,float smoothness,bool glow=false)
        {var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));m.SetColor("_BaseColor",color);m.SetFloat("_Metallic",metallic);m.SetFloat("_Smoothness",smoothness);if(glow){m.EnableKeyword("_EMISSION");m.SetColor("_EmissionColor",color*2);}return m;}
    }
    public static class R25ThrowableArt
    {
        const int Round = 48;
        const string Finishes = "R105Throwables/";

        public static Transform Create(Transform parent, string kind)
        {
            bool flash = kind == "flash";
            var root = new GameObject(flash ? "Flash canister" : "Smoke canister").transform;
            root.SetParent(parent, false);
            root.gameObject.layer = 18;
            var shell = new R25ItemArtGeometry();
            var frame = new R25ItemArtGeometry();
            var hardware = new R25ItemArtGeometry();
            var accents = new R25ItemArtGeometry();

            if (flash) BuildFlash(shell, frame, hardware, accents);
            else BuildSmoke(shell, frame, hardware, accents);
            FitHandle(hardware, accents, flash ? .061f : .074f);

            var shellColor = flash ? new Color(.78f,.30f,.075f) : new Color(.19f,.38f,.40f);
            var frameColor = flash ? new Color(.24f,.27f,.30f) : new Color(.16f,.19f,.20f);
            var accentColor = flash ? new Color(.79f,.57f,.31f) : new Color(.89f,.85f,.68f);
            Attach(root, "Ceramic enamel", shell, shellColor, .10f, .47f, "enamel");
            Attach(root, "Canister frame", frame, frameColor, .38f, .34f, "satin");
            Attach(root, "Brushed latch and eyelet", hardware, new Color(.37f,.40f,.43f), .58f, .36f, null);
            Attach(root, "Rolled accent and pull loop", accents, accentColor, flash ? .59f : .23f, .43f, null);
            return root;
        }

        static void BuildFlash(R25ItemArtGeometry shell, R25ItemArtGeometry frame, R25ItemArtGeometry hardware, R25ItemArtGeometry accents)
        {
            shell.Profile(Round, new Vector2(-.065f,0), new Vector2(-.065f,.023f), new Vector2(-.059f,.025f),
                new Vector2(-.045f,.026f), new Vector2(.044f,.026f), new Vector2(.058f,.025f),
                new Vector2(.062f,.023f), new Vector2(.062f,0));
            // Cutouts are true gaps between the rails, with the ceramic visible below them.
            foreach (float y in new[] { -.058f, .056f })
            {
                frame.Profile(Round, new Vector2(y-.013f,0), new Vector2(y-.013f,.027f), new Vector2(y-.011f,.032f),
                    new Vector2(y-.006f,.036f), new Vector2(y+.007f,.036f), new Vector2(y+.011f,.032f), new Vector2(y+.011f,0));
                accents.Ring(new Vector3(0,y-.004f,0), .0355f, .0015f, Vector3.zero, Round, 10);
            }
            for (int i = 0; i < 8; i++)
            {
                float angle = i * 45f;
                Quaternion around = Quaternion.Euler(0, angle, 0);
                frame.BeveledPlate(around * new Vector3(0,0,.0315f), new Vector3(.013f,.109f,.0075f), new Vector3(0,angle,0));
                hardware.BeveledPlate(around * new Vector3(0,-.038f,.0346f), new Vector3(.005f,.015f,.002f), new Vector3(0,angle,0));
            }
            hardware.Cylinder(new Vector3(0,-.071f,0), .022f, .004f, Vector3.zero, 32);
        }

        static void BuildSmoke(R25ItemArtGeometry shell, R25ItemArtGeometry frame, R25ItemArtGeometry hardware, R25ItemArtGeometry accents)
        {
            shell.Profile(Round, new Vector2(-.080f,0), new Vector2(-.080f,.031f), new Vector2(-.074f,.036f),
                new Vector2(-.053f,.037f), new Vector2(-.046f,.0355f), new Vector2(.042f,.0355f),
                new Vector2(.050f,.037f), new Vector2(.068f,.036f), new Vector2(.078f,.031f), new Vector2(.078f,0));
            foreach (float y in new[] { -.072f, .066f })
            {
                frame.Profile(Round, new Vector2(y-.008f,.0325f), new Vector2(y-.006f,.0368f),
                    new Vector2(y+.005f,.0388f), new Vector2(y+.008f,.0365f), new Vector2(y+.010f,.0345f));
                accents.Ring(new Vector3(0,y+.004f,0), .0382f, .0017f, Vector3.zero, Round, 10);
            }
            // The two pale identification rings remain visible from any hand angle.
            foreach (float y in new[] { -.027f, .017f })
                accents.Profile(Round, new Vector2(y,.0353f), new Vector2(y+.0014f,.0368f),
                    new Vector2(y+.007f,.0368f), new Vector2(y+.0084f,.0353f));
            for (int i = 0; i < 16; i++)
            {
                float angle = i * 22.5f;
                var radial = Quaternion.Euler(0, angle, 0);
                frame.BeveledPlate(radial * new Vector3(0,-.001f,.0358f), new Vector3(.007f,.025f,.0032f), new Vector3(0,angle,0));
            }
            hardware.Cylinder(new Vector3(0,-.081f,0), .026f, .004f, Vector3.zero, 32);
        }

        static void FitHandle(R25ItemArtGeometry hardware, R25ItemArtGeometry accents, float top)
        {
            hardware.Cylinder(new Vector3(0,top+.010f,0), .019f, .022f, Vector3.zero, 24, .87f);
            hardware.BeveledPlate(new Vector3(.023f,top+.016f,0), new Vector3(.035f,.011f,.028f), Vector3.zero);
            hardware.Cylinder(new Vector3(.034f,top+.013f,0), .0068f, .027f, new Vector3(90,0,0), 20);
            hardware.BeveledPlate(new Vector3(.038f,top-.015f,0), new Vector3(.010f,.062f,.026f), new Vector3(0,0,-9));
            hardware.Cylinder(new Vector3(-.013f,top+.018f,0), .0058f, .029f, new Vector3(90,0,0), 16);
            accents.Ring(new Vector3(-.022f,top+.030f,.012f), .017f, .0023f, new Vector3(88,0,-19), 40, 10);
        }

        static void Attach(Transform root, string name, R25ItemArtGeometry art, Color color, float metal, float smoothness, string finish)
        {
            var material = R25ItemArtGeometry.Surface(color, metal, smoothness);
            var texture = finish == null ? null : Resources.Load<Texture2D>(Finishes + finish);
            if (texture != null) material.SetTexture("_BaseMap", texture);
            R25ItemArtGeometry.Attach(root, name, art, material);
        }
    }
}
#endif
