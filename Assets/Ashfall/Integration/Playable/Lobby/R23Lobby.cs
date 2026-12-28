#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.World;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Lobby
{
    /// <summary>Home: where the menu wall hangs. The place itself is SpeedStreet. This object never moves the player or the camera.</summary>
    public sealed class R23Lobby : MonoBehaviour
    {
        public bool Ready { get; private set; }
        public bool Loading { get; private set; }
        public bool Visible { get { return shown; } }
        public string Failure { get; private set; }
        public Transform PlayerRoot { get; private set; }
        public Transform Head { get; private set; }
        public Transform MenuAnchor { get; private set; }
        public Transform PreviewAnchor { get; private set; }
        public SpeedStreet Street { get; private set; }
        public Vector3 Origin { get { return new Vector3(1000, 0, -1000); } }
        public Vector3 Spawn { get { return Origin + new Vector3(0, .3f, -3.8f); } }
        public Quaternion SpawnRotation { get { return Quaternion.identity; } }
        public Vector2 MenuSize { get { return new Vector2(2.20f, 1.375f); } }
        public Vector3 ReferenceEye { get { return Spawn + Vector3.up * 1.7088f; } }
        public Quaternion ReferenceRotation { get { return Quaternion.identity; } }
        public event Action Loaded;

        GameObject content; bool shown, environmentApplied; Camera cameraRef; float previewHold;
        Material previousSky; Light sun, previousSun; AmbientMode previousMode; Color previousAmbient, previousSkyColor, previousEquatorColor, previousGroundColor;
        float previousReflection; bool previousFog, previousSunEnabled; CameraClearFlags previousClear; Color previousBackground;

        public void Initialize(Transform playerRoot, Transform headPose)
        {
            if (PlayerRoot != null) throw new InvalidOperationException("lobby already initialized");
            if (playerRoot == null || headPose == null) throw new ArgumentException("accepted player root and head required");
            PlayerRoot = playerRoot; Head = headPose; cameraRef = headPose.GetComponent<Camera>();
            content = new GameObject("Home street"); content.transform.position = Origin; content.SetActive(false);
            MenuAnchor = Anchor("Menu wall", new Vector3(.10f, 1.30f, -1.55f), Quaternion.identity);
            CreateWornMirror();
            PreviewAnchor = Anchor("Outfit on the drum", SpeedStreet.Drum + Vector3.up * .31f, Quaternion.LookRotation(new Vector3(-SpeedStreet.Drum.x, 0, -3.8f - SpeedStreet.Drum.z)));
        }
        public void Initialize(Transform playerRoot, Camera viewCamera) { if (viewCamera == null) throw new ArgumentNullException("viewCamera"); Initialize(playerRoot, viewCamera.transform); }

        void CreateWornMirror()
        {
            var loop = GetComponentInParent<R23PlayableLoop>(); if (loop == null || cameraRef == null) return;
            var mirror = new GameObject("Main menu worn avatar mirror").AddComponent<R26RangeMirror>(); mirror.transform.SetParent(MenuAnchor, false);
            mirror.HiddenLayers = 1 << 5; // the worn avatar, not a second copy of the menu wall (UI layer)
            mirror.transform.localPosition = new Vector3(2.3f, 0, -.05f);
            Vector3 towardSpawn = Spawn - mirror.transform.position; towardSpawn.y = 0; mirror.transform.rotation = Quaternion.LookRotation(towardSpawn, Vector3.up);
            mirror.Initialize(cameraRef, () => Ready && Visible && loop != null && loop.Ready && loop.UI != null && loop.UI.Page != R23UiPage.Loading);
        }
        Transform Anchor(string label, Vector3 at, Quaternion rotation) { var t = new GameObject(label).transform; t.SetParent(content.transform, false); t.localPosition = at; t.localRotation = rotation; return t; }

        public void Load() { if (PlayerRoot == null) throw new InvalidOperationException("Initialize lobby first"); if (!Loading && !Ready) { Loading = true; Failure = null; StartCoroutine(Build()); } }
        IEnumerator Build()
        {
            // The ground and the four walls you can see (SpeedStreet). The walls go on up past the roofs, out of reach.
            Solid("Ground", new Vector3(0, -.15f, 0), new Vector3(22, .3f, 18));
            float depth = SpeedStreet.Front - SpeedStreet.Back, middle = (SpeedStreet.Front + SpeedStreet.Back) / 2f;
            for (int m = -1; m <= 1; m += 2) Solid("Side wall", new Vector3(m * (SpeedStreet.Side + .25f), 5.8f, middle), new Vector3(.5f, 12, depth + 1f));
            Solid("Print shop", new Vector3(0, 5.8f, SpeedStreet.Front + .25f), new Vector3(18, 12, .5f)); Solid("Loading door", new Vector3(0, 5.8f, SpeedStreet.Back - .25f), new Vector3(18, 12, .5f));

            sun = Lamp("Moonlight", LightType.Directional, Vector3.zero, new Color(1f, .97f, .93f), 1.15f, 0); sun.transform.localRotation = Quaternion.Euler(40, 30, 0);
            foreach (float x in new[] { -4f, 4f }) Lamp("Yard fill", LightType.Point, new Vector3(x, 4, 1), new Color(.96f, .92f, 1f), 1.8f, 16);
            Lamp("Neutral outfit key", LightType.Point, new Vector3(.6f, 3.3f, -2.2f), new Color(1f, .97f, .93f), 3.2f, 14);
            Lamp("Wall lamp", LightType.Point, new Vector3(-4.6f, 2.8f, -2.4f), new Color(1f, .82f, .46f), 2.2f, 12);
            Lamp("Light from the shop", LightType.Point, new Vector3(1.6f, 1.9f, 4.4f), new Color(1f, .34f, .66f), 3.4f, 12);

            Street = content.AddComponent<SpeedStreet>(); content.SetActive(true); // a coroutine needs its object awake; it is far from anything you can see
            yield return Street.StartCoroutine(Street.Build(Head));
            if (!Street.Built) { Failure = Street.Failure ?? "street not built"; Loading = false; content.SetActive(shown); yield break; }
            Ready = true; Loading = false; content.SetActive(shown); if (shown) { ApplyEnvironment(); Street.PostUp(); }
            var callback = Loaded; if (callback != null) callback();
        }
        void Solid(string label, Vector3 at, Vector3 size) { var go = new GameObject(label); go.transform.SetParent(content.transform, false); go.transform.localPosition = at; go.AddComponent<BoxCollider>().size = size; }
        Light Lamp(string label, LightType type, Vector3 at, Color color, float intensity, float range)
        {
            var go = new GameObject(label); go.transform.SetParent(content.transform, false); go.transform.localPosition = at; var light = go.AddComponent<Light>();
            light.type = type; light.color = color; light.intensity = intensity; light.shadows = LightShadows.None; if (type == LightType.Point) light.range = range; return light;
        }

        public void Show() { shown = true; if (Ready) { content.SetActive(true); ApplyEnvironment(); Street.PostUp(); } }
        public void Hide() { shown = false; RestoreEnvironment(); if (content != null && !Loading) content.SetActive(false); }

        void ApplyEnvironment()
        {
            if (environmentApplied) return; environmentApplied = true; previousSky = RenderSettings.skybox; previousSun = RenderSettings.sun; previousMode = RenderSettings.ambientMode; previousAmbient = RenderSettings.ambientLight;
            previousSkyColor = RenderSettings.ambientSkyColor; previousEquatorColor = RenderSettings.ambientEquatorColor; previousGroundColor = RenderSettings.ambientGroundColor; previousFog = RenderSettings.fog; previousReflection = RenderSettings.reflectionIntensity;
            previousSunEnabled = previousSun != null && previousSun.enabled; if (previousSun != null && previousSun != sun) previousSun.enabled = false;
            RenderSettings.skybox = Street.Sky; RenderSettings.sun = sun; RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.reflectionIntensity = .55f;
            RenderSettings.ambientSkyColor = new Color(.46f, .42f, .56f); RenderSettings.ambientEquatorColor = new Color(.42f, .36f, .41f); RenderSettings.ambientGroundColor = new Color(.30f, .24f, .28f); RenderSettings.ambientLight = new Color(.40f, .37f, .43f);
            if (cameraRef != null) { previousClear = cameraRef.clearFlags; previousBackground = cameraRef.backgroundColor; cameraRef.clearFlags = CameraClearFlags.Skybox; cameraRef.backgroundColor = new Color(.062f, .042f, .092f); }
        }
        void RestoreEnvironment()
        {
            if (!environmentApplied) return; environmentApplied = false; RenderSettings.skybox = previousSky; RenderSettings.sun = previousSun; RenderSettings.ambientMode = previousMode; RenderSettings.ambientLight = previousAmbient;
            RenderSettings.ambientSkyColor = previousSkyColor; RenderSettings.ambientEquatorColor = previousEquatorColor; RenderSettings.ambientGroundColor = previousGroundColor; RenderSettings.fog = previousFog; RenderSettings.reflectionIntensity = previousReflection;
            if (previousSun != null) previousSun.enabled = previousSunEnabled;
            if (cameraRef != null) { cameraRef.clearFlags = previousClear; cameraRef.backgroundColor = previousBackground; }
        }

        // The menu turns the outfit to you after you point at it; otherwise it keeps turning by itself.
        public void FacePreview() { if (PreviewAnchor == null || Head == null) return; var toward = Head.position - PreviewAnchor.position; toward.y = 0; if (toward.sqrMagnitude > .000001f) PreviewAnchor.rotation = Quaternion.LookRotation(toward, Vector3.up); previewHold = .6f; }
        void Update() { if (!Ready || !shown) return; if (previewHold > 0) previewHold = Mathf.Max(0, previewHold - Time.deltaTime); else PreviewAnchor.Rotate(Vector3.up, -Time.deltaTime * .54f * Mathf.Rad2Deg, Space.Self); }
        void OnDisable() { Hide(); }
        void OnDestroy() { RestoreEnvironment(); if (content != null) Destroy(content); }
    }
}
#endif
