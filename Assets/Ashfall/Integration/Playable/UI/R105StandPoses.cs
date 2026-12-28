#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Appearance;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    // Targets in the stand body's frame, with +Z facing the viewer at rest.
    internal static class R105StandPoses
    {
        internal enum Pose { Relaxed, Hips, Crossed, Wave, Guard, Clasped, Chest, Salute, Point, Thinking, Shrug, Angled, HandsBack, Reach }

        internal readonly struct Assignment
        {
            public readonly Pose Pose;
            public readonly bool Mirrored;

            public Assignment(Pose pose, bool mirrored = false)
            {
                Pose = pose;
                Mirrored = mirrored;
            }
        }

        readonly struct Hand
        {
            public readonly Vector3 Position, Forward, Up;

            public Hand(Vector3 position, Vector3 forward, Vector3 up)
            {
                Position = position;
                Forward = forward;
                Up = up;
            }

            public void Apply(Transform target, bool mirrored)
            {
                target.localPosition = Reflect(Position, mirrored);
                target.localRotation = Quaternion.LookRotation(Reflect(Forward, mirrored), Reflect(Up, mirrored));
            }
        }

        readonly struct Targets
        {
            public readonly float Yaw;
            public readonly Vector3 HeadAngles;
            public readonly Hand? Left, Right;

            public Targets(float yaw, Vector3 headAngles, Hand? left = null, Hand? right = null)
            {
                Yaw = yaw;
                HeadAngles = headAngles;
                Left = left;
                Right = right;
            }
        }

        static Dictionary<string, Assignment> assignments;
        static readonly char[] RowSeparators = { '\r', '\n' };

        internal static Assignment ForStyle(string id)
        {
            if (id == null) return default;
            if (assignments == null) assignments = LoadAssignments();
            return assignments.TryGetValue(id, out var assignment) ? assignment : default;
        }

        static Dictionary<string, Assignment> LoadAssignments()
        {
            var result = new Dictionary<string, Assignment>(StringComparer.Ordinal);
            var source = Resources.Load<TextAsset>("R105StandPoseAssignments");
            if (source == null) return result;
            foreach (var row in source.text.Split(RowSeparators, StringSplitOptions.RemoveEmptyEntries))
            {
                var fields = row.Split(' ');
                if (fields.Length >= 2 && Enum.TryParse(fields[1], out Pose pose))
                    result[fields[0]] = new Assignment(pose, fields.Length == 3 && fields[2] == "mirror");
            }
            return result;
        }

        internal static void Apply(Assignment assignment, bool customKit, Transform body, Transform head, Transform left, Transform right)
        {
            Targets targets = ForPose(assignment.Pose);
            bool mirror = assignment.Mirrored;
            float side = mirror ? -1 : 1;
            body.localRotation = Quaternion.Euler(0, side * targets.Yaw, 0);
            head.localRotation = Quaternion.Euler(targets.HeadAngles.x, side * targets.HeadAngles.y, side * targets.HeadAngles.z);

            R23MenuGlovePreview.SetPose(left, true, customKit);
            R23MenuGlovePreview.SetPose(right, false, customKit);
            // Lower resting wrists enough for the preview solver to release its elbow bend.
            left.localPosition += Vector3.down * .055f;
            right.localPosition += Vector3.down * .055f;
            (mirror ? targets.Right : targets.Left)?.Apply(left, mirror);
            (mirror ? targets.Left : targets.Right)?.Apply(right, mirror);
        }

        static Vector3 Reflect(Vector3 value, bool mirrored) =>
            mirrored ? new Vector3(-value.x, value.y, value.z) : value;

        static Hand Grip(float x, float y, float z, float forwardX, float forwardY, float forwardZ, Vector3 up) =>
            new Hand(new Vector3(x, y, z), new Vector3(forwardX, forwardY, forwardZ), up);

        static Targets ForPose(Pose pose)
        {
            switch (pose)
            {
                case Pose.Hips:
                    return new Targets(12, new Vector3(0, -8, 4),
                        Grip(-.235f, 1.035f, .105f, .55f, -.4f, .7f, Vector3.left),
                        Grip(.235f, 1.055f, .11f, -.55f, -.4f, .7f, Vector3.right));
                case Pose.Crossed:
                    return new Targets(8, new Vector3(0, -6, 4),
                        Grip(.025f, 1.245f, .305f, .94f, .32f, -.1f, Vector3.up),
                        Grip(-.085f, 1.31f, .265f, -.94f, .16f, -.25f, Vector3.up));
                case Pose.Wave:
                    return new Targets(7, new Vector3(-3, 4, -6),
                        Grip(-.245f, 1.02f, .09f, .36f, -.81f, .42f, Vector3.left),
                        Grip(.46f, 1.56f, .16f, .18f, .97f, .15f, Vector3.back));
                case Pose.Guard:
                    return new Targets(16, new Vector3(2, -14, 0),
                        Grip(-.23f, 1.35f, .37f, .09f, .85f, .38f, Vector3.forward),
                        Grip(.255f, 1.43f, .30f, -.18f, .9f, .3f, Vector3.forward));
                case Pose.Clasped:
                    return new Targets(6, new Vector3(3, -5, 0),
                        Grip(-.135f, 1.06f, .29f, .82f, -.3f, .47f, Vector3.up),
                        Grip(.12f, 1.075f, .285f, -.82f, -.35f, .43f, Vector3.up));
                case Pose.Chest:
                    return new Targets(2, new Vector3(1, 1, -4),
                        Grip(-.145f, 1.29f, .28f, .94f, .06f, .24f, Vector3.forward),
                        Grip(.165f, 1.31f, .29f, -.91f, -.09f, .26f, Vector3.up));
                case Pose.Salute:
                    return new Targets(6, new Vector3(-4, -6, -4), right:
                        Grip(.27f, 1.71f, .20f, -.82f, .24f, .3f, Vector3.up));
                case Pose.Point:
                    return new Targets(18, new Vector3(0, -12, -6),
                        Grip(-.35f, .89f, .045f, -.4f, -.90f, .15f, Vector3.forward),
                        Grip(.335f, 1.33f, .345f, .18f, .16f, .97f, Vector3.down));
                case Pose.Thinking:
                    return new Targets(14, new Vector3(7, -5, 6),
                        Grip(-.15f, 1.16f, .25f, .92f, .07f, .2f, Vector3.up),
                        Grip(.14f, 1.405f, .235f, -.36f, .91f, .06f, Vector3.forward));
                case Pose.Shrug:
                    return new Targets(8, new Vector3(-4, -3, -8),
                        Grip(-.44f, 1.30f, .23f, -.45f, .7f, .52f, Vector3.back),
                        Grip(.45f, 1.395f, .21f, .41f, .72f, .5f, Vector3.back));
                case Pose.Angled:
                    return new Targets(38, new Vector3(0, -10, 3),
                        Grip(-.28f, .865f, -.055f, -.06f, -.98f, .02f, Vector3.forward),
                        Grip(.27f, .875f, .07f, .07f, -.98f, .08f, Vector3.forward));
                case Pose.HandsBack:
                    return new Targets(0, Vector3.zero,
                        Grip(-.205f, 1.06f, -.21f, .7f, -.45f, -.28f, Vector3.back),
                        Grip(.205f, 1.06f, -.21f, -.7f, -.45f, -.28f, Vector3.back));
                case Pose.Reach:
                    return new Targets(15, new Vector3(6, -11, 3),
                        Grip(-.32f, 1.31f, .46f, -.11f, -.45f, .87f, Vector3.up),
                        Grip(.33f, 1.45f, .45f, .14f, -.49f, .83f, Vector3.up));
                default:
                    return default;
            }
        }
    }
}
#endif
