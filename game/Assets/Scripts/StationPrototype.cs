using UnityEngine;

namespace DetectiveCity
{
    public sealed class StationPrototype : MonoBehaviour
    {
        [SerializeField] private Material blockoutMaterial;

        private StationLayout station;
        private StationPanelView view;
        private StationDialogue dialogue;
        private StationPanel panel;
        private bool clueFound;

        public void SetBlockoutMaterial(Material material)
        {
            blockoutMaterial = material;
        }

        private void Awake()
        {
            station = new StationLayout(transform, blockoutMaterial);
            view = new StationPanelView();
            dialogue = new StationDialogue(this);
            Debug.Log("Detective City station ready.");
        }

        private void Update()
        {
            if (panel != StationPanel.None)
            {
                if (Input.GetKeyDown(KeyCode.Escape))
                    ClosePanel();
                return;
            }

            BlockoutScene.MoveDetective(station.Player);
            if (Input.GetKeyDown(KeyCode.E))
                Interact();
        }

        private void OnDisable()
        {
            ClosePanel();
        }

        private void OnGUI()
        {
            StationPanel nearby = panel == StationPanel.None ? NearbyInteraction() : StationPanel.None;
            StationPanelAction action = view.Draw(panel, nearby, clueFound, dialogue);
            if (action == StationPanelAction.Interact)
                Interact();
            if (action == StationPanelAction.Close)
                ClosePanel();
        }

        private StationPanel NearbyInteraction()
        {
            if (Near(station.SpillTag))
                return StationPanel.Clue;
            return Near(station.Caretaker) ? StationPanel.Dialogue : StationPanel.None;
        }

        private bool Near(Transform target)
        {
            Vector3 distance = target.position - station.Player.transform.position;
            distance.y = 0;
            return distance.sqrMagnitude <= 1.7f * 1.7f;
        }

        private void Interact()
        {
            if (panel != StationPanel.None)
                return;

            panel = NearbyInteraction();
            if (panel == StationPanel.Clue)
                clueFound = true;
            if (panel == StationPanel.Dialogue)
                view.FocusNewQuestion();
        }

        private void ClosePanel()
        {
            panel = StationPanel.None;
            dialogue?.Reset();
        }
    }
}
