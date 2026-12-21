using UnityEngine;

namespace DetectiveCity
{
    internal enum StationPanel
    {
        None,
        Clue,
        Dialogue
    }

    internal enum StationPanelAction
    {
        None,
        Interact,
        Close
    }

    internal sealed class StationPanelView
    {
        private const string QuestionControl = "Caretaker question";
        private const string ClueText = "Spill 07  /  19:04\nActive drip over the pocket-watch display.";

        private GUIStyle title;
        private GUIStyle body;
        private bool focusQuestion;
        private string question = "";

        public void FocusNewQuestion()
        {
            question = "";
            focusQuestion = true;
        }

        public StationPanelAction Draw(StationPanel panel, StationPanel nearby, bool clueFound, StationDialogue dialogue)
        {
            title ??= new GUIStyle(GUI.skin.label) { fontSize = 24, fontStyle = FontStyle.Bold };
            body ??= new GUIStyle(GUI.skin.label) { fontSize = 16, wordWrap = true };

            float scale = Mathf.Min(Screen.width / 960f, Screen.height / 600f);
            Matrix4x4 previousMatrix = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));

            try
            {
                float width = Screen.width / scale;
                float height = Screen.height / scale;
                DrawHud(clueFound);
                return panel == StationPanel.None
                    ? DrawInteraction(nearby, width, height)
                    : DrawPanel(panel, dialogue, width, height);
            }
            finally
            {
                GUI.matrix = previousMatrix;
            }
        }

        private void DrawHud(bool clueFound)
        {
            GUI.Box(new Rect(20, 20, 320, 100), GUIContent.none);
            GUI.Label(new Rect(36, 28, 290, 36), "Detective City", title);
            string objective = clueFound ? "Spill 07 recorded. Follow the passage." : "Station exhibit · Find and inspect the spill tag.";
            GUI.Label(new Rect(36, 66, 290, 45), objective, body);
        }

        private static StationPanelAction DrawInteraction(StationPanel nearby, float width, float height)
        {
            GUI.Box(new Rect(20, height - 59, 380, 38), "WASD / arrows to move · E to interact");
            if (nearby == StationPanel.None)
                return StationPanelAction.None;

            string label = nearby == StationPanel.Clue ? "Inspect spill tag" : "Talk to the caretaker";
            return GUI.Button(new Rect(width - 240, height - 59, 220, 38), label)
                ? StationPanelAction.Interact
                : StationPanelAction.None;
        }

        private StationPanelAction DrawPanel(StationPanel panel, StationDialogue dialogue, float width, float height)
        {
            float left = (width - 500) / 2;
            float top = (height - 230) / 2;
            GUI.Box(new Rect(left, top, 500, 230), GUIContent.none);
            GUI.Label(new Rect(left + 20, top + 14, 330, 36), panel == StationPanel.Clue ? "Spill tag" : "Station caretaker", title);
            if (GUI.Button(new Rect(left + 408, top + 15, 72, 30), "Close"))
                return StationPanelAction.Close;

            if (panel == StationPanel.Clue)
                GUI.Label(new Rect(left + 20, top + 74, 450, 100), ClueText, body);
            else
                DrawDialogue(dialogue, left, top);

            return StationPanelAction.None;
        }

        private void DrawDialogue(StationDialogue dialogue, float left, float top)
        {
            string message = dialogue.Reply.Length == 0 ? "Ask about the pocket watch or the exhibit leak." : dialogue.Reply;
            if (dialogue.IsWaiting)
                message = "Waiting for the caretaker…";
            GUI.Label(new Rect(left + 20, top + 64, 460, 92), message, body);

            Event current = Event.current;
            bool submit = current.type == EventType.KeyDown
                && (current.keyCode == KeyCode.Return || current.keyCode == KeyCode.KeypadEnter)
                && GUI.GetNameOfFocusedControl() == QuestionControl;
            if (submit)
                current.Use();

            GUI.SetNextControlName(QuestionControl);
            question = GUI.TextField(new Rect(left + 20, top + 175, 365, 32), question, 240);
            if (focusQuestion && current.type == EventType.Repaint)
            {
                GUI.FocusControl(QuestionControl);
                focusQuestion = false;
            }

            bool ask = GUI.Button(new Rect(left + 395, top + 175, 85, 32), "Ask");
            if ((ask || submit) && dialogue.TryAsk(question))
                FocusNewQuestion();
        }
    }
}
