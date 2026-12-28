using System;
using System.Collections.Generic;

namespace Ashfall.Integration.Playable.BotMove
{
    // Route finding for flying bots on any map, with nothing baked. The map is seen as a coarse 3D grid of
    // cells. Whether a cell is free, and whether a body can pass between two neighbouring cells, is found by
    // physics queries the first time a search asks, then remembered, so the cost is paid once per map and only
    // where bots actually go. One instance per loaded map, shared by all its bots.
    public sealed class R26BotNav
    {
        public const float FreeRadius = .6f, PassRadius = .45f;
        // One search looks at no more than this many cells; beyond that the route so far is used and extended later.
        public int MaxExpansions = 14000;
        const byte Unknown = 0, Free = 1, Solid = 2;
        readonly IR26BotWorld world; readonly float minX, minY, minZ; readonly int nx, ny, nz;
        readonly byte[] state, pass;   // pass: two bits for each of the +x, +y and +z neighbours (0 unknown, 1 open, 2 blocked); bits 6-7: a surface within climbing reach (0 unknown, 1 yes, 2 no)
        public readonly float Cell;
        public int CellQueries { get; private set; }
        public int PassQueries { get; private set; }
        readonly int[] padCell, padTop;
        public int Probes {get;private set;}
        bool Sphere(R26Vec from,R26Vec to,float radius,out R26BotHit hit){Probes++;return world.Sphere(from,to,radius,out hit);}
        bool Ray(R26Vec from,R26Vec to,out R26BotHit hit){Probes++;return world.Ray(from,to,out hit);}
        bool Touching(R26Vec at,float radius){Probes++;return world.Touching(at,radius);}

