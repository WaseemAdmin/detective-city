using System;
using UnityEngine;

namespace DetectiveCity
{
    internal enum NeighborhoodPanel { None, Inspect, Witness, Notebook, Deduction }
    internal enum NeighborhoodCommand { None, Interact, Notebook, Deduction, Close, RetryClue, Ask, ShowSighting, Submit, Start, Mute }

    internal sealed class NeighborhoodPanelView
    {
        private static readonly string[] Movers = { "Caretaker", "Attendant", "Café owner" };
        private static readonly string[] Reasons = { "Protect from leak", "Theft", "Unknown" };
        private static readonly string[] Places = { "Station office", "Café", "Station exit" };
        private static readonly string[] MoverIds = { "caretaker", "attendant", "cafe-owner" };
        private static readonly string[] ReasonIds = { "leak", "theft", "unknown" };
        private static readonly string[] PlaceIds = { "office", "cafe", "exit" };

        private static readonly Color Ink = new Color(0.05f, 0.12f, 0.15f);
        private static readonly Color Paper = new Color(0.98f, 0.94f, 0.82f);
        private static readonly Color Gold = new Color(1f, 0.76f, 0.31f);
        private static readonly Color Slate = new Color(0.12f, 0.25f, 0.28f);
        private GUIStyle heading, text, note, button, label;
        private Vector2 notebookScroll;
        private int mover = -1, reason = -1, place = -1;

        public void Reset()
        {
            mover = reason = place = -1;
            notebookScroll = Vector2.zero;
        }

        public CaseAction Deduction() => new CaseAction
        {
            kind = "submit", mover = MoverIds[mover], reason = ReasonIds[reason], place = PlaceIds[place]
        };

        private void PrepareStyles()
        {
            if (heading != null)
                return;
            heading = new GUIStyle(GUI.skin.label) { fontSize = 23, fontStyle = FontStyle.Bold };
            heading.normal.textColor = Gold;
            text = new GUIStyle(GUI.skin.label) { fontSize = 16, wordWrap = true };
            text.normal.textColor = Paper;
            note = new GUIStyle(text);
            note.normal.textColor = Ink;
            label = new GUIStyle(text) { alignment = TextAnchor.MiddleCenter, fontStyle = FontStyle.Bold };
            button = new GUIStyle(GUI.skin.button) { fontSize = 16, fontStyle = FontStyle.Bold };
        }

        private static void Fill(Rect area, Color tint)
        {
            Color previous = GUI.color;
            GUI.color = tint;
            GUI.DrawTexture(area, Texture2D.whiteTexture);
            GUI.color = previous;
        }

        public NeighborhoodCommand Draw(NeighborhoodPanel panel, NeighborhoodLayout layout, InvestigationPoint nearby,
            InvestigationPoint selected, NeighborhoodCaseClient client, string feedback, string notice, bool muted)
        {
            PrepareStyles();
            float scale = Mathf.Min(Screen.width / 960f, Screen.height / 600f);
            if (scale <= 0)
                return NeighborhoodCommand.None;
            Matrix4x4 previous = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            try
            {
                float width = Screen.width / scale;
                float height = Screen.height / scale;
                if (client.State == null)
                {
                    Fill(new Rect(width / 2 - 240, height / 2 - 90, 480, 180), Ink);
                    GUI.Label(new Rect(width / 2 - 210, height / 2 - 65, 420, 70),
                        client.IsWaiting ? "Opening the case…" : client.Error, text);
                    return Button(new Rect(width / 2 - 90, height / 2 + 18, 180, 42), "Start fresh", !client.IsWaiting)
                        ? NeighborhoodCommand.Start : NeighborhoodCommand.None;
                }
                if (notice != null && panel != NeighborhoodPanel.None)
                    GUI.Label(new Rect(0, height - 52, width, 35), "Added to notebook   /   " + notice, label);
                if (panel == NeighborhoodPanel.None)
                    return Explore(layout, nearby, client, width, height, scale, muted, notice);
                return DrawPanel(panel, selected, client, feedback, width, height);
            }
            finally
            {
                GUI.matrix = previous;
            }
        }

