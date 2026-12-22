using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    public sealed class StreetScene : MonoBehaviour
    {
        public GameObject[] Models;
        public GameObject Facade;
        public GameObject Lead;
        public AnimationClip Walk, Run;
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
            PeriodFinishes();
            LightStreet();
            new StreetDistrict(this).Build();
            gameObject.AddComponent<StreetBatches>().Combine(transform);
            var reflection = new GameObject("Shop reflections").AddComponent<ReflectionProbe>();
            reflection.transform.position = new Vector3(-1, 2, 3);
            reflection.size = new Vector3(48, 22, 62);
            reflection.mode = ReflectionProbeMode.Realtime;
            reflection.refreshMode = ReflectionProbeRefreshMode.OnAwake;
            reflection.resolution = 256;
            Spawn();
        }

        readonly List<Object> generated = new();

        internal void Own(Object asset) => generated.Add(asset);

        void OnDestroy()
        {
            foreach (var asset in generated) Destroy(asset);
        }

        void PeriodFinishes()
        {
            Paint("OchrePlaster", new Color32(192, 143, 98, 255), .15f);
            Paint("Claret", new Color32(119, 32, 23, 255), .66f, .18f);
            Paint("Enamel", new Color32(29, 31, 32, 255), .69f, .2f);
            Paint("Tyre", new Color32(36, 33, 32, 255), .15f);
            Paint("Nickel", new Color32(202, 199, 184, 255), .73f, .7f);
            Paint("Ochre", new Color32(179, 117, 52, 255), .56f);
            Paint("GalleryGreen", new Color32(40, 86, 75, 255), .35f);
            Paint("GalleryRed", new Color32(116, 43, 27, 255), .32f);
        }

        void Paint(string key, Color tint, float gloss, float metal = 0)
        {
            var material = new Material(Finish("Iron")) { name = key };
            material.SetColor("_BaseColor", tint);
            material.SetFloat("_Smoothness", gloss);
            material.SetFloat("_Metallic", metal);
            Own(material);
            finishes.Add(key, material);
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
                    "Click once   •   Mouse to look     Esc   Release     WASD   Walk     Shift   Jog     H   Help");
        }

        void LightStreet()
        {
            RenderSettings.skybox = Sky;
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color32(186, 199, 218, 255);
            RenderSettings.ambientEquatorColor = new Color32(148, 144, 149, 255);
            RenderSettings.ambientGroundColor = new Color32(117, 98, 82, 255);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 18;
            RenderSettings.fogEndDistance = 145;
            RenderSettings.fogColor = new Color(.92f, .79f, .68f);
            var sun = new GameObject("Late afternoon").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.LookRotation(new Vector3(-.19f, -.56f, -1f));
            sun.useColorTemperature = false;
            sun.color = new Color32(255, 207, 159, 255);
            sun.intensity = 1.12f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .82f;
            sun.shadowBias = .23f;
            sun.shadowNormalBias = .18f;
            RenderSettings.sun = sun;
        }

        void Spawn()
        {
            var player = new GameObject("Detective");
            player.transform.position = new Vector3(.38f, .022f, -9);
            var controller = player.AddComponent<CharacterController>();
            controller.skinWidth = .022f;
            controller.minMoveDistance = 0;
            controller.height = 1.78f;
            controller.radius = .29f;
            controller.center = Vector3.up * .89f;
            var pivot = new GameObject("Facing").transform;
            pivot.SetParent(player.transform, false);
            player.layer = Physics.IgnoreRaycastLayer;
            var hero = Instantiate(Lead, pivot, false);
            hero.transform.localPosition = Vector3.down * .005f;
            player.AddComponent<StreetGait>().Bind(hero, Walk, Run, this);
            View = new GameObject("Over shoulder").AddComponent<Camera>();
            View.fieldOfView = 56;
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
