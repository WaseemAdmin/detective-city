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
        private bool askedWitness;

        public void SetBlockoutMaterial(Material material) => blockoutMaterial = material;

        private void Awake()
        {
            layout = new NeighborhoodLayout(transform, blockoutMaterial);
            client = new NeighborhoodCaseClient(this);
            view = new NeighborhoodPanelView();
            client.Start(Restart);
            Debug.Log("Detective City neighborhood ready.");
        }

        private void Update()
        {
            if (panel != NeighborhoodPanel.None)
            {
                if (Input.GetKeyDown(KeyCode.Escape))
                    Close();
                return;
            }

            BlockoutScene.MoveDetective(layout.Player);
            if (Input.GetKeyDown(KeyCode.E))
                Interact(layout.Nearby());
            else if (Input.GetKeyDown(KeyCode.N))
                panel = NeighborhoodPanel.Notebook;
        }

        private void OnDisable() => client?.Cancel();

        private void OnGUI()
        {
            InvestigationPoint nearby = panel == NeighborhoodPanel.None ? layout.Nearby() : null;
            var command = view.Draw(panel, layout, nearby, point, client, askedWitness);
            switch (command)
            {
                case NeighborhoodCommand.Interact: Interact(nearby); break;
                case NeighborhoodCommand.Notebook: panel = NeighborhoodPanel.Notebook; break;
                case NeighborhoodCommand.Deduction: panel = NeighborhoodPanel.Deduction; break;
                case NeighborhoodCommand.Close: Close(); break;
                case NeighborhoodCommand.RetryClue: InspectPoint(); break;
                case NeighborhoodCommand.Ask: Ask(point.Topic); break;
                case NeighborhoodCommand.ShowSighting: Ask("show-sighting"); break;
                case NeighborhoodCommand.Submit: client.Act(view.Deduction()); break;
                case NeighborhoodCommand.Start: client.Start(Restart); break;
                case NeighborhoodCommand.Reset: client.Act(new CaseAction { kind = "reset" }, Restart); break;
            }
        }

        private void Interact(InvestigationPoint candidate)
        {
            if (candidate == null || client.State == null || client.IsWaiting)
                return;
            point = candidate;
            if (point.IsWitness)
            {
                askedWitness = false;
                panel = NeighborhoodPanel.Witness;
            }
            else
            {
                panel = NeighborhoodPanel.Inspect;
                InspectPoint();
            }
        }

        private void InspectPoint() => client.Act(new CaseAction { kind = "inspect", subject = point.Id });

        private void Ask(string topic) =>
            client.Act(new CaseAction { kind = "question", subject = point.Id, topic = topic }, () => askedWitness = true);

        private void Close() => panel = NeighborhoodPanel.None;

        private void Restart()
        {
            Close();
            view.ClearDeduction();
            layout.ReturnToExhibit();
        }
    }
}
