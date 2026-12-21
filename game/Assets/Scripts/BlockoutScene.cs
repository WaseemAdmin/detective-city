using System;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BlockoutScene
    {
        private readonly Transform root;
        private readonly Material material;

        public BlockoutScene(Transform root, Material material)
        {
            this.root = root;
            this.material = material;
        }

        public GameObject Block(string name, Vector3 position, Vector3 size, Color color)
        {
            GameObject block = GameObject.CreatePrimitive(PrimitiveType.Cube);
            block.name = name;
            block.transform.SetParent(root);
            block.transform.position = position;
            block.transform.localScale = size;
            if (block.GetComponent<MeshFilter>().sharedMesh == null)
                throw new InvalidOperationException("Unity's cube mesh is unavailable in this build.");

            var tint = new MaterialPropertyBlock();
            tint.SetColor("_BaseColor", color);
            MeshRenderer surface = block.GetComponent<MeshRenderer>();
            surface.sharedMaterial = material;
            surface.SetPropertyBlock(tint);
            return block;
        }

        public CharacterController CreateDetective(Vector3 spawn)
        {
            var character = new GameObject("Detective");
            character.transform.position = spawn;
            var player = character.AddComponent<CharacterController>();
            player.height = 1.5f;
            player.radius = 0.29f;
            player.center = new Vector3(0, 0.75f, 0);
            GameObject marker = Block("Detective marker", spawn + new Vector3(0, 0.7f, 0),
                new Vector3(0.51f, 1.4f, 0.51f), new Color(0.28f, 0.72f, 0.88f));
            marker.GetComponent<BoxCollider>().enabled = false;
            marker.transform.SetParent(character.transform);
            return player;
        }

        public static Camera SetUpView(Vector3 position, Vector3 target, float size)
        {
            var camera = new GameObject("Station camera").AddComponent<Camera>();
            camera.transform.position = position;
            camera.transform.LookAt(target);
            camera.orthographic = true;
            camera.orthographicSize = size;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.08f, 0.13f, 0.17f);

            var light = new GameObject("Station light").AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = 1.3f;
            light.transform.rotation = Quaternion.Euler(45, -35, 0);
            return camera;
        }

        public static void MoveDetective(CharacterController player)
        {
            float horizontal = Direction(KeyCode.D, KeyCode.RightArrow, KeyCode.A, KeyCode.LeftArrow);
            float vertical = Direction(KeyCode.W, KeyCode.UpArrow, KeyCode.S, KeyCode.DownArrow);
            Vector3 move = Vector3.ClampMagnitude(new Vector3(horizontal, 0, vertical), 1f);
            player.SimpleMove(move * 3f);
        }

        private static float Direction(KeyCode forward, KeyCode alternateForward, KeyCode back, KeyCode alternateBack)
        {
            float positive = Input.GetKey(forward) || Input.GetKey(alternateForward) ? 1f : 0f;
            float negative = Input.GetKey(back) || Input.GetKey(alternateBack) ? 1f : 0f;
            return positive - negative;
        }
    }
}
