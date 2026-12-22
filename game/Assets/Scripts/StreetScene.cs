using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    public sealed class StreetScene : MonoBehaviour
    {
        public GameObject[] Models;
        public GameObject Facade;
        public Material[] Surfaces;
        public Material Sky;
        public Camera View { get; private set; }
        public StreetWalker Walker { get; private set; }
        readonly Dictionary<string, Material> finishes = new();
        readonly Dictionary<string, GameObject> templates = new();

        void Awake()
        {
            Create();
            StreetBenchmark.Attach(this);
        }

        public void Create()
        {
            if (Walker) return;
            foreach (Material m in Surfaces) finishes.Add(m.name, m);
            foreach (GameObject model in Models) templates.Add(model.name, model);
            LightStreet();
            new StreetDistrict(this).Build();
            var reflection = new GameObject("Shop reflections").AddComponent<ReflectionProbe>();
            reflection.transform.position = new Vector3(-1, 2, 3);
            reflection.size = new Vector3(48, 22, 62);
            reflection.mode = ReflectionProbeMode.Realtime;
            reflection.refreshMode = ReflectionProbeRefreshMode.OnAwake;
            reflection.resolution = 256;
            Spawn();
        }

        float seconds, fps;
        int frames;

        void Update()
        {
            if (Walker.AutoDrive) return;
            seconds += Time.unscaledDeltaTime;
            frames++;
            if (seconds < 1) return;
            fps = frames / seconds;
            frames = 0;
            seconds = 0;
        }

        void OnGUI()
        {
            if (!Walker || Walker.AutoDrive) return;
            if (Input.GetKey(KeyCode.H))
                GUI.Box(new Rect(10, 10, 204, 30), $"{Screen.width} x {Screen.height}    {fps:0} FPS");
            if (Time.timeSinceLevelLoad < 12 || Input.GetKey(KeyCode.H))
                GUI.Box(new Rect((Screen.width - 590) / 2f, Screen.height - 44, 590, 30),
                    "WASD   Walk      Shift   Jog      Drag or arrows   Look      Walk under the awning to enter      H   Help");
        }

        void LightStreet()
        {
            RenderSettings.skybox = Sky;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(.76f, .78f, .84f);
            RenderSettings.ambientEquatorColor = new Color(.55f, .56f, .62f);
            RenderSettings.ambientGroundColor = new Color(.42f, .37f, .33f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 12;
            RenderSettings.fogEndDistance = 117;
            RenderSettings.fogColor = new Color(.92f, .79f, .68f);
            var sun = new GameObject("Late afternoon").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = new Color(1, .79f, .56f);
            sun.intensity = 1.32f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .78f;
            sun.transform.rotation = Quaternion.Euler(36, 137, 0);
            RenderSettings.sun = sun;
        }

        void Spawn()
        {
            var player = new GameObject("Detective");
            player.transform.position = new Vector3(.38f, .005f, -9);
            var controller = player.AddComponent<CharacterController>();
            controller.skinWidth = .022f;
            controller.minMoveDistance = 0;
            controller.height = 1.78f;
            controller.radius = .29f;
            controller.center = Vector3.up * .89f;
            var pivot = new GameObject("Facing").transform;
            pivot.SetParent(player.transform, false);
            var hero = Prop("Detective", player.transform.position, 1.82f, 0);
            hero.SetParent(pivot, true);
            hero.localPosition += Vector3.down * .018f;
            var gait = player.AddComponent<StreetGait>();
            gait.Bind(hero, pivot);
            StreetSatchel.Fit(pivot.Find("Pelvis"), Finish("Leather"), Finish("Brass"));
            View = new GameObject("Over shoulder").AddComponent<Camera>();
            View.fieldOfView = 54;
            View.farClipPlane = 180;
            View.clearFlags = CameraClearFlags.Skybox;
            View.tag = "MainCamera";
            Physics.SyncTransforms();
            Walker = player.AddComponent<StreetWalker>();
            Walker.Initialize(pivot, View);
            Debug.Log($"STREET ready on {SystemInfo.graphicsDeviceName} at {Screen.width}x{Screen.height}");
        }

        internal Material Finish(string key) => finishes[key];

        internal Transform Prop(string key, Vector3 ground, float height, float angle)
        {
            Transform t = Instantiate(templates[key], transform).transform;
            t.rotation = Quaternion.Euler(0, angle, 0) * t.rotation;
            var surface = t.GetComponentInChildren<MeshRenderer>();
            surface.sharedMaterial = Finish(key);
            t.localScale *= height / surface.bounds.size.y;
            Bounds b = surface.bounds;
            t.position += ground - new Vector3(b.center.x, b.min.y, b.center.z);
            return t;
        }

        internal Transform Box(string finish, Vector3 at, Vector3 size, bool solid = false, float tile = 0)
        {
            var part = GameObject.CreatePrimitive(PrimitiveType.Cube);
            part.transform.SetParent(transform, false);
            part.name = finish;
            part.transform.position = at;
            part.transform.localScale = size;
            var renderer = part.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = Finish(finish);
            if (tile > 0)
            {
                var props = new MaterialPropertyBlock();
                props.SetVector("_BaseMap_ST", new Vector4((size.y < .25f ? size.x : Mathf.Max(size.x, size.z)) / tile,
                    (size.y < .25f ? size.z : size.y) / tile, 0, 0));
                renderer.SetPropertyBlock(props);
            }
            part.GetComponent<BoxCollider>().enabled = solid;
            return part.transform;
        }

        internal void Barrier(Vector3 center, Vector3 size)
        {
            var block = gameObject.AddComponent<BoxCollider>();
            block.center = center;
            block.size = size;
        }
    }
}
