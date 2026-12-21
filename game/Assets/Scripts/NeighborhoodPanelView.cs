using System;
using UnityEngine;

namespace DetectiveCity
{
    internal enum NeighborhoodPanel { None, Inspect, Witness, Notebook, Deduction }
    internal enum NeighborhoodCommand { None, Interact, Notebook, Deduction, Close, RetryClue, Ask, ShowSighting, Submit, Start, Reset }

    internal sealed class NeighborhoodPanelView
    {
        private static readonly string[] Movers = { "Caretaker", "Attendant", "Café owner" };
        private static readonly string[] Reasons = { "Protect it from leak", "Theft", "Unknown" };
        private static readonly string[] Places = { "Station Office", "Café", "Station exit" };
        private static readonly string[] MoverIds = { "caretaker", "attendant", "cafe-owner" };
        private static readonly string[] ReasonIds = { "leak", "theft", "unknown" };
        private static readonly string[] PlaceIds = { "office", "cafe", "exit" };

        private GUIStyle heading;
        private GUIStyle text;
        private Vector2 notebookScroll;
        private int mover = -1, reason = -1, place = -1;

        public void ClearDeduction() => mover = reason = place = -1;

        public CaseAction Deduction() => new CaseAction
        {
            kind = "submit", mover = MoverIds[mover], reason = ReasonIds[reason], place = PlaceIds[place]
        };

        public NeighborhoodCommand Draw(NeighborhoodPanel panel, NeighborhoodLayout layout, InvestigationPoint nearby,
            InvestigationPoint selected, NeighborhoodCaseClient client, bool askedWitness)
        {
            heading ??= new GUIStyle(GUI.skin.label) { fontSize = 23, fontStyle = FontStyle.Bold };
            text ??= new GUIStyle(GUI.skin.label) { fontSize = 16, wordWrap = true };
            float scale = Mathf.Min(Screen.width / 960f, Screen.height / 600f);
            Matrix4x4 previous = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            try
            {
                float width = Screen.width / scale;
                float height = Screen.height / scale;
                DrawObjective(layout.Location, client.State);
                if (panel == NeighborhoodPanel.None)
                {
                    DrawSigns(layout, scale, height);
                    return DrawToolbar(nearby, client, width, height);
                }
                return DrawPanel(panel, selected, client, askedWitness, width, height);
            }
            finally
            {
                GUI.matrix = previous;
            }
        }

        private static void DrawSigns(NeighborhoodLayout layout, float scale, float height)
        {
            foreach ((string label, Vector3 position) in layout.Signs)
            {
                Vector3 screen = layout.ViewCamera.WorldToScreenPoint(position);
                GUI.Box(new Rect(screen.x / scale - 59, height - screen.y / scale - 12, 118, 24), label);
            }
        }

        private void DrawObjective(string location, CaseView state)
        {
            GUI.Box(new Rect(20, 18, 365, 124), GUIContent.none);
            GUI.Label(new Rect(34, 24, 338, 32), state?.solved == true ? "Pocket watch case solved" : "Missing pocket watch", heading);
            GUI.Label(new Rect(34, 60, 338, 70),
                location + "\nFind the watch with the swallow engraving. Establish who moved it and why.", text);
        }

        private NeighborhoodCommand DrawToolbar(InvestigationPoint nearby, NeighborhoodCaseClient client, float width, float height)
        {
            float y = height - 52;
            GUI.Box(new Rect(20, y, 320, 32), "WASD / Arrows · E to interact · N for notebook");
            if (client.State == null)
            {
                GUI.Label(new Rect(34, 145, 345, 60), client.IsWaiting ? "Opening the case…" : client.Error, text);
                return Button(new Rect(width - 164, y, 144, 32), "Start case", !client.IsWaiting)
                    ? NeighborhoodCommand.Start : NeighborhoodCommand.None;
            }
            if (GUI.Button(new Rect(width - 259, 20, 115, 34), $"Notebook ({client.State.notebook.Length})"))
                return NeighborhoodCommand.Notebook;
            if (GUI.Button(new Rect(width - 133, 20, 113, 34), "Deduction"))
                return NeighborhoodCommand.Deduction;
            if (nearby != null && Button(new Rect(width - 250, y, 230, 32),
                    (nearby.IsWitness ? "Talk to " : "Inspect ") + nearby.Title, !client.IsWaiting))
                return NeighborhoodCommand.Interact;
            return NeighborhoodCommand.None;
        }