        /// <param name="origin">A corner of the grid [x,y,z]. Maps of rooms and corridors lay their doors out on it, so that a
        /// cell center always stands in the middle of a door. Null: the grid starts at the edge of the map.</param>
        public R26BotNav(IR26BotWorld world, float cell, float[] origin = null)
        {
            if (world == null) throw new ArgumentNullException("world"); this.world = world;
            R26Vec min, max; world.Extent(out min, out max); minX = min.X; minY = min.Y - 4; minZ = min.Z; float top = max.Y + 34;
            Cell = Math.Max(2.5f, cell);
            if (origin != null && origin.Length == 3)
            {
                minX = origin[0] + (float)Math.Floor((minX - origin[0]) / Cell) * Cell;
                minY = origin[1] + (float)Math.Floor((minY - origin[1]) / Cell) * Cell;
                minZ = origin[2] + (float)Math.Floor((minZ - origin[2]) / Cell) * Cell;
            }
            while (Math.Ceiling((max.X - minX) / Cell) * Math.Ceiling((top - minY) / Cell) * Math.Ceiling((max.Z - minZ) / Cell) > 5000000) Cell *= 1.25f;
            nx = Math.Max(1, (int)Math.Ceiling((max.X - minX) / Cell)); ny = Math.Max(1, (int)Math.Ceiling((top - minY) / Cell)); nz = Math.Max(1, (int)Math.Ceiling((max.Z - minZ) / Cell));
            state = new byte[nx * ny * nz]; pass = new byte[nx * ny * nz];
            R26BotPad[] pads = world.Pads ?? new R26BotPad[0]; padCell = new int[pads.Length]; padTop = new int[pads.Length];
            for (int i = 0; i < pads.Length; i++) { padCell[i] = -1; padTop[i] = -1; }
        }
        public int CellCount { get { return state.Length; } }
        int Index(int x, int y, int z) { return x + nx * (z + nz * y); }
        public bool CellOf(R26Vec p, out int index)
        {
            int x = (int)Math.Floor((p.X - minX) / Cell), y = (int)Math.Floor((p.Y - minY) / Cell), z = (int)Math.Floor((p.Z - minZ) / Cell);
            index = -1; if (x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz) return false; index = Index(x, y, z); return true;
        }
        public R26Vec Centre(int index)
        { int x = index % nx, rest = index / nx, z = rest % nz, y = rest / nz; return new R26Vec(minX + (x + .5f) * Cell, minY + (y + .5f) * Cell, minZ + (z + .5f) * Cell); }
        bool IsFree(int index)
        {
            byte s = state[index]; if (s == Unknown) { CellQueries++; s = Touching(Centre(index), FreeRadius) ? Solid : Free; state[index] = s; }
            return s == Free;
        }
        // Can a body pass between a free cell and its neighbour along +axis (0 x, 1 y, 2 z)?
        bool Open(int index, int axis, int neighbour)
        {
            int shift = axis * 2, bits = (pass[index] >> shift) & 3;
            if (bits == 0)
            {
                R26BotHit hit; PassQueries++;
                bits = Sphere(Centre(index), Centre(neighbour), PassRadius, out hit) ? 2 : 1;
                pass[index] = (byte)(pass[index] | bits << shift);
            }
            return bits == 1;
        }
        // Is there something to climb beside this cell: a wall or an edge at about this height, within a few steps?
        // (A floor below does not count: a hand at face height cannot take hold of it.)
        bool Climbable(int index)
        {
            int bits = (pass[index] >> 6) & 3;
            if (bits == 0)
            {
                R26Vec c = Centre(index); float reach = Cell * .6f; R26BotHit hit; bits = 2;
                for (int i = 0; i < 4 && bits == 2; i++)
                {
                    R26Vec dir = new R26Vec(i == 0 ? 1 : i == 1 ? -1 : 0, 0, i == 2 ? 1 : i == 3 ? -1 : 0); CellQueries++;
                    if (Ray(c, c + dir * reach, out hit) && hit.Normal.Y < .6f) bits = 1;
                }
                pass[index] = (byte)(pass[index] | bits << 6);
            }
            return bits == 1;
        }
        // What bots learn the hard way. A bot that could not climb, or was stopped, where the route said it could
        // tells the map, so the next route goes another way. The lesson is forgotten after a while: the bot may
        // simply have been unlucky, and a map made of nothing but lessons has no routes left.
        const int Lessons = 96; const float LessonSeconds = 25;
        readonly int[] lessonCell = new int[Lessons]; readonly byte[] lessonOld = new byte[Lessons], lessonMask = new byte[Lessons]; readonly float[] lessonUntil = new float[Lessons]; int lessonAt; float clock;
        public int Corrections { get; private set; }
        public void Advance(float dt)
        {
            clock += dt;
            for (int i = 0; i < Lessons; i++) if (lessonMask[i] != 0 && clock >= lessonUntil[i]) { pass[lessonCell[i]] = (byte)(pass[lessonCell[i]] & ~lessonMask[i] | lessonOld[i] & lessonMask[i]); lessonMask[i] = 0; }
        }
        void Learn(int index, int shift, int bits)
        {
            int i = lessonAt; lessonAt = (lessonAt + 1) % Lessons; byte mask = (byte)(3 << shift);
            if (lessonMask[i] != 0) pass[lessonCell[i]] = (byte)(pass[lessonCell[i]] & ~lessonMask[i] | lessonOld[i] & lessonMask[i]);   // the oldest lesson makes room
            lessonCell[i] = index; lessonOld[i] = pass[index]; lessonMask[i] = mask; lessonUntil[i] = clock + LessonSeconds;
            pass[index] = (byte)(pass[index] & ~mask | bits << shift); Corrections++;
        }
        public void MarkUnclimbable(R26Vec at)
        {
            int index; if (!CellOf(at, out index)) return;
            for (int k = 0; k < 2 && index < state.Length; k++, index += nx * nz) Learn(index, 6, 2);
        }
        public void MarkBlocked(R26Vec from, R26Vec toward)
        {
            int index; if (!CellOf(from, out index)) return; R26Vec d = toward - from; int axis = Math.Abs(d.X) >= Math.Abs(d.Z) ? 0 : 2; bool positive = (axis == 0 ? d.X : d.Z) > 0;
            int x = index % nx, z = index / nx % nz, owner = positive ? index : index - (axis == 0 ? 1 : nx);
            if (!positive && (axis == 0 ? x == 0 : z == 0)) return;
            Learn(owner, axis * 2, 2);
        }
        // Offline tools only (it probes the whole map): marks every cell a free flyer could reach from a seed point
        // and returns how many. Used to keep benchmark starts and goals out of sealed pockets.
        public int Flood(R26Vec seed)
        {
            int start = NearestFree(seed); if (start < 0) return 0; if (flood == null) flood = new bool[state.Length]; else Array.Clear(flood, 0, flood.Length);
            var queue = new Queue<int>(); queue.Enqueue(start); flood[start] = true; int count = 0, layer = nx * nz;
            while (queue.Count > 0)
            {
                int index = queue.Dequeue(); count++; int x = index % nx, rest = index / nx, z = rest % nz, y = rest / nz;
                if (x + 1 < nx && !flood[index + 1] && IsFree(index + 1) && Open(index, 0, index + 1)) { flood[index + 1] = true; queue.Enqueue(index + 1); }
                if (x > 0 && !flood[index - 1] && IsFree(index - 1) && Open(index - 1, 0, index)) { flood[index - 1] = true; queue.Enqueue(index - 1); }
                if (z + 1 < nz && !flood[index + nx] && IsFree(index + nx) && Open(index, 2, index + nx)) { flood[index + nx] = true; queue.Enqueue(index + nx); }
                if (z > 0 && !flood[index - nx] && IsFree(index - nx) && Open(index - nx, 2, index)) { flood[index - nx] = true; queue.Enqueue(index - nx); }
                if (y + 1 < ny && !flood[index + layer] && IsFree(index + layer) && Open(index, 1, index + layer)) { flood[index + layer] = true; queue.Enqueue(index + layer); }
                if (y > 0 && !flood[index - layer] && IsFree(index - layer) && Open(index - layer, 1, index)) { flood[index - layer] = true; queue.Enqueue(index - layer); }
            }
            return count;
        }
        bool[] flood;
        public bool Flooded(R26Vec p) { int index; return flood != null && CellOf(p, out index) && flood[index]; }
        // The nearest free cell to a point: its own, else the ones around it (above first).
        public int NearestFree(R26Vec p)
        {
            int index; if (!CellOf(p, out index)) { p = new R26Vec(R26BotMath.Clamp(p.X, minX + .1f, minX + nx * Cell - .1f), R26BotMath.Clamp(p.Y, minY + .1f, minY + ny * Cell - .1f), R26BotMath.Clamp(p.Z, minZ + .1f, minZ + nz * Cell - .1f)); if (!CellOf(p, out index)) return -1; }
            if (IsFree(index)) return index;
            int x = index % nx, rest = index / nx, z = rest % nz, y = rest / nz, best = -1; float bestDistance = float.MaxValue;
            for (int dy = 1; dy >= -1; dy--) for (int dz = -1; dz <= 1; dz++) for (int dx = -1; dx <= 1; dx++)
            {
                int ax = x + dx, ay = y + dy, az = z + dz; if (ax < 0 || ay < 0 || az < 0 || ax >= nx || ay >= ny || az >= nz) continue;
                int candidate = Index(ax, ay, az); if (!IsFree(candidate)) continue;
                float distance = (Centre(candidate) - p).SqrLength - dy * .5f; if (distance < bestDistance) { bestDistance = distance; best = candidate; }
            }
            return best;
        }
        // A jump pad carries whoever stands on it to the highest free cell straight above (as far as its launch goes).
        int PadTop(int pad)
        {
            if (padTop[pad] != -1) return padTop[pad];
            R26BotPad p = world.Pads[pad]; R26Vec from = p.Centre + new R26Vec(0, 1.2f, 0), apex = p.Apex; R26BotHit hit;
            if (Sphere(from, apex, PassRadius, out hit)) apex = from + (apex - from).Normalized * Math.Max(0, hit.Distance - 2.5f);
            int low, high; padCell[pad] = CellOf(from, out low) ? low : -2; padTop[pad] = CellOf(apex, out high) && high != low && IsFree(high) ? high : -2;
            return padTop[pad];
        }

