#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Safety;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// SETTINGS / PLAYERS (0.3.2): the last people you met with BLOCK and REPORT, and the people you blocked with UNBLOCK. The
    /// same reasons and words as the player card on the map (R32TacticalMap.Card.cs). Real names stand here, also of blocked
    /// players: this is the page where the right one has to be found again. Ids are never shown.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const int PlayersTab = 6, PlayersPerPage = 6;
        enum PlayersStep { List, Report, Said }
        PlayersStep playersStep; bool playersBlocked; int playersPage; SafetyPerson playersWho; string playersHead, playersNote; bool playersAsk;

        /// <summary>A match mode in the words of the menus ("TEAM DEATHMATCH").</summary>
        internal static string ModeWords(string preset) { return PresetLabel(preset); }
        /// <summary>Opens SETTINGS on PLAYERS (captures, tests).</summary>
        public void OpenPlayers(bool blocked) { settingsTab = PlayersTab; settingsPage = -1; playersStep = PlayersStep.List; playersBlocked = blocked; playersPage = 0; if (Page == R23UiPage.Settings) Build(); else SetPage(R23UiPage.Settings); }

        /// <summary>BACK inside the report steps goes to the list first.</summary>
        bool PlayersBack() { if (settingsTab != PlayersTab || playersStep == PlayersStep.List) return false; playersStep = PlayersStep.List; Build(); return true; }
        bool BlockPlayer(SafetyPerson p) { var loop = GetComponentInParent<R23PlayableLoop>(); var session = loop == null ? null : loop.LanSession; return session != null ? session.BlockPlayer(p.Id, p.Name) : SafetyDesk.Block(p.Id, p.Name); }

        void BuildPlayers(Transform sheet, Vector2 size, float y)
        {
            float pad = SetPad, inner = size.x - pad * 2f, h = W(TargetDeg), step = h + W(.45f); var book = SafetyDesk.Book;
            if (playersStep == PlayersStep.Report) { BuildReasons(sheet, size, y, step, h); return; }
            if (playersStep == PlayersStep.Said) { BuildSaid(sheet, size, y, h); return; }
            var list = playersBlocked ? book.Blocked : book.Recent; y += W(.7f); float half = (inner - .02f) * .5f;
            for (int i = 0; i < 2; i++)
            {
                bool blocked = i == 1; var view = PlayersChip(sheet, size, blocked ? "BLOCKED  " + book.Blocked.Count : "MET LATELY  " + book.Recent.Count, pad + i * (half + .02f), y, half, h, 300 + i,
                    blocked ? "Everybody you blocked, and the way back." : "The last 20 people you were in a room with.", delegate { playersBlocked = blocked; playersPage = 0; Build(); });
                view.SetChosen(playersBlocked == blocked);
            }
            y += step + W(.5f); int pages = Mathf.Max(1, (list.Count + PlayersPerPage - 1) / PlayersPerPage); playersPage = Mathf.Clamp(playersPage, 0, pages - 1);
            if (list.Count == 0)
            {
                PosterText(sheet, size, playersBlocked ? "NOBODY" : "NOBODY YET", ZineFont.Marker, 2.6f, ZineTheme.Toner, pad, y + W(1f), inner);
                PosterWrap(sheet, size, playersBlocked ? "You have not blocked anybody. BLOCK is on this page and on the card of a player on your map." : "Play in a room with others and they show up here.", ZineFont.BarlowSemiBold, 1.4f, ZineTheme.Toner, pad, y + W(1f) + Adv(2.6f) + W(.6f), inner * .8f, W(6f)); return;
            }
            step = h + W(.85f); float wide = .27f, name = inner - wide * 2 - .04f; var now = DateTime.UtcNow;
            for (int i = playersPage * PlayersPerPage; i < Mathf.Min(list.Count, (playersPage + 1) * PlayersPerPage); i++)
            {
                var p = list[i]; bool blocked = book.IsBlocked(p.Id);
                PosterFit(sheet, size, new[] { p.Name.ToUpperInvariant() }, ZineFont.BarlowBold, 1.6f, ZineTheme.Toner, pad, y + W(.05f), name);
                PosterText(sheet, size, (playersBlocked ? "BLOCKED " : blocked ? "BLOCKED · MET " : "MET ") + SafetyRules.Ago(p.When, now), ZineFont.BarlowSemiBold, SmallText, blocked && !playersBlocked ? ZineTheme.StampRed : ZineTheme.Toner, pad, y + W(.05f) + Adv(1.6f), name);
                PlayersChip(sheet, size, blocked ? "UNBLOCK" : "BLOCK", pad + name + .02f, y, wide, h, 310 + i * 2, blocked ? "You hear them again, see their name, and they can join your rooms." : "You never hear them again. They cannot join a room you host, and rooms they host leave your list.", delegate { PressBlock(p, blocked); });
                PlayersChip(sheet, size, "REPORT", pad + name + .04f + wide, y, wide, h, 311 + i * 2, "Tell us what happened. Only names, the room, the map and your reason are sent.", delegate { playersWho = p; playersStep = PlayersStep.Report; Build(); });
                y += step;
            }
            if (pages > 1)
            {
                var values = new string[pages]; for (int i = 0; i < pages; i++) values[i] = (i + 1) + " / " + pages; float w = .46f, ch = W(BottomDeg + .4f);
                var turn = Track(ZineLane.Create(sheet, "PAGE", new Vector2(w, ch), ZineZone.Wall, values, playersPage, 239, .36f)); FitValue(turn); turn.Changed += delegate(int i) { playersPage = i; Build(); }; Place(turn, size, size.x - pad - w, size.y - pad - ch, turn.Size);
            }
        }
        void PressBlock(SafetyPerson p, bool blocked)
        {
            if (blocked) SafetyDesk.Unblock(p.Id);
            else if (!BlockPlayer(p)) { playersWho = p; playersHead = "NOT BLOCKED"; playersNote = SafetyDesk.Book.Blocked.Count >= SafetyRules.MostBlocked ? "Your block list is full. Unblock somebody first." : "That did not work. Try again."; playersAsk = false; playersStep = PlayersStep.Said; }
            Build();
        }
        void BuildReasons(Transform sheet, Vector2 size, float y, float step, float h)
        {
            float pad = SetPad, inner = size.x - pad * 2f, half = (inner - .02f) * .5f;
            PosterFit(sheet, size, new[] { "REPORT " + playersWho.Name.ToUpperInvariant() }, ZineFont.BarlowBold, 2.2f, ZineTheme.Toner, pad, y, inner); y += Adv(2.2f);
            PosterText(sheet, size, "What happened? One press sends it.", ZineFont.BarlowSemiBold, 1.4f, ZineTheme.Toner, pad, y, inner); y += Adv(1.4f) + W(.8f);
            for (int i = 0; i < SafetyRules.ReasonWords.Length; i++)
            {
                var reason = (SafetyReason)i;
                PlayersChip(sheet, size, SafetyRules.ReasonWords[i], pad + i % 2 * (half + .02f), y + i / 2 * (step + W(.3f)), half, h, 330 + i, "Sends your name, theirs, the room, the map and this reason. Nothing else, and no voice.", delegate
                {
                    var filed = SafetyDesk.Report(playersWho.Id, playersWho.Name, reason); bool blocked = SafetyDesk.IsBlocked(playersWho.Id); playersAsk = !blocked && (filed == SafetyFiled.Filed || filed == SafetyFiled.Already);
                    playersHead = filed == SafetyFiled.Filed ? "THANK YOU" : filed == SafetyFiled.Already ? "ALREADY REPORTED" : "NOT SAVED";
                    playersNote = filed == SafetyFiled.Filed ? "Your report is saved and will be sent." : filed == SafetyFiled.Already ? "You told us about this before." : filed == SafetyFiled.Full ? "Too many reports are waiting to be sent. Play online once, then try again." : "That did not work. Try again.";
                    playersStep = PlayersStep.Said; Build();
                });
            }
        }
        void BuildSaid(Transform sheet, Vector2 size, float y, float h)
        {
            float pad = SetPad, inner = size.x - pad * 2f, half = (inner - .02f) * .5f;
            PosterText(sheet, size, playersHead, ZineFont.Marker, 2.8f, ZineTheme.Toner, pad, y + W(.6f), inner); y += Adv(2.8f) + W(1.2f);
            PosterWrap(sheet, size, playersNote + (playersAsk ? "\nBlock this player too?" : ""), ZineFont.BarlowSemiBold, 1.5f, ZineTheme.Toner, pad, y, inner * .9f, W(5f)); y += W(5.6f);
            if (!playersAsk) { PlayersChip(sheet, size, "DONE", pad, y, half, h, 340, "", delegate { playersStep = PlayersStep.List; Build(); }); return; }
            PlayersChip(sheet, size, "BLOCK", pad, y, half, h, 341, "You never hear them again. They cannot join a room you host, and rooms they host leave your list.", delegate { playersStep = PlayersStep.List; PressBlock(playersWho, false); });
            PlayersChip(sheet, size, "NO", pad + half + .02f, y, half, h, 342, "", delegate { playersStep = PlayersStep.List; Build(); });
        }
        ZineChip PlayersChip(Transform sheet, Vector2 size, string label, float x, float y, float w, float h, int seed, string help, Action press)
        {
            var chip = Track(ZineChip.Create(sheet, label, new Vector2(w, h), ZineZone.Wall, seed)); chip.name = "Chip " + label; FitCaption(chip, ZineTheme.MenuText, 1.1f); chip.Activated += press;
            if (help.Length > 0) settingsZineHelp[chip] = help; Place(chip, size, x, y, chip.Size); return chip;
        }
    }
}
#endif