        private NeighborhoodCommand Explore(NeighborhoodLayout layout, InvestigationPoint target,
            NeighborhoodCaseClient client, float width, float height, float scale, bool muted, string notice)
        {
            Fill(new Rect(16, 16, 286, 163), Ink);
            Fill(new Rect(16, 16, 4, 163), Gold);
            GUI.Label(new Rect(32, 25, 267, 34), client.State.solved ? "Case solved" : "Missing watch", heading);
            Incident(32, 65);
            GUI.Label(new Rect(32, 124, 264, 52), client.State.solved
                ? "The family's watch is safe. Open Deduction to restart." : "Find the watch. Who moved it, why, and where?", text);
            if (!client.State.solved && client.State.notebook.Length == 0)
                GUI.Label(new Rect(20, 184, 258, 94), "Attendant\n“I promised the family I'd look after it.”", text);

            foreach ((string name, Vector3 position) in layout.Signs)
                Sign(layout.ViewCamera, name, position, scale, height);
            Sign(layout.ViewCamera, "Café owner", layout.CafeOwnerPosition + Vector3.up * 1.95f, scale, height);

            if (Button(new Rect(width - 334, 18, 174, 40), $"N   Notebook  ({client.State.notebook.Length})"))
                return NeighborhoodCommand.Notebook;
            if (Button(new Rect(width - 152, 18, 136, 40), "Deduction"))
                return NeighborhoodCommand.Deduction;
            if (Button(new Rect(width - 152, 66, 136, 34), muted ? "Sound off" : "Sound on"))
                return NeighborhoodCommand.Mute;

            float y = height - 58;
            Fill(new Rect(0, y - 6, width, 64), Ink);
            GUI.Label(new Rect(16, y - 2, 335, 30), "WASD / Arrows   Move     E   Interact", text);
            GUI.Label(new Rect(16, y + 21, 338, 28), layout.Location, text);
            string hint = client.State.notebook.Length == 0 ? "Find the empty stand or ask the attendant." : "N   Review your evidence";
            if (client.Error != null)
                hint = "Action unconfirmed. Reopen and retry.";
            GUI.Label(new Rect(354, y - 2, width - 645, 55), notice == null ? hint : "Notebook +  " + notice, text);
            if (target != null && Button(new Rect(width - 286, y + 2, 270, 42),
                    "E   " + (target.IsWitness ? "Talk to " : "Inspect ") + target.Title, !client.IsWaiting))
                return NeighborhoodCommand.Interact;
            return NeighborhoodCommand.None;
        }

        private void Sign(Camera camera, string caption, Vector3 position, float scale, float height)
        {
            Vector3 screen = camera.WorldToScreenPoint(position);
            var area = new Rect(screen.x / scale - 72, height - screen.y / scale - 13, 144, 26);
            Fill(area, Ink);
            GUI.Label(area, caption, label);
        }

        private NeighborhoodCommand DrawPanel(NeighborhoodPanel panel, InvestigationPoint selected,
            NeighborhoodCaseClient client, string feedback, float width, float height)
        {
            float x = (width - 630) / 2;
            float y = (height - 446) / 2;
            Fill(new Rect(x, y, 630, 446), Ink);
            Fill(new Rect(x, y, 630, 5), Gold);
            string title = panel switch
            {
                NeighborhoodPanel.Notebook => "Case notebook",
                NeighborhoodPanel.Deduction => client.State.solved ? "Case solved" : "Make a deduction",
                _ => selected.Id == "spill" ? "Empty watch stand" : selected.Title
            };
            GUI.Label(new Rect(x + 22, y + 17, 450, 40), title, heading);
            if (Button(new Rect(x + 475, y + 16, 132, 36), "Close   Esc"))
                return NeighborhoodCommand.Close;
            if (panel == NeighborhoodPanel.Notebook)
                return Notebook(client.State, x, y);

            string response = client.IsWaiting ? "Checking…" : client.Error ?? feedback;
            if (panel == NeighborhoodPanel.Deduction)
                return Deduct(client, response, x, y);
            return Interaction(selected, client, response, x, y);
        }

        private NeighborhoodCommand Interaction(InvestigationPoint point, NeighborhoodCaseClient client,
            string response, float x, float y)
        {
            bool stand = point.Id == "spill";
            if (point.Id == "watch" || stand)
                Incident(x + 26, y + 85);
            string intro = stand ? "A yellow tag hangs from the stand. The café counter faces the walkway."
                : point.Id == "attendant" ? "I promised the family I’d look after it. When I came back at 19:08, the stand was empty."
                : "Choose a question for this witness.";
            GUI.Label(new Rect(x + 26, y + 165, 575, 142), response ?? intro, text);
            bool ready = !client.IsWaiting;
            if (!point.IsWitness)
            {
                if ((client.Error != null || (stand && response == null)) &&
                    Button(new Rect(x + 25, y + 330, 270, 46), stand ? "Read Spill 07 tag" : "Try again", ready))
                    return NeighborhoodCommand.RetryClue;
                if (response != null && client.Error == null && Button(new Rect(x + 320, y + 330, 282, 46), "Open notebook", ready))
                    return NeighborhoodCommand.Notebook;
                return NeighborhoodCommand.None;
            }
            string caption = point.Topic == "sighting" ? "What went past?" : "Ask about the watch";
            if (Button(new Rect(x + 25, y + 330, 270, 46), caption, ready))
                return NeighborhoodCommand.Ask;
            if (point.Id == "caretaker" && Array.Exists(client.State.notebook, card => card.id == "sighting")
                && Button(new Rect(x + 310, y + 330, 292, 46), "Show the café sighting", ready))
                return NeighborhoodCommand.ShowSighting;
            return NeighborhoodCommand.None;
        }

