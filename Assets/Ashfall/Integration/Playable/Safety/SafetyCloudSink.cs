#if UNITY_6000_0_OR_NEWER
using System;
using System.Globalization;
using System.Text;
using System.Threading.Tasks;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.Progression;
using System.Collections.Generic;
using Unity.Services.Authentication;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Safety
{
    /// <summary>
    /// Unity Cloud Save over its web interface, no package: each report becomes one value of the signed-in player's own data,
    /// "report_&lt;id&gt;". The same key again only overwrites the same report, so a lost answer cannot double it.
    /// POST /v1/data/projects/{project}/players/{player}/items, https://docs.unity.com/en-us/oas-cloud-save/1.0.0
    /// </summary>
    public sealed class SafetyCloudSink : IReportSink
    {
        public const string Service = "https://cloud-save.services.api.unity.com"; const int Seconds = 20;
        /// <summary>Who is signed in: player id and access token. The token is used for this one request and never logged or kept.</summary>
        public struct Account { public string Player, Token; }
        readonly string service, project; readonly Func<Task<Account>> signIn;
        /// <summary>The service's last answer: 0 when none came.</summary>
        public long LastCode { get; private set; }
        public SafetyCloudSink(string service, string project, Func<Task<Account>> signIn) { this.service = service; this.project = project; this.signIn = signIn; }

        /// <summary>The real service, only in a game somebody plays: the editor, batch runs and tools with ASHFALL_OFFLINE keep their reports in the outbox.</summary>
        public static IReportSink Real()
        {
            if (Application.isEditor || Application.isBatchMode || !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("ASHFALL_OFFLINE")) || string.IsNullOrEmpty(Application.cloudProjectId)) return new Shut();
            return new SafetyCloudSink(Service, Application.cloudProjectId, async () => { await new R26UnityOnlineRooms().SignIn(); return new Account { Player = AuthenticationService.Instance.PlayerId, Token = AuthenticationService.Instance.AccessToken }; });
        }
        sealed class Shut : IReportSink { public void Send(SafetyReport report, Action<bool> answer) { answer(false); } }

        public static byte[] Body(SafetyReport report) { return new UTF8Encoding(false).GetBytes(ProgressionJson.Write(new Dictionary<string, object>(StringComparer.Ordinal) { { "key", report.Key }, { "value", report.Save() } }, false)); }

        public async void Send(SafetyReport report, Action<bool> answer)
        {
            bool ok = false;
            try
            {
                var who = await signIn(); if (string.IsNullOrEmpty(who.Player) || string.IsNullOrEmpty(who.Token)) throw new InvalidOperationException("not signed in");
                ok = await Put(service + "/v1/data/projects/" + Uri.EscapeDataString(project) + "/players/" + Uri.EscapeDataString(who.Player) + "/items", who.Token, Body(report));
                Debug.Log("SAFETY report " + (ok ? "delivered" : "waits: the service answered " + LastCode.ToString(CultureInfo.InvariantCulture)));
            }
            catch (Exception e) { Debug.LogWarning("SAFETY report waits: " + e.GetType().Name); }
            answer(ok);
        }
        async Task<bool> Put(string url, string token, byte[] body)
        {
            LastCode = 0;
            using (var request = new UnityWebRequest(url, "POST"))
            {
                request.uploadHandler = new UploadHandlerRaw(body) { contentType = "application/json" }; request.downloadHandler = new DownloadHandlerBuffer(); request.timeout = Seconds; request.redirectLimit = 0; // the token goes to this address only
                request.SetRequestHeader("Authorization", "Bearer " + token); var done = new TaskCompletionSource<bool>(); request.SendWebRequest().completed += _ => done.TrySetResult(true); await done.Task;
                LastCode = request.responseCode; return request.result == UnityWebRequest.Result.Success && LastCode >= 200 && LastCode < 300;
            }
        }
    }
}
#endif
