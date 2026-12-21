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

            MovePlayer();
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

        private void MovePlayer()
        {
            float horizontal = Direction(KeyCode.D, KeyCode.RightArrow, KeyCode.A, KeyCode.LeftArrow);
            float vertical = Direction(KeyCode.W, KeyCode.UpArrow, KeyCode.S, KeyCode.DownArrow);
            Vector3 move = Vector3.ClampMagnitude(new Vector3(horizontal, 0, vertical), 1f);
            station.Player.SimpleMove(move * 3f);
        }

        private static float Direction(KeyCode forward, KeyCode alternateForward, KeyCode back, KeyCode alternateBack)
        {
            float positive = Input.GetKey(forward) || Input.GetKey(alternateForward) ? 1f : 0f;
            float negative = Input.GetKey(back) || Input.GetKey(alternateBack) ? 1f : 0f;
            return positive - negative;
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
