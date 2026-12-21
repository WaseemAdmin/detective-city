using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StationLayout
    {
        private readonly BlockoutScene world;

        public CharacterController Player { get; private set; }
        public Transform SpillTag { get; private set; }
        public Transform Caretaker { get; private set; }

        public StationLayout(Transform root, Material material)
        {
            world = new BlockoutScene(root, material);
            BuildEnvironment();
            Player = world.CreateDetective(new Vector3(0, 0.03f, -1.7f));
            BlockoutScene.SetUpView(new Vector3(0, 14.5f, -8), new Vector3(0, 0, 2.85f), 7.3f);
        }

        private void BuildEnvironment()
        {
            Color floor = new Color(0.38f, 0.43f, 0.46f);
            Color wall = new Color(0.20f, 0.34f, 0.38f);
            Color desk = new Color(0.40f, 0.26f, 0.17f);
            Block("Exhibition floor", new Vector3(0, -0.1f, 0), new Vector3(8, 0.2f, 6), floor);
            Block("Passage floor", new Vector3(0, -0.1f, 6), new Vector3(3.2f, 0.2f, 6), floor);
            Block("West room wall", new Vector3(-4, 0.5f, 0), new Vector3(0.2f, 1, 6), wall);
            Block("East room wall", new Vector3(4, 0.5f, 0), new Vector3(0.2f, 1, 6), wall);
            Block("South room wall", new Vector3(0, 0.5f, -3), new Vector3(8, 1, 0.2f), wall);
            Block("Northwest room wall", new Vector3(-2.8f, 0.5f, 3), new Vector3(2.4f, 1, 0.2f), wall);
            Block("Northeast room wall", new Vector3(2.8f, 0.5f, 3), new Vector3(2.4f, 1, 0.2f), wall);
            Block("West passage wall", new Vector3(-1.6f, 0.5f, 6), new Vector3(0.2f, 1, 6), wall);
            Block("East passage wall", new Vector3(1.6f, 0.5f, 6), new Vector3(0.2f, 1, 6), wall);
            Block("Passage end wall", new Vector3(0, 0.5f, 9), new Vector3(3.2f, 1, 0.2f), wall);
            Block("Exhibit pedestal", new Vector3(2.4f, 0.4f, 0.1f), new Vector3(1.1f, 0.8f, 0.9f), desk);
            SpillTag = Block("Spill 07", new Vector3(2.4f, 0.84f, 0.1f), new Vector3(0.49f, 0.06f, 0.34f), new Color(1, 0.76f, 0.18f)).transform;
            Caretaker = Block("Caretaker", new Vector3(0, 0.7f, 7.55f), new Vector3(0.64f, 1.4f, 0.64f), new Color(0.86f, 0.49f, 0.24f)).transform;

        }

        private GameObject Block(string label, Vector3 position, Vector3 size, Color color) =>
            world.Block(label, position, size, color);
    }
}
