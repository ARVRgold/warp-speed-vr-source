#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>
    /// A halftone print of a gun, outfit or map with its family chip. Hover: the halftone resolves to the full photo.
    /// Missing photo: a printed "NO PHOTO YET" card, never a blank or clear quad. Chosen: pink ring and stamp.
    /// The family chip is the only place gun-family colour appears, always beside the family word.
    /// </summary>
    public sealed class ZinePhotoCard : ZineControl
    {
        TextMeshPro caption, chipText, missing;
        MeshRenderer card, photo, chip;
        Material photoMaterial;
        ZineMarkerRing ring;
        ZineStamp stamp;
        float halftone = 1f;
        string label;
        ZineFamily? family;
        Texture texture;
        Vector2 photoSize;
        float restHalftone = 1f;

        /// <summary>The print at rest: 1 = halftone (or the silhouette for fitted icons), 0 = the full photo always (skin colours).</summary>
        public void SetRestHalftone(float value) { restHalftone = Mathf.Clamp01(value); Snap(); }
        /// <summary>The dot of the newspaper screen in degrees. The usual .12 suits guns and art; a busy view needs a coarser one to read.</summary>
        public void SetScreen(float degrees) { if (photoMaterial != null) photoMaterial.SetFloat("_HalftoneCells", Mathf.Max(8f, photoSize.x / Mathf.Max(.0005f, ZineTheme.Deg(degrees, Distance)))); }

        /// <summary>0.3.0: a gray photocopy of something you do not own yet. It still answers to the laser (look at it, pin it).</summary>
        public bool Locked { get; private set; }
        public void SetLocked(bool value) { if (Locked == value) return; Locked = value; Apply(); }

        public bool HasPhoto { get { return texture != null; } }

        /// <summary>
        /// Shows <paramref name="uv"/> of the photo texture (a cell of a skin sheet, or a gun icon's inked area) without
        /// stretching it. contain: the whole rect shows, the rest is card paper (needs a clamped texture with clear edges);
        /// otherwise it fills the photo area and crops. flip turns it 180 degrees (blade icons face down in their source).
        /// </summary>
        public void FitPhoto(Rect uv, bool contain, bool flip = false, bool fromTop = false)
        {
            if (photoMaterial == null || texture == null || uv.width <= 0f || uv.height <= 0f || photoSize.y <= 0f) return;
            float texAspect = uv.width * texture.width / (uv.height * texture.height), area = photoSize.x / photoSize.y;
            bool wider = texAspect > area;
            float sx = uv.width, sy = uv.height;
            if (wider == contain) sy = uv.height * texAspect / area; else sx = uv.width * area / texAspect;
            float ox = uv.center.x - sx * .5f, oy = fromTop ? uv.yMax - sy : uv.center.y - sy * .5f; // a portrait is trimmed at the waist, never at the ears
            if (flip) { ox += sx; oy += sy; sx = -sx; sy = -sy; }
            photoMaterial.mainTextureScale = new Vector2(sx, sy);
            photoMaterial.mainTextureOffset = new Vector2(ox, oy);
            // Contained photos are icons with clear backgrounds: at rest they print as a crisp silhouette.
            photoMaterial.SetFloat("_Silhouette", contain ? 1f : 0f);
        }

        /// <summary>A photo print shown whole, edge to edge: the print gets lower instead of losing the ends of the gun.</summary>
        public void FitPrint(Rect uv)
        {
            if (photo == null || texture == null || uv.width <= 0f || uv.height <= 0f) return;
            float aspect = uv.width * texture.width / (uv.height * texture.height); FitPhoto(uv, false);
            if (aspect <= photoSize.x / photoSize.y) return;
            photoMaterial.mainTextureScale = uv.size; photoMaterial.mainTextureOffset = uv.min;
            photo.transform.localScale = new Vector3(1f, photoSize.x / aspect / photoSize.y, 1f);
        }

        public static ZinePhotoCard Create(Transform parent, string label, Texture photo, ZineFamily? family, Vector2 size, ZineZone zone, string stamp = "EQUIPPED", int seed = 1)
        {
            var go = new GameObject("Photo card " + label);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var c = go.AddComponent<ZinePhotoCard>();
            c.Size = size; c.Zone = zone; c.Seed = seed; c.label = label; c.family = family; c.texture = photo;
            c.Build(stamp);
            return c;
        }

        void Build(string stampText)
        {
            BuildFace();
            var shadow = Part(face, "Shadow", Size, ZineEdge.Torn, ZineTheme.Shadow, .0012f, Seed, -1);
            shadow.transform.localPosition = new Vector3(Deg(.25f), -Deg(.25f), .0012f);
            card = Part(face, "Card", Size, ZineEdge.Torn, ZineTheme.PaperShown, 0f, Seed);
            // Reserve a dedicated footer (caption + optional lower-right class) and status gutter strictly below the photo/silhouette,
            // so neither status stamps (IN KIT / OPEN / WEARING) nor class chips ever overlap item art.
            float padX = Size.x * .05f, innerW = Size.x - padX * 2f;
            float topPad = Mathf.Min(Size.x * .035f, Size.y * .035f), bottomPad = Mathf.Min(Size.x * .03f, Size.y * .03f);
            float captionH = Deg(ZineTheme.MenuText) * 1.32f;
            bool hasStatus = !string.IsNullOrEmpty(stampText);
            float statusCap = 1.22f;
            float gutterGap = Deg(.15f);
            float gutterH = hasStatus ? Deg(statusCap * 1.38f) : 0f;
            float footerBottom = -Size.y * .5f + bottomPad;
            float captionY = footerBottom + captionH * .5f;
            float gutterY = footerBottom + captionH + gutterGap + gutterH * .5f;
            float photoBottom = hasStatus ? footerBottom + captionH + gutterGap * 2f + gutterH : footerBottom + captionH + gutterGap;
            float photoTop = Size.y * .5f - topPad;
            photoSize = new Vector2(innerW, Mathf.Max(.02f, photoTop - photoBottom));
            var photoAt = new Vector3(0, (photoBottom + photoTop) * .5f, -.0004f);
            if (texture != null)
            {
                photoMaterial = ZineMaterials.Photo(texture, 1f);
                photoMaterial.SetFloat("_HalftoneCells", Mathf.Max(8f, photoSize.x / Mathf.Max(.0005f, ZineTheme.Deg(.12f, Distance))));
                photo = TornMesh.Attach(face, "Photo", TornMesh.Get(photoSize, 0, ZineEdge.Clean, Color.white), photoMaterial, photoAt.z, 1);
                photo.transform.localPosition = photoAt;
            }
            else
            {
                // Printed placeholder: toner block with the words, visible at a glance.
                var block = Part(face, "No photo block", photoSize, ZineEdge.Clean, ZineTheme.Lit(ZineTheme.Faded), -.0004f, Seed + 2, 1);
                block.transform.localPosition = photoAt;
                missing = ZineText.Create(face, "No photo yet", "NO PHOTO YET", ZineFont.Anton, 1.4f, Distance, ZineTheme.Toner, photoSize.x * .86f,
                    TextAlignmentOptions.Center, true, photoSize.y * .9f);
                missing.transform.localPosition = photoAt + new Vector3(0, 0, -.0003f);
                // Small cards: the printed words shrink to fit (never cut off), down to the 1 degree floor.
                for (float cap = 1.3f; cap >= 1.0f - .001f; cap -= .1f)
                {
                    missing.ForceMeshUpdate();
                    if (!missing.isTextTruncated && missing.preferredHeight <= photoSize.y * .9f) break;
                    ZineText.SetCap(missing, cap, Distance);
                }
            }
            float chipWidth = 0f;
            if (family.HasValue)
            {
                // The class chip stays in the lower-right footer only when it fits beside the name; if cramped, drop it rather than touch the silhouette.
                chipText = ZineText.Create(face, "Family", ZineTheme.FamilyLabel(family.Value), ZineFont.BarlowBold, ZineTheme.FloorText * 1.2f, Distance, ZineTheme.Toner, Size.x);
                chipText.ForceMeshUpdate();
                chipWidth = chipText.preferredWidth + Deg(.65f);
                chipText.rectTransform.sizeDelta = new Vector2(chipWidth, chipText.rectTransform.sizeDelta.y);
                var chipSize = new Vector2(chipWidth, Mathf.Min(captionH * .92f, Deg(ZineTheme.MenuText) * 1.32f));
                var probe = ZineText.Create(face, "Caption probe", label, ZineFont.BarlowBold, ZineTheme.MenuText, Distance, ZineTheme.Toner, Size.x * 4f);
                probe.ForceMeshUpdate();
                bool shared = probe.preferredWidth + chipWidth + Deg(.35f) <= innerW;
                probe.gameObject.SetActive(false); Destroy(probe.gameObject);
                if (shared)
                {
                    chip = Part(face, "Family chip", chipSize, ZineEdge.Tape, ZineTheme.FamilyInk(family.Value), -.0005f, Seed + 4, 2);
                    chip.transform.localPosition = new Vector3(Size.x * .5f - padX - chipSize.x * .5f, captionY, -.0005f);
                    chipText.transform.SetParent(chip.transform, false);
                    chipText.transform.localPosition = new Vector3(0, 0, -.0002f);
                }
                else
                {
                    chipText.gameObject.SetActive(false); Destroy(chipText.gameObject);
                    chipText = null; chip = null; chipWidth = 0f;
                }
            }
            float captionWidth = chipWidth > 0f ? innerW - chipWidth - Deg(.35f) : Size.x * .95f;
            caption = Label(face, "Caption", label, ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.Toner, captionWidth,
                new Vector3(chipWidth > 0f ? -Size.x * .5f + padX + captionWidth * .5f : 0f, captionY, -.0005f), chipWidth > 0f ? TextAlignmentOptions.Left : TextAlignmentOptions.Center);
            ring = new ZineMarkerRing(face, new Vector2(Size.x * .5f + Deg(.8f), Size.y * .5f + Deg(.8f)), Deg(.35f), -.0012f, Seed, ZineTheme.Pink);
            if (hasStatus)
            {
                stamp = ZineStamp.CreateCompact(face, stampText, Zone, statusCap, Seed + 7, stampText == "WEARING" ? ZineTheme.Pink : (Color?)null);
                stamp.transform.localPosition = new Vector3(0f, gutterY, -.0014f);
            }
            ShowState(ZineState.Idle);
        }

        protected override void Apply()
        {
            if (card == null) return;
            bool disabled = State == ZineState.Disabled || Locked;
            Recolour(card, Size, Seed, ZineEdge.Torn, disabled ? ZineTheme.OffShown : ZineTheme.PaperShown);
            caption.color = disabled ? ZineTheme.OffInk : ZineTheme.Toner;
            if (stamp != null) stamp.gameObject.SetActive(State == ZineState.Chosen);
        }

        protected override void Animate()
        {
            if (ring == null) return;
            bool hot = State == ZineState.Hover || State == ZineState.Pressed;
            ring.Draw(State == ZineState.Chosen ? 1f : hot ? hoverT : 0f);
            float target = hot ? 0f : restHalftone;
            halftone = ZineFeedback.ReduceMotion ? target : Mathf.MoveTowards(halftone, target, Time.unscaledDeltaTime / ZineTheme.HoverDraw);
            if (photoMaterial != null) photoMaterial.SetFloat("_Halftone", State == ZineState.Disabled || Locked ? 1f : halftone);
        }

        public override void Snap() { halftone = State == ZineState.Hover || State == ZineState.Pressed ? 0f : restHalftone; base.Snap(); }

        void OnDestroy()
        {
            if (photoMaterial != null) Destroy(photoMaterial);
            if (ring != null) ring.Destroy();
        }
    }
}
#endif
