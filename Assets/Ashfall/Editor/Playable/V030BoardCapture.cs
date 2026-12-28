#if UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using Ashfall.Integration.Playable.WorldScores;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>Pictures of the arena boards in every state and shape, without starting the game: -executeMethod Ashfall.Editor.Playable.V030BoardCapture.Run -boardOutput DIR.</summary>
    public static class V030BoardCapture
    {
        public static void Run()
        {
            string output = ""; var args = Environment.GetCommandLineArgs(); for (int i = 0; i + 1 < args.Length; i++) if (args[i] == "-boardOutput") output = args[i + 1]; Directory.CreateDirectory(output); int exit = 0;
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                foreach (var shape in new[] { ("amp-sky", 2f), ("hull", 2.9f), ("windseam", 4.4f) })
                {
                    var boards = new GameObject("Boards " + shape.Item1).AddComponent<SpeedBoards>(); string at = Path.Combine(output, shape.Item1 + "-");
                    Shot(boards, shape, at + "1-start", Teams("TEAM DEATHMATCH", 0, 0, 300, 50)); Shot(boards, shape, at + "2-ahead", Teams("LIGHTNING ROD", 34, 21, 127, 50)); Shot(boards, shape, at + "3-behind", Teams("BOOTLEG", 88, 146, 17, 150));
                    Shot(boards, shape, at + "4-over", Teams("TEAM DEATHMATCH", 50, 48, 0, 50, "results")); Shot(boards, shape, at + "5-free", Free(3)); Shot(boards, shape, at + "6-free-behind", Free(6));
                    Shot(boards, shape, at + "7-wave", new R24WorldScoreState { Active = true, Stage = "match", Waves = true, WaveNumber = 4, WaveBotsAlive = 11, WaveBotsTotal = 14, WaveLives = 2, WaveMaxLives = 3, Title = "ALL-NIGHTER" });
                    Shot(boards, shape, at + "8-breather", new R24WorldScoreState { Active = true, Stage = "match", Waves = true, WaveNumber = 12, WaveInBreather = true, WaveBreatherSeconds = 9, WaveLives = 1, WaveMaxLives = 5, Title = "ALL-NIGHTER" });
                    Shot(boards, shape, at + "9-idle", new R24WorldScoreState()); boards.gameObject.SetActive(false);
                }
            }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); exit = 1; }
            EditorApplication.Exit(exit);
        }

        static readonly string[] Names = { "REED", "SPLICE", "TENOR", "MARGARINE", "KATASTROPHE", "OX", "VESPER" };
        static R24WorldScoreState Teams(string title, int us, int them, int seconds, int cap, string stage = "match")
        {
            var players = new R24WorldScoreRow[8]; for (int i = 0; i < 8; i++) players[i] = new R24WorldScoreRow { Id = i == 2 ? "player" : "b" + i, Name = i == 2 ? "Player" : Names[i % 7], Team = i % 2, Kills = Mathf.Max(0, (i % 2 == 0 ? us : them) / 3 - i), Score = 0 };
            return new R24WorldScoreState { Active = true, Stage = stage, Teams = 2, OwnTeam = 0, OwnId = "player", Title = title, Seconds = seconds, Cap = cap, Players = players, Rows = new[] { new R24WorldScoreRow { Team = 0, Score = us }, new R24WorldScoreRow { Team = 1, Score = them } } };
        }
        static R24WorldScoreState Free(int own)
        {
            var players = new R24WorldScoreRow[8]; for (int i = 0; i < 8; i++) players[i] = new R24WorldScoreRow { Id = i == own ? "player" : "b" + i, Name = Names[i % 7], Team = -1, Kills = 19 - i * 2, Score = 19 - i * 2 };
            return new R24WorldScoreState { Active = true, Stage = "match", OwnId = "player", Title = "FREE-FOR-ALL", Seconds = 222, Cap = 25, Players = players, Rows = players };
        }
        static void Shot(SpeedBoards boards, (string, float) shape, string file, R24WorldScoreState state)
        {
            var canvas = boards.Preview("forge:" + shape.Item1, shape.Item2, state); var flat = RenderTexture.GetTemporary(canvas.width, canvas.height, 0, RenderTextureFormat.ARGB32); Graphics.Blit(canvas, flat); RenderTexture.active = flat;
            var picture = new Texture2D(flat.width, flat.height, TextureFormat.RGB24, false); picture.ReadPixels(new Rect(0, 0, flat.width, flat.height), 0, 0); picture.Apply(); RenderTexture.active = null; RenderTexture.ReleaseTemporary(flat); File.WriteAllBytes(file + ".png", picture.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(picture);
        }
    }
}
#endif
