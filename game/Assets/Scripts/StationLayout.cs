using System;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StationLayout
    {
        private readonly Transform root;
        private readonly Material material;

        public CharacterController Player { get; private set; }
        public Transform SpillTag { get; private set; }
        public Transform Caretaker { get; private set; }

        public StationLayout(Transform root, Material material)
        {
            this.root = root;
            this.material = material;
            BuildEnvironment();
            CreatePlayer();
            SetUpView();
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

        private void CreatePlayer()
        {
            GameObject character = new GameObject("Detective");
            character.transform.SetPositionAndRotation(new Vector3(0, 0.03f, -1.7f), Quaternion.identity);
            Player = character.AddComponent<CharacterController>();
            Player.height = 1.5f;
            Player.radius = 0.29f;
            Player.center = new Vector3(0, 0.75f, 0);
            GameObject marker = Block("Detective marker", character.transform.position + new Vector3(0, 0.7f, 0),
                new Vector3(0.51f, 1.4f, 0.51f), new Color(0.28f, 0.72f, 0.88f));
            marker.GetComponent<BoxCollider>().enabled = false;
            marker.transform.SetParent(character.transform);

        }

        private static void SetUpView()
        {
            var camera = new GameObject("Station camera").AddComponent<Camera>();
            camera.transform.position = new Vector3(0, 14.5f, -8);
            camera.transform.LookAt(new Vector3(0, 0, 2.85f));
            camera.orthographic = true;
            camera.orthographicSize = 7.3f;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.08f, 0.13f, 0.17f);

            var light = new GameObject("Station light").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.3f;
            light.transform.rotation = Quaternion.Euler(45, -35, 0);
        }

        private GameObject Block(string label, Vector3 position, Vector3 size, Color color)
        {
            GameObject block = GameObject.CreatePrimitive(PrimitiveType.Cube);
            block.name = label;
            block.transform.SetParent(root);
            block.transform.position = position;
            block.transform.localScale = size;
            if (block.GetComponent<MeshFilter>().sharedMesh == null)
                throw new InvalidOperationException("Unity's cube mesh is unavailable in this build.");

            MeshRenderer surface = block.GetComponent<MeshRenderer>();
            surface.sharedMaterial = material;
            var tint = new MaterialPropertyBlock();
            tint.SetColor("_BaseColor", color);
            surface.SetPropertyBlock(tint);
            return block;
        }
    }
}
