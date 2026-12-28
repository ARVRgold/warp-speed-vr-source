using System;

namespace Ashfall.Integration.Playable.Safety
{
    /// <summary>Where reports go. Send answers once, on the main thread: true only when the service has the report.</summary>
    public interface IReportSink { void Send(SafetyReport report, Action<bool> answer); }

    /// <summary>
    /// Empties the outbox: on a new report, at the start of the game and after a sign-in, one report after the other, and at
    /// most one round a minute. The first refusal ends the round; the report stays in the outbox until the service accepts it.
    /// </summary>
    public sealed class SafetyPost
    {
        public const double Gap = 60, Patience = 45;
        readonly SafetyBook book; readonly IReportSink sink; bool wanted, sending; double last = double.NegativeInfinity, clock, since; int turn; string asked;
        /// <summary>Rounds begun, reports accepted, sends that failed.</summary>
        public int Rounds { get; private set; }
        public int Accepted { get; private set; }
        public int Failed { get; private set; }
        public bool Busy { get { return sending; } }

        public SafetyPost(SafetyBook book, IReportSink sink) { this.book = book; this.sink = sink; }
        /// <summary>A reason to try: a new report, the start of the game, a sign-in. Kept until the minute is over.</summary>
        public void Wake() { wanted = true; }
        public void Tick(double now)
        {
            clock = now; if (sending) { if (now - since > Patience) { turn++; sending = false; Failed++; last = now; book.Later(asked); } return; }
            if (!wanted || now - last < Gap) return; wanted = false; if (book.Waiting.Count == 0) return;
            Rounds++; last = now; Next();
        }
        void Next()
        {
            if (book.Waiting.Count == 0) return; var report = book.Waiting[0]; asked = report.Id; sending = true; since = clock; int mine = ++turn;
            try { sink.Send(report, ok => Answer(mine, report, ok)); }
            catch (Exception) { Answer(mine, report, false); }
        }
        void Answer(int mine, SafetyReport report, bool ok)
        {
            // The service has it, even when the answer came too late for this round.
            if (ok) { book.Accepted(report.Id); Accepted++; }
            if (mine != turn || !sending) return; sending = false; if (!ok) { Failed++; book.Later(report.Id); return; }
            Next();
        }
    }
}
