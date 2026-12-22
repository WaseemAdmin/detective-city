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
        public Texture2D[] HarbourMaps;

        internal Texture2D Scan(string id)
        {
            var scan = System.Array.Find(HarbourMaps, item => item && item.name == id);
            if (!scan) throw new System.InvalidOperationException("Missing street texture " + id);
            return scan;
        }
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
            CabinFittings = PeriodCabin.CreateMesh();
            Own(CabinFittings);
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

        internal Mesh CabinFittings { get; private set; }

        internal void Own(Object asset) => generated.Add(asset);

        void OnDestroy()
        {
            foreach (var asset in generated) Destroy(asset);
        }

        void PeriodFinishes()
        {
            finishes["OchrePlaster"] = StreetMasonry.Surface(this, "damaged_plaster", 6.8f, new Color(1, .87f, .72f));
            finishes["Quay"] = StreetMasonry.Surface(this, "cobblestone_floor_02", 2.32f, new Color(.91f, .9f, .87f));
            finishes["Cobbles"] = StreetMasonry.Surface(this, "stone_floor", 2.75f, new Color(.82f, .83f, .85f), true);
            finishes["Masonry"] = StreetMasonry.Surface(this, "old_stone_wall_02", 3.45f, new Color(.96f, .88f, .78f));
            Paint("Upholstery", new Color32(78, 49, 36, 255), .23f);
            Glazing("Windscreen", .44f);
            Glazing("Window", .94f);
            Paint("Claret", new Color32(98, 34, 26, 255), .56f, .14f);
            Paint("Enamel", new Color32(35, 34, 32, 255), .58f, .2f);
            Paint("Tyre", new Color32(36, 33, 32, 255), .15f);
            Paint("Nickel", new Color32(170, 166, 154, 255), .61f, .58f);
            Paint("Ochre", new Color32(179, 117, 52, 255), .56f);
            Paint("GalleryGreen", new Color32(40, 86, 75, 255), .35f);
            Paint("GalleryRed", new Color32(116, 43, 27, 255), .32f);
        }

        void Glazing(string name, float opacity)
        {
            var glass = new Material(Resources.Load<Shader>("HarbourGlass")) { name = name };
            glass.SetTexture("_Panorama", Sky.GetTexture("_MainTex"));
            glass.SetTexture("_Patina", Scan("damaged_plaster_arm_2k"));
            glass.SetFloat("_Opacity", opacity);
            finishes[name] = glass;
            Own(glass);
        }

        void Paint(string key, Color tint, float gloss, float metal = 0)
        {
            bool timber = key.StartsWith("Gallery");
            var material = new Material(Resources.Load<Shader>("HarbourPaint")) { name = key };
            material.SetTexture("_BaseMap", Finish("weathered_brown_planks").GetTexture("_BaseMap"));
            material.SetTexture("_OcclusionMap", Scan("damaged_plaster_arm_2k"));
            material.SetFloat("_Joinery", timber ? 1 : 0);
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
            RenderSettings.ambientSkyColor = new Color32(202, 218, 231, 255);
            RenderSettings.ambientEquatorColor = new Color32(172, 165, 159, 255);
            RenderSettings.ambientGroundColor = new Color32(130, 111, 95, 255);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 18;
            RenderSettings.fogEndDistance = 145;
            RenderSettings.fogColor = new Color(.92f, .79f, .68f);
            var sun = new GameObject("Late afternoon").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.transform.rotation = Quaternion.LookRotation(new Vector3(.22f, -.58f, -1f));
            sun.useColorTemperature = false;
            sun.color = new Color32(255, 207, 159, 255);
            sun.intensity = 1.34f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .74f;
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
            StreetPhotography.Configure(View, this);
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