        // One route search and its working memory.
        public sealed class Search
        {
            public const int MaxPoints = 40;
            public readonly int Capacity;
            internal int[] cell, parent, heap; internal float[] g, f; internal bool[] closed, byPad; internal readonly Dictionary<int, int> lookup;
            internal int nodes, heapCount, goalCell, bestNode; internal float bestH; internal bool jetpack; internal R26Vec from, to;
            public Search(int capacity)
            {
                Capacity = Math.Max(1000, capacity);Grow(Math.Min(Capacity,1024));
                lookup = new Dictionary<int,int>(cell.Length);
            }
            internal void Grow(int size)
            {
                Array.Resize(ref cell,size);Array.Resize(ref parent,size);if(heap==null||heap.Length<size*3)Array.Resize(ref heap,size*3);
                Array.Resize(ref g,size);Array.Resize(ref f,size);Array.Resize(ref closed,size);Array.Resize(ref byPad,size);
            }
            internal int routeLength,anchor;
            internal R26Vec[] raw=new R26Vec[128];internal int[] rawPad=new int[128];
            public bool Active { get; internal set; }
            public bool Found { get; internal set; }       // reached the goal (false: the route leads as near as the search got)
            public bool Unreachable { get; internal set; } // every cell that can be reached was tried and the goal is not among them
            public int Expanded { get; internal set; }
            // The route: corner points at chest height. PadAt names the jump pad to stand on at that point, or -1.
            public readonly R26Vec[] Points = new R26Vec[MaxPoints]; public readonly int[] PadAt = new int[MaxPoints];
            public int Count { get; internal set; }
        }
        bool ClearShortcut(R26Vec from,R26Vec to,bool startsAtBody)
        {
            R26BotHit hit;
            // A sweep ignores a wall already touching its starting sphere. A climbing body's centre
            // stays outside that wall, so a centre ray catches shortcuts through the wall it is holding.
            return !Sphere(from,to,PassRadius,out hit) && (!startsAtBody || !Ray(from,to,out hit));
        }
        // `from` and `to` are chest-height points (about a metre above the feet).
        public void Begin(Search s, R26Vec from, R26Vec to, bool jetpack)
        {
            s.routeLength=0;s.lookup.Clear(); s.nodes = s.heapCount = 0; s.Count = 0; s.Found = false; s.Unreachable = false; s.Expanded = 0; s.jetpack = jetpack; s.from = from; s.to = to; s.Active = false;
            // Straight there, when nothing is in the way and no pad could make a long climb cheaper.
            if ((jetpack ? to.Y - from.Y < 14 || padCell.Length == 0 : to.Y - from.Y < 1.5f) && ClearShortcut(from,to,true)) { s.Points[0] = to; s.PadAt[0] = -1; s.Count = 1; s.Found = true; s.Expanded = 1; return; }
            int start = NearestFree(from); s.goalCell = NearestFree(to); if (start < 0 || s.goalCell < 0) return;
            s.bestNode = Add(s, start, -1, 0, false); s.bestH = Heuristic(s, start); s.Active = true;
        }
        float Heuristic(Search s, int index)
        {
            R26Vec d = Centre(s.goalCell) - Centre(index); float flat = d.FlatLength;
            return (flat / 13f + (d.Y > 0 ? d.Y / (s.jetpack ? 4.2f : 3.5f) : -d.Y / 25f)) * 1.5f;
        }
        int Add(Search s, int index, int parent, float g, bool pad)
        {
            int node; float h = Heuristic(s, index);
            if (s.lookup.TryGetValue(index, out node)) { if (s.closed[node] || g >= s.g[node]) return node; }
            else { if (s.nodes >= s.Capacity) return -1; if(s.nodes==s.cell.Length)s.Grow(Math.Min(s.Capacity,s.cell.Length*2));node = s.nodes++; s.lookup[index] = node; s.cell[node] = index; s.closed[node] = false; }
            s.g[node] = g; s.f[node] = g + h; s.parent[node] = parent; s.byPad[node] = pad;
            if(s.heapCount==s.heap.Length && s.heap.Length<s.Capacity*3)Array.Resize(ref s.heap,Math.Min(s.Capacity*3,s.heap.Length*2));
            if (s.heapCount < s.heap.Length) { int i = s.heapCount++; s.heap[i] = node; while (i > 0) { int up = (i - 1) / 2; if (s.f[s.heap[up]] <= s.f[node]) break; s.heap[i] = s.heap[up]; s.heap[up] = node; i = up; } }
            if (h < s.bestH) { s.bestH = h; s.bestNode = node; }
            return node;
        }
        int Pop(Search s)
        {
            int top = s.heap[0], last = s.heap[--s.heapCount], i = 0;
            while (true)
            {
                int a = i * 2 + 1, b = a + 1; if (a >= s.heapCount) break; int child = b < s.heapCount && s.f[s.heap[b]] < s.f[s.heap[a]] ? b : a;
                if (s.f[s.heap[child]] >= s.f[last]) break; s.heap[i] = s.heap[child]; i = child;
            }
            if (s.heapCount > 0) s.heap[i] = last; return top;
        }
        // Expands up to `budget` cells. Returns true when the search has finished and Points holds the route.
        public bool Step(Search s, int budget)
        {
            if (!s.Active) return true;
            float horizontal = Cell / 13f, up = Cell / (s.jetpack ? 4.2f : 3.5f), down = Cell / 25f;
            while (budget-- > 0)
            {
                if(s.routeLength>0){if(SmoothCorner(s))return true;continue;}
                // Out of cells to try: there is no way. Out of memory: the route so far still leads the right way.
                if (s.heapCount == 0 || s.nodes >= s.Capacity - 8 || s.Expanded >= MaxExpansions) { s.Unreachable = s.heapCount == 0; PrepareRoute(s, s.bestNode, false);continue; }
                int node = Pop(s); if (s.closed[node]) continue; s.closed[node] = true; s.Expanded++;
                int index = s.cell[node]; if (index == s.goalCell) { PrepareRoute(s, node, true);continue; }
                int x = index % nx, rest = index / nx, z = rest % nz, y = rest / nz; float g = s.g[node];
                if (x + 1 < nx) Try(s, node, index, index + 1, 0, index, g + horizontal);
                if (x > 0) Try(s, node, index, index - 1, 0, index - 1, g + horizontal);
                if (z + 1 < nz) Try(s, node, index, index + nx, 2, index, g + horizontal);
                if (z > 0) Try(s, node, index, index - nx, 2, index - nx, g + horizontal);
                // Up: anywhere with a jetpack; without one, only beside something to climb (a fling carries one cell further).
                if (y + 1 < ny && (s.jetpack || Climbable(index) || s.parent[node] >= 0 && s.cell[s.parent[node]] == index - nx * nz && Climbable(index - nx * nz))) Try(s, node, index, index + nx * nz, 1, index, g + up);
                if (y > 0) Try(s, node, index, index - nx * nz, 1, index - nx * nz, g + down);
                for (int i = 0; i < padCell.Length; i++) { if (padTop[i] == -1) PadTop(i); if (padCell[i] == index && padTop[i] >= 0) Add(s, padTop[i], node, g + 3.2f, true); }
            }
            return false;
        }
        void Try(Search s, int node, int from, int to, int axis, int owner, float g)
        { if (IsFree(to) && Open(owner, axis, owner == from ? to : from)) Add(s, to, node, g, false); }
        void PrepareRoute(Search s, int node, bool found)
        {
            // Walk back to the start, then keep only the corners a body cannot cut straight past. A pad ride
            // keeps both its ends: the pad to stand on and the place its launch tops out.
            s.Found = found; int count = 0, at = node; while (at >= 0 && count < 8000) { count++; at = s.parent[at]; }
            if(s.raw.Length<count+3){s.raw=new R26Vec[count+256];s.rawPad=new int[count+256];}
            var raw=s.raw;var rawPad=s.rawPad;for(int k=0;k<count+2;k++)rawPad[k]=-1;
            // raw[0] is where the bot really is; raw[1] the centre of its own cell (the lines between cell centres are
            // the ones known to be open, so the route joins them there unless it can see further along).
            at = node;
            for (int i = count; i >= 1; i--)
            {
                raw[i] = Centre(s.cell[at]);
                if (s.byPad[at] && i > 1) { int from = s.cell[s.parent[at]]; for (int k = 0; k < padCell.Length; k++) if (padCell[k] == from && padTop[k] == s.cell[at]) rawPad[i - 1] = k; }
                at = s.parent[at];
            }
            raw[0] = s.from; rawPad[0] = -1; count++;
            if (found) { raw[count] = s.to; rawPad[count] = -1; count++; }
            s.anchor=0;s.Count=0;s.routeLength=count;
        }
        bool SmoothCorner(Search s)
        {
            var raw=s.raw;var rawPad=s.rawPad;
            int anchor=s.anchor,count=s.routeLength,kept=s.Count;
            if(anchor<count-1 && kept<Search.MaxPoints-2)
            {
                if (rawPad[anchor] >= 0) { s.Points[kept] = raw[anchor + 1]; s.PadAt[kept++] = -1; s.anchor=anchor+1;s.Count=kept;return false; }   // the ride up
                int limit = Math.Min(count - 1, anchor + 48); for (int i = anchor + 1; i <= limit; i++) if (rawPad[i] >= 0) { limit = i; break; }
                int next = anchor + 1;
                for (int probe = limit; probe > anchor + 1; probe = anchor + 1 + (probe - anchor - 1) * 2 / 3)
                {
                    // Without a jetpack a straight line that rises through the air cannot be followed: keep the climb where it is.
                    if (!s.jetpack && raw[probe].Y > raw[anchor].Y + .5f) continue;
                    if (ClearShortcut(raw[anchor],raw[probe],anchor==0)) { next = probe; break; }
                }
                if (rawPad[next] >= 0) { s.Points[kept] = world.Pads[rawPad[next]].Centre + new R26Vec(0, 1, 0); s.PadAt[kept++] = rawPad[next]; }
                else { s.Points[kept] = raw[next]; s.PadAt[kept++] = -1; }
                s.anchor=next;s.Count=kept;
            }
            if(s.anchor<count-1 && s.Count<Search.MaxPoints-2)return false;
            s.routeLength=0;s.Active=false;return true;
        }