        private NeighborhoodCommand Notebook(CaseView state, float x, float y)
        {
            Incident(x + 24, y + 66);
            float contentHeight = 0;
            foreach (NotebookCard card in state.notebook)
                contentHeight += CardHeight(card);
            notebookScroll = GUI.BeginScrollView(new Rect(x + 24, y + 138, 580, 230), notebookScroll,
                new Rect(0, 0, 552, Mathf.Max(228, contentHeight)));
            if (state.notebook.Length == 0)
                GUI.Label(new Rect(0, 0, 546, 80), "Find the watch. Check the empty stand and speak to the attendant or visit the café.", text);
            float row = 0;
            foreach (NotebookCard card in state.notebook)
            {
                float height = CardHeight(card);
                Fill(new Rect(0, row, 548, height - 7), Slate);
                GUI.Label(new Rect(10, row + 4, 520, 34), card.title, heading);
                GUI.Label(new Rect(10, row + 38, 518, height - 46), card.detail, text);
                row += height;
            }
            GUI.EndScrollView();
            return Button(new Rect(x + 428, y + 388, 176, 38), "Deduction")
                ? NeighborhoodCommand.Deduction : NeighborhoodCommand.None;
        }

        private float CardHeight(NotebookCard card) => 56 + text.CalcHeight(new GUIContent(card.detail), 518);

        private NeighborhoodCommand Deduct(NeighborhoodCaseClient client, string response, float x, float y)
        {
            bool solved = client.State.solved;
            if (!solved)
            {
                mover = Choose("Who moved it?", Movers, mover, x, y + 60);
                reason = Choose("Why?", Reasons, reason, x, y + 128);
                place = Choose("Where?", Places, place, x, y + 196);
            }
            string result = solved ? client.Resolution : "Use your notebook to support all three answers.";
            GUI.Label(new Rect(x + 24, y + (solved ? 120 : 270), 580, solved ? 190 : 102), solved ? client.Error ?? result : response ?? result, text);
            if (Button(new Rect(x + 23, y + 386, 166, 39), "Restart case", !client.IsWaiting))
                return NeighborhoodCommand.Start;
            if (Button(new Rect(x + 207, y + 386, 155, 39), "Notebook", !client.IsWaiting))
                return NeighborhoodCommand.Notebook;
            if (!solved && Button(new Rect(x + 385, y + 386, 220, 39), "Submit deduction",
                    !client.IsWaiting && mover >= 0 && reason >= 0 && place >= 0))
                return NeighborhoodCommand.Submit;
            return NeighborhoodCommand.None;
        }

        private int Choose(string title, string[] options, int choice, float x, float y)
        {
            GUI.Label(new Rect(x + 24, y, 582, 25), title, text);
            return GUI.SelectionGrid(new Rect(x + 24, y + 26, 582, 35), choice, options, 3, button);
        }

        private bool Button(Rect bounds, string caption, bool enabled = true)
        {
            bool previous = GUI.enabled;
            GUI.enabled = enabled && previous;
            bool clicked = GUI.Button(bounds, caption, button);
            GUI.enabled = previous;
            return clicked;
        }

        private void Incident(float x, float y)
        {
            Fill(new Rect(x, y, 254, 54), Paper);
            Swallow(x + 26, y + 26);
            GUI.Label(new Rect(x + 52, y + 5, 200, 46), "Family loan  ·  19:00\nSwallow engraving", note);
        }

        private static void Swallow(float x, float y)
        {
            Matrix4x4 before = GUI.matrix;
            var center = new Vector2(x, y);
            for (int side = -1; side <= 1; side += 2)
            {
                GUIUtility.RotateAroundPivot(side * -28, center);
                Fill(new Rect(x + (side < 0 ? -20 : 0), y - 4, 20, 6), Ink);
                GUI.matrix = before;
                GUIUtility.RotateAroundPivot(side * 22, center);
                Fill(new Rect(x - 1, y, 3, 15), Ink);
                GUI.matrix = before;
            }
            Fill(new Rect(x - 3, y - 7, 6, 14), Ink);
        }
    }
}
