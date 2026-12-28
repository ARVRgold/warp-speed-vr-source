#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable.Speed
{
    // What a race is flown on: the course's scenery, moving world, song and synth. It outlives a single run, so AGAIN is a
    // countdown instead of a load, and a cup can prepare its next course. One stage exists at a time.
    internal sealed class SkyjackStage : MonoBehaviour
    {
        internal static readonly Vector3 Home = new Vector3(0, 600, 0);
        internal SkyjackCourse Course { get; private set; }
        internal SkyjackWorld World { get; private set; }
        internal SkyjackMusic Music { get; private set; }
        internal SkyjackScore Score { get; private set; }
        internal R23PlayableMap Scene { get; private set; }
        internal bool Ready { get; private set; }
        internal string Failure { get; private set; }
        internal float Progress { get; private set; }
        internal float LoadSeconds { get; private set; }

        internal static SkyjackStage Create(Transform parent)
        {
            var stage = new GameObject("Race stage").AddComponent<SkyjackStage>();
            stage.transform.SetParent(parent, false);
            stage.transform.position = Home;
            return stage;
        }

        internal IEnumerator Prepare(SkyjackCourse course, Camera view)
        {
            float started = Time.realtimeSinceStartup;
            Course = course; Failure = null; Progress = .05f;
            if (!SkyjackCourses.Loaded) yield return SkyjackCourses.Load();
            if (!course.Installed) { Failure = course.Title + " is not installed"; yield break; }
            if (course.Data != null)
            {
                Scene = new GameObject("Course " + course.Id).AddComponent<R23PlayableMap>();
                Scene.transform.SetParent(transform, false);
                Scene.BindViewCamera(view);
                Scene.SetWorldVisible(false);
                Scene.LoadTrack(course.Id, course.Title, course.Folder);
                while (Scene.IsLoading) { Progress = Mathf.Min(.85f, Progress + Time.unscaledDeltaTime * .12f); yield return null; }
                if (!Scene.IsLoaded) { Failure = Scene.LoadError; yield break; }
            }
            Build();
            Progress = 1;
            LoadSeconds = Time.realtimeSinceStartup - started;
            Ready = true;
            Debug.Log("RACE STAGE " + course.Id + " ready in " + LoadSeconds.ToString("0.00") + " s, line " + SkyjackTrack.Length.ToString("0") + " m, " + SkyjackTrack.GateS.Length + " rings, " + World.Hazards.Count + " hazards");
        }

        // SOUNDHOLE is built in code and needs no files: ready in the same frame, as in 0.2.x.
        internal void PrepareNow(SkyjackCourse course)
        {
            Course = course; Failure = null;
            Build();
            Ready = true;
        }

        void Build()
        {
            Music = new SkyjackMusic(transform);
            StartCoroutine(Music.Warm());
            World = new SkyjackWorld(transform, Music, Course, Scene);
            Score = new SkyjackScore(this, Course);
        }

        internal void Show(bool on)
        {
            if (Scene != null) Scene.SetWorldVisible(on);
            if (gameObject.activeSelf != on && Ready) gameObject.SetActive(on);
        }

        internal float FarClip => Course.Data != null ? Mathf.Clamp(Course.Data.farClip, 200, 2500) : 1150;

        void OnDestroy()
        {
            Score?.Dispose(); World?.Dispose(); Music?.Dispose();
            if (Scene != null) Scene.DisposeMap();
        }
    }
}
#endif