        // Each in-flight ticket retains its search while the map shares one frame budget.
        // A bot's standing request for a route. Ask, then look at Ready on later frames.
        public sealed class Ticket
        {
            internal Search Work;internal bool Started;
            public R26Vec From, To; public bool Jetpack, Pending, Ready, Found, Unreachable;
            public readonly R26Vec[] Points = new R26Vec[Search.MaxPoints]; public readonly int[] PadAt = new int[Search.MaxPoints]; public int Count, Expanded;
        }
        readonly List<Ticket> queue = new List<Ticket>(32);
        public int Waiting {get{return queue.Count;}}
        public void Ask(Ticket ticket,R26Vec from,R26Vec to,bool jetpack,bool ordered=false)
        {
            if(ticket.Pending)queue.Remove(ticket);
            ticket.From=from;ticket.To=to;ticket.Jetpack=jetpack;
            ticket.Ready=false;ticket.Pending=true;ticket.Started=false;
            if(ordered)queue.Insert(0,ticket);else queue.Add(ticket);
        }
        public void Tick(int budget,int maxProbes=int.MaxValue)
        {
            int initial=Probes;
            while(queue.Count>0 && budget>0 && Probes-initial<maxProbes)
            {
                var ticket=queue[0];queue.RemoveAt(0);
                var search=ticket.Work??(ticket.Work=new Search(60000));
                if(!ticket.Started){
                    Begin(search,ticket.From,ticket.To,ticket.Jetpack);
                    ticket.Started=true;budget--;
                }
                // Rotate after a short slice. A distant, unreachable objective cannot keep another
                // teammate's nearby order behind it for the duration of the full search.
                for(int i=0;i<4 && search.Active && budget>0 && Probes-initial<maxProbes;i++){
                    Step(search,1);budget--;
                }
                if(search.Active){queue.Add(ticket);continue;}
                ticket.Count=search.Count;ticket.Found=search.Found;ticket.Unreachable=search.Unreachable;ticket.Expanded=search.Expanded;
                Array.Copy(search.Points,ticket.Points,search.Count);Array.Copy(search.PadAt,ticket.PadAt,search.Count);
                ticket.Pending=false;ticket.Ready=true;
            }
        }
    }
}
