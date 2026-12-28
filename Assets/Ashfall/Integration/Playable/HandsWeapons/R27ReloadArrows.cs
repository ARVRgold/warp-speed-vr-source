#if UNITY_6000_0_OR_NEWER
using Ashfall.Modules.WeaponHandling;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 1.0.4: reload helper arrows, after the Godot version's 089 cues (insertion arrow under the
    // magazine well, charging arrow along the handle), all one blue. Toggle: Weapons > RELOAD ARROWS.
    internal static class R27ReloadArrowArt
    {
        internal static readonly Color Blue = new Color(.22f, .62f, 2.2f, 1f);
        static Mesh mesh;
        static Material material;

        // A unit wire arrow along +Y (tail at 0, tip at 1) like the Godot/AWP rod cues: a thin shaft plus
        // four head rods (two crossed planes) so the head reads from any side.
        internal static Mesh Mesh
        {
            get
            {
                if (mesh != null) return mesh;
                var vertices = new System.Collections.Generic.List<Vector3>();
                var triangles = new System.Collections.Generic.List<int>();
                const float r = .024f, head = .3f, spread = .15f;
                Rod(vertices, triangles, Vector3.zero, Vector3.up, r);
                foreach (var side in new[] { Vector3.right, Vector3.left, Vector3.forward, Vector3.back })
                    Rod(vertices, triangles, Vector3.up, new Vector3(0, 1 - head, 0) + side * spread, r);
                mesh = new Mesh { name = "R27 reload arrow" };
                mesh.SetVertices(vertices);
                mesh.SetTriangles(triangles, 0);
                mesh.RecalculateBounds();
                return mesh;
            }
        }

        static void Rod(System.Collections.Generic.List<Vector3> vertices, System.Collections.Generic.List<int> triangles, Vector3 from, Vector3 to, float radius)
        {
            const int sides = 6;
            Vector3 axis = (to - from).normalized;
            Vector3 a = Vector3.Cross(axis, Mathf.Abs(axis.y) < .9f ? Vector3.up : Vector3.right).normalized, b = Vector3.Cross(axis, a);
            // Extend each rod by its radius so the joints close.
            from -= axis * radius; to += axis * radius;
            int start = vertices.Count;
            for (int i = 0; i < sides; i++)
            {
                float angle = i * Mathf.PI * 2 / sides;
                Vector3 offset = (a * Mathf.Cos(angle) + b * Mathf.Sin(angle)) * radius;
                vertices.Add(from + offset);
                vertices.Add(to + offset);
            }
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                int a0 = start + i * 2, a1 = a0 + 1, b0 = start + j * 2, b1 = b0 + 1;
                triangles.AddRange(new[] { a0, a1, b1, a0, b1, b0 });
            }
            int capFrom = vertices.Count; vertices.Add(from);
            int capTo = vertices.Count; vertices.Add(to);
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                triangles.AddRange(new[] { capFrom, start + j * 2, start + i * 2, capTo, start + i * 2 + 1, start + j * 2 + 1 });
            }
        }

        internal static Material Material
        {
            get
            {
                if (material != null) return material;
                material = new Material(Resources.Load<Shader>("R23GunFeedback")) { name = "R27 reload arrow blue" };
                material.SetColor("_Color", Blue);
                material.SetFloat("_Depth", 4);
                material.SetFloat("_Cull", 0);
                material.renderQueue = 3030; // over the ammo panel (3020-3025, no depth write)
                return material;
            }
        }

        internal static Transform Create(string name, Transform parent)
        {
            var node = new GameObject(name).transform;
            node.SetParent(parent, false);
            node.gameObject.layer = 18;
            node.gameObject.AddComponent<MeshFilter>().sharedMesh = Mesh;
            var renderer = node.gameObject.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = Material;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            node.gameObject.SetActive(false);
            return node;
        }

        // Places a unit arrow under a parent from a world tail, world direction and world length.
        internal static void PlaceWorld(Transform arrow, Transform parent, Vector3 tail, Vector3 direction, float length)
        {
            if (arrow.parent != parent) arrow.SetParent(parent, false);
            arrow.position = tail;
            arrow.rotation = Quaternion.FromToRotation(Vector3.up, direction.normalized);
            float scale = Mathf.Max(1e-5f, parent.lossyScale.x);
            arrow.localScale = Vector3.one * (length / scale);
        }

        // Recolours a loaded source arrow (the AWP's) to the same blue.
        internal static void Tint(Transform arrow)
        {
            foreach (var renderer in arrow.GetComponentsInChildren<Renderer>(true))
            {
                renderer.sharedMaterial.SetColor("_EmissionColor", Blue * .8f);
                renderer.sharedMaterial.EnableKeyword("_EMISSION");
                if (renderer.sharedMaterial.HasProperty("_BaseColor")) renderer.sharedMaterial.SetColor("_BaseColor", new Color(.12f, .35f, 1f));
                if (renderer.sharedMaterial.HasProperty("_Color")) renderer.sharedMaterial.SetColor("_Color", new Color(.12f, .35f, 1f));
            }
        }
    }

    public sealed partial class R23HandsWeapons
    {
        internal bool ReloadArrowsEnabled = true;
        Transform reloadInsertArrow, reloadChargeArrow;
        int arrowMagazineFor = -1, arrowTopFor = -1;
        float arrowMagazineSide;   // how far the offered magazine reaches toward the support side (m)
        float arrowTopAtHandle;    // weapon-local height of the gun's top surface at the handle (m)

        // Extent of an offered object's meshes along a world direction, measured from a world point.
        static float Reach(Transform item, Vector3 from, Vector3 direction)
        {
            float best = 0;
            if (item == null) return best;
            foreach (var filter in item.GetComponentsInChildren<MeshFilter>(false))
            {
                var mesh = filter.sharedMesh; if (mesh == null) continue;
                Bounds b = mesh.bounds;
                for (int c = 0; c < 8; c++)
                {
                    Vector3 corner = b.center + Vector3.Scale(b.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1));
                    best = Mathf.Max(best, Vector3.Dot(filter.transform.TransformPoint(corner) - from, direction));
                }
            }
            return best;
        }

        // Height (metres, along weapon.up from weapon.position) of the gun's highest mesh that spans a point's depth.
        float TopAt(Transform model, Vector3 point)
        {
            Vector3 up = weapon.up, forward = weapon.forward;
            float depth = Vector3.Dot(point - weapon.position, forward), top = Vector3.Dot(point - weapon.position, up);
            foreach (var filter in model.GetComponentsInChildren<MeshFilter>(false))
            {
                var mesh = filter.sharedMesh; if (mesh == null || mesh.vertexCount < 40) continue;
                if (filter.transform.IsChildOf(reloadInsertArrow) || filter.transform.IsChildOf(reloadChargeArrow)) continue;
                Bounds b = mesh.bounds; float zMin = float.MaxValue, zMax = float.MinValue, yMax = float.MinValue;
                for (int c = 0; c < 8; c++)
                {
                    Vector3 corner = filter.transform.TransformPoint(b.center + Vector3.Scale(b.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1))) - weapon.position;
                    float z = Vector3.Dot(corner, forward), y = Vector3.Dot(corner, up);
                    zMin = Mathf.Min(zMin, z); zMax = Mathf.Max(zMax, z); yMax = Mathf.Max(yMax, y);
                }
                // Long rails/barrels count only where they actually pass over the handle.
                if (depth >= zMin && depth <= zMax && yMax < top + .12f) top = Mathf.Max(top, yMax);
            }
            return top;
        }

        // Every gun without its own cue (AWP, M60, SMAW and the dual pistols keep theirs) gets the same two arrows,
        // placed from the game's own reload points: the insert arrow stands beside the offered magazine (on the
        // support-hand side, never inside or behind it) and points along the insertion path into the well; the
        // charge arrow rides just outside and above the charging handle and points the way it is pulled.
        void PresentReloadArrows()
        {
            if (reloadInsertArrow == null)
            {
                if (content == null) return;
                reloadInsertArrow = R27ReloadArrowArt.Create("R27 reload insert arrow", content);
                reloadChargeArrow = R27ReloadArrowArt.Create("R27 reload charge arrow", content);
            }
            bool insert = false, charge = false;
            if (ReloadArrowsEnabled && round != null && HasWeapon && FeedbackAllowed && !presentationSuppressed && !holstered && weapon != null &&
                selectedWeapon >= 0 && selectedWeapon < weaponModels.Count && weaponModels[selectedWeapon] != null &&
                !IsAwp && !IsDual && !IsMelee && !IsGrapple && ActiveWeaponId != "wand" &&
                (IsShotgun || IsMagnum || IsDt11 || IsM60 || IsSmaw && smawView != null && smawView.ArrowBasis != null || WeaponDefinition(ActiveWeaponId) != null))
            {
                // The SMAW is drawn by its own view, not the weapon root: take its axes and parent to it.
                Transform basis = IsSmaw ? smawView.ArrowBasis : weapon;
                Vector3 right = basis.right, up = basis.up, forward = basis.forward;
                Vector3 side = primaryHand == 0 ? right : -right; // toward the support hand
                ReloadPhase phase;
                bool reserve;
                if (IsMagnum)
                {
                    phase = round.Magnum.Snapshot.Phase;
                    reserve = round.Magnum.OfferedRoundCount > 0;
                }
                else
                {
                    phase = round.ActiveSnapshot.Phase;
                    reserve = round.ReadReserve(activeActionId) != 0;
                }
                if (IsMagnum)
                {
                    insert = phase == ReloadPhase.CylinderOpen && reserve;
                    charge = phase == ReloadPhase.CylinderLoaded;
                }
                else
                {
                    insert = phase == ReloadPhase.HeldMagazine || phase == ReloadPhase.NeedsMagazine && reserve;
                    charge = IsM60 ? m60View != null && m60View.CueWanted : phase == ReloadPhase.NeedsRack || phase == ReloadPhase.NeedsBolt;
                }
                if (!insert) arrowMagazineFor = -1;
                if (!charge) arrowTopFor = -1;
                if (insert)
                {
                    Vector3 offer = ReloadOfferPosition, well = ReloadInsertionPosition, path = well - offer;
                    if (arrowMagazineFor != selectedWeapon)
                    {
                        // Measure the offered magazine / pack / shell pair once, while it hangs at the offer point.
                        Transform offered = IsShotgun && m1014View != null ? m1014View.Pack : IsDt11 && dt11View != null ? dt11View.Offer : IsM60 && m60View != null ? m60View.OfferedBox : IsSmaw ? smawView.OfferedRocket : offeredMagazines[selectedWeapon];
                        if (offered != null && offered.gameObject.activeInHierarchy)
                        {
                            arrowMagazineSide = Reach(offered, offer, side);
                            arrowMagazineFor = selectedWeapon;
                        }
                        else arrowMagazineSide = IsShotgun ? .03f : .018f;
                    }
                    float distance = path.magnitude;
                    Vector3 direction = distance > .005f ? path / distance : up;
                    float length = Mathf.Clamp(distance * .9f, .05f, .095f);
                    Vector3 tail;
                    // Beside the magazine on the support-hand side: 1.6 cm clear of its widest point, plus the head.
                    float gap = Mathf.Clamp(arrowMagazineSide, .008f, .12f) + .016f + length * .15f;
                    if (IsMagnum) tail = offer + up * .04f;                       // the offered rounds sit beside the cylinder already
                    else if (IsDt11) tail = offer + side * gap - direction * .01f;
                    else if (IsSmaw) { direction = -forward; length = .12f; tail = offer + forward * .14f + side * gap; } // beside the rocket, pushed back into the tube mouth
                    else tail = offer + side * gap;
                    R27ReloadArrowArt.PlaceWorld(reloadInsertArrow, basis, tail, direction, length);
                }
                if (charge)
                {
                    Vector3 grip = ChargingGripPosition, direction, tail;
                    float length = .09f;
                    if (IsM60)
                    {
                        // Belt across, cover down, handle back: the M60 view's stage point and direction.
                        direction = m60View.CueDirectionWorld;
                        length = .08f;
                        tail = m60View.CueWorld - direction * (length * .5f);
                    }
                    else if (IsDt11)
                    {
                        direction = up;                                            // swipe the forend up to close
                        tail = grip + side * .045f - up * .03f;
                        length = .08f;
                    }
                    else if (IsMagnum)
                    {
                        direction = -side;                                         // push the cylinder back into the frame
                        length = .06f;
                        tail = grip + side * (length + .04f) + up * .008f;
                    }
                    else
                    {
                        float x = Vector3.Dot(grip - weapon.position, right), toSupport = Vector3.Dot(right * x, side);
                        Vector3 outward = x > .004f ? right : x < -.004f ? -right : Vector3.zero;
                        direction = -forward;
                        if (toSupport < -.004f)
                        {
                            // Handle on the far side of the gun (M1014 for a right-handed player): the player
                            // cannot see that face, so run the arrow along the top edge above the handle.
                            if (arrowTopFor != selectedWeapon) { arrowTopAtHandle = TopAt(weaponModels[selectedWeapon], grip); arrowTopFor = selectedWeapon; }
                            // Measured top, capped: sights and rails over the handle would float it. The MG338's receiver
                            // stands taller over its handle window than the cap allows (checked in the arrow harness).
                            float cap = ActiveWeaponId == "mg338" ? .095f : .05f;
                            float lift = Mathf.Clamp(arrowTopAtHandle - Vector3.Dot(grip - weapon.position, up) + .012f, .024f, cap);
                            tail = grip - right * (x * .15f) + up * lift; // along the top edge on the handle side, clear of a centred rear sight
                        }
                        else tail = grip + outward * .018f + up * .024f;
                    }
                    R27ReloadArrowArt.PlaceWorld(reloadChargeArrow, basis, tail, direction, length);
                }
            }
            if (reloadInsertArrow.gameObject.activeSelf != insert) reloadInsertArrow.gameObject.SetActive(insert);
            if (reloadChargeArrow.gameObject.activeSelf != charge) reloadChargeArrow.gameObject.SetActive(charge);
            if (awpView != null) awpView.ReloadArrows = ReloadArrowsEnabled;
            if (m60View != null) m60View.ReloadArrows = ReloadArrowsEnabled;
            if (smawView != null) smawView.ReloadArrows = ReloadArrowsEnabled;
            foreach (var dual in dualViews) if (dual != null && dual.View != null) dual.View.ReloadArrows = ReloadArrowsEnabled;
        }
    }
}
#endif