        private NeighborhoodCommand DrawPanel(NeighborhoodPanel panel, InvestigationPoint selected,
            NeighborhoodCaseClient client, bool askedWitness, float width, float height)
        {
            float left = (width - 580) / 2;
            float top = (height - 385) / 2;
            GUI.Box(new Rect(left, top, 580, 385), GUIContent.none);
            string title = panel == NeighborhoodPanel.Notebook ? "Notebook"
                : panel == NeighborhoodPanel.Deduction ? "Make a deduction" : selected.Title;
            GUI.Label(new Rect(left + 20, top + 12, 424, 38), title, heading);
            if (GUI.Button(new Rect(left + 472, top + 13, 88, 32), "Close"))
                return NeighborhoodCommand.Close;

            if (client.State == null)
            {
                GUI.Label(new Rect(left + 20, top + 65, 530, 75), client.Error ?? "Opening the case…", text);
                return NeighborhoodCommand.None;
            }
            return panel switch
            {
                NeighborhoodPanel.Notebook => DrawNotebook(client.State, left, top),
                NeighborhoodPanel.Deduction => DrawDeduction(client, left, top),
                _ => DrawInteraction(panel, selected, client, askedWitness, left, top)
            };
        }

        private NeighborhoodCommand DrawInteraction(NeighborhoodPanel panel, InvestigationPoint selected,
            NeighborhoodCaseClient client, bool asked, float left, float top)
        {
            string message = client.IsWaiting ? "Checking…" : client.Error
                ?? (panel == NeighborhoodPanel.Witness && !asked ? "Choose a question for this witness." : client.State.message);
            GUI.Label(new Rect(left + 20, top + 65, 530, 140), message, text);
            if (panel == NeighborhoodPanel.Inspect)
                return client.Error != null && Button(new Rect(left + 20, top + 310, 118, 36), "Try again", !client.IsWaiting)
                    ? NeighborhoodCommand.RetryClue : NeighborhoodCommand.None;
            string caption = selected.Topic == "sighting" ? "What did you see?" : "Ask about the missing watch";
            if (Button(new Rect(left + 20, top + 275, 252, 38), caption, !client.IsWaiting))
                return NeighborhoodCommand.Ask;
            if (selected.Id == "caretaker" && Array.Exists(client.State.notebook, card => card.id == "sighting")
                && Button(new Rect(left + 284, top + 275, 252, 38), "Show the café sighting", !client.IsWaiting))
                return NeighborhoodCommand.ShowSighting;
            return NeighborhoodCommand.None;
        }

        private NeighborhoodCommand DrawNotebook(CaseView state, float left, float top)
        {
            float contentHeight = 0;
            foreach (NotebookCard card in state.notebook)
                contentHeight += CardHeight(card);
            notebookScroll = GUI.BeginScrollView(new Rect(left + 20, top + 63, 540, 287), notebookScroll,
                new Rect(0, 0, 518, Mathf.Max(286, contentHeight)));
            if (state.notebook.Length == 0)
                GUI.Label(new Rect(0, 2, 500, 40), "Inspect objects and question witnesses to record evidence.", text);
            float y = 0;
            foreach (NotebookCard card in state.notebook)
            {
                GUI.Label(new Rect(0, y, 495, 34), card.title, heading);
                GUI.Label(new Rect(0, y + 36, 492, CardHeight(card) - 40), card.detail, text);
                y += CardHeight(card);
            }
            GUI.EndScrollView();
            return NeighborhoodCommand.None;
        }

        private float CardHeight(NotebookCard card) => 50 + text.CalcHeight(new GUIContent(card.detail), 492);

        private NeighborhoodCommand DrawDeduction(NeighborhoodCaseClient client, float left, float top)
        {
            mover = Choose("Who moved it?", Movers, mover, left, top + 54);
            reason = Choose("Why?", Reasons, reason, left, top + 118);
            place = Choose("Where?", Places, place, left, top + 182);
            string feedback = client.IsWaiting ? "Checking your deduction…" : client.Error ?? client.State.message;
            GUI.Label(new Rect(left + 20, top + 249, 530, 78), feedback, text);
            if (Button(new Rect(left + 20, top + 334, 137, 33), "Restart case", !client.IsWaiting))
                return NeighborhoodCommand.Reset;
            if (Button(new Rect(left + 372, top + 334, 188, 33), "Submit deduction",
                    !client.IsWaiting && !client.State.solved && mover >= 0 && reason >= 0 && place >= 0))
                return NeighborhoodCommand.Submit;
            return NeighborhoodCommand.None;
        }

        private int Choose(string label, string[] choices, int selected, float left, float top)
        {
            GUI.Label(new Rect(left + 20, top, 530, 24), label, text);
            return GUI.SelectionGrid(new Rect(left + 20, top + 26, 540, 29), selected, choices, 3);
        }

        private static bool Button(Rect bounds, string caption, bool enabled)
        {
            bool previous = GUI.enabled;
            GUI.enabled = enabled && previous;
            bool clicked = GUI.Button(bounds, caption);
            GUI.enabled = previous;
            return clicked;
        }
    }
}
