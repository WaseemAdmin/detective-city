using UnityEngine;

namespace DetectiveCity
{
    public sealed class NeighborhoodPrototype : MonoBehaviour
    {
        [SerializeField] private Material blockoutMaterial;

        private NeighborhoodLayout layout;
        private NeighborhoodCaseClient client;
        private NeighborhoodPanelView view;
        private NeighborhoodPanel panel;
        private InvestigationPoint point;
        private string feedback;
        private bool muted;
        private string newCard;
        private float noticeUntil;
        private bool starting;
        private int panelRevision;

#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        private static extern void NeighborhoodPaperTap();
#endif

        public void SetBlockoutMaterial(Material material) => blockoutMaterial = material;

        private void Awake()
        {
            layout = new NeighborhoodLayout(transform, blockoutMaterial);
            client = new NeighborhoodCaseClient(this);
            view = new NeighborhoodPanelView();
            StartCase();
        }

        private void StartCase()
        {
            starting = true;
            feedback = null;
            client.Start(() =>
            {
                starting = false;
                newCard = null;
                view.Reset();
                layout.ReturnToExhibit();
                Close();
            });
        }

        private void Update()
        {
            if (!client.IsWaiting)
                starting = false;
            if (panel != NeighborhoodPanel.None)
            {
                if (Input.GetKeyDown(KeyCode.Escape))
                    Close();
                return;
            }
            if (client.State == null || starting)
                return;

            layout.UpdateRoutines(Time.deltaTime);
            BlockoutScene.MoveDetective(layout.Player);
            if (Input.GetKeyDown(KeyCode.E))
                Interact(layout.Nearby());
            else if (Input.GetKeyDown(KeyCode.N))
                Open(NeighborhoodPanel.Notebook);
        }

        private void OnDisable() => client?.Cancel();

        private void OnGUI()
        {
            InvestigationPoint nearby = panel == NeighborhoodPanel.None ? layout.Nearby() : null;
            string notice = Time.unscaledTime < noticeUntil ? newCard : null;
            var command = view.Draw(panel, layout, nearby, point, client, feedback, notice, muted);
            switch (command)
            {
                case NeighborhoodCommand.Interact: Interact(nearby); break;
                case NeighborhoodCommand.Notebook: Open(NeighborhoodPanel.Notebook); break;
                case NeighborhoodCommand.Deduction: Open(NeighborhoodPanel.Deduction); break;
                case NeighborhoodCommand.Close: Close(); break;
                case NeighborhoodCommand.RetryClue: InspectPoint(); break;
                case NeighborhoodCommand.Ask: Ask(point.Topic); break;
                case NeighborhoodCommand.ShowSighting: Ask("show-sighting"); break;
                case NeighborhoodCommand.Submit: Send(view.Deduction()); break;
                case NeighborhoodCommand.Start: StartCase(); break;
                case NeighborhoodCommand.Mute: muted = !muted; break;
            }
        }

        private void Open(NeighborhoodPanel next)
        {
            panelRevision++;
            panel = next;
            feedback = null;
        }

        private void Interact(InvestigationPoint candidate)
        {
            if (candidate == null || client.State == null || client.IsWaiting)
                return;
            point = candidate;
            Open(point.IsWitness ? NeighborhoodPanel.Witness : NeighborhoodPanel.Inspect);
            if (!point.IsWitness && point.Id != "spill")
                InspectPoint();
        }

        private void InspectPoint() => Send(new CaseAction { kind = "inspect", subject = point.Id });

        private void Ask(string topic) =>
            Send(new CaseAction { kind = "question", subject = point.Id, topic = topic });

        private void Send(CaseAction action)
        {
            int before = client.State.notebook.Length;
            int origin = panelRevision;
            bool conversation = panel == NeighborhoodPanel.Witness;
            client.Act(action, () =>
            {
                if (panelRevision == origin)
                    feedback = client.State.message;
                NotebookCard[] cards = client.State.notebook;
                if (cards.Length <= before)
                    return;

                newCard = cards[cards.Length - 1].title;
                noticeUntil = Time.unscaledTime + 3f;
#if UNITY_WEBGL && !UNITY_EDITOR
                if (!muted && !conversation)
                    NeighborhoodPaperTap();
#endif
            });
        }

        private void Close()
        {
            if (starting)
                return;
            // Let committed actions refresh the case, but retire this panel's presentation.
            point = null;
            Open(NeighborhoodPanel.None);
        }
    }
}
