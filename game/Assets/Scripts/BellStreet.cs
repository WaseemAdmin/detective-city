using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace DetectiveCity
{
    public sealed class BellStreet : MonoBehaviour
    {
        public GameObject Lead;
        public GameObject Horse;
        public Material HorseCoat;
        public AnimationClip HorseIdle;
        public AnimationClip Walk, Run;
        public Material[] Wardrobe;
        public Texture2D[] Scans;
        public Texture2D Dawn;
        public MeshFilter Cornice;
        public Transform StaticRoot;
        public Material TerraceIron;
        [SerializeField] Light daylight;
        public bool UseInstancing = true;
        public int InstanceCount => railings?.Count ?? 0;
        public int InstanceBatches => railings?.Batches ?? 0;
        public StreetWalker Walker { get; private set; }
        public Camera View { get; private set; }
        readonly List<Object> generated = new();
        StreetGait gait;
        PreviousLighting previousLighting;
        BellWeather weather;
        BellArchitectureInstances railings;

        public void Own(Object asset) => generated.Add(asset);

        void Awake() => Create();

        public Transform BuildStatic()
        {
            if (StaticRoot) return StaticRoot;
            TerraceIron = BellArchitectureInstances.CreateIron();
            Own(TerraceIron);
            StaticRoot = new GameObject("Clockmaker Street - built fabric").transform;
            StaticRoot.SetParent(transform, false);
            var geometry = new BellGeometry(StaticRoot, generated);
            var block = new BellBlock(geometry, Scans, generated);
            block.Build(StaticRoot);
            block.TerraceGable(StaticRoot, Cornice);
            Cornice = null; // The finished scene only needs the trim mesh, not the whole kit.
            geometry.Finish();
            daylight = BellWeatherLights.Build(StaticRoot);
            LightStreet(freshBuild: true);
            return StaticRoot;
        }

        public void Create()
        {
            if (Walker) return;
            if (!StaticRoot) BuildStatic();
            else if (previousLighting == null) LightStreet(freshBuild: false);
            Physics.SyncTransforms();
            Spawn();
            BellCarriage.Build(this);
            BellResidents.Build(this);
            railings = new BellArchitectureInstances(this);
            weather = new BellWeather(this);
            Physics.SyncTransforms();
        }

        void LightStreet(bool freshBuild)
        {
            // RenderSettings addresses the active scene, even for an additively loaded root.
            if (gameObject.scene != SceneManager.GetActiveScene()) return;
            previousLighting ??= new PreviousLighting();
            // A new scene can already have a default sky and select our directional light.
            // Create the panorama before baking and reuse the persisted material on reload.
            if (freshBuild || !RenderSettings.skybox)
                RenderSettings.skybox = DawnSky();
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color32(178, 193, 228, 255);
            RenderSettings.ambientEquatorColor = new Color32(132, 142, 166, 255);
            RenderSettings.ambientGroundColor = new Color32(92, 83, 79, 255);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 9;
            RenderSettings.fogEndDistance = 101;
            RenderSettings.fogColor = new Color32(174, 185, 207, 255);
            RenderSettings.sun = daylight;
        }

        Material DawnSky()
        {
            // Tile soft cloud bands around the horizon without importing a sky texture.
            const int width = 512, height = 256;
            var sky = new Material(Shader.Find("Skybox/Panoramic")) { name = "Edinburgh dawn" };
            generated.Add(sky);
            if (Dawn)
            {
                sky.SetTexture("_MainTex", Dawn);
                sky.SetFloat("_Exposure", .82f);
                return sky;
            }
            var panorama = new Texture2D(width, height, TextureFormat.RGB24, false);
            generated.Add(panorama);
            var pixels = new Color32[width * height];
            for (int y = 0; y < height; y++)
            {
                float elevation = ((y + .5f) / height - .5f) * 180;
                float blend = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(7, 29, elevation));
                var gradient = Color.Lerp(new Color32(245, 205, 181, 255),
                    new Color32(132, 151, 185, 255), blend);
                for (int x = 0; x < width; x++)
                {
                    float a = x * 2 * Mathf.PI / width;
                    float u = 17 + 7 * Mathf.Cos(a), v = 13 + 7 * Mathf.Sin(a);
                    float band = Mathf.PerlinNoise(u, v + elevation * .21f);
                    float detail = Mathf.PerlinNoise(3 * u, 3 * v + elevation * .63f);
                    float cloud = Mathf.SmoothStep(0, .68f, band + detail * .36f - .18f);
                    pixels[y * width + x] = Color.Lerp(gradient, new Color32(164, 172, 190, 255), cloud);
                }
            }
            panorama.SetPixels32(pixels);
            panorama.Apply(false, true);
            sky.SetTexture("_MainTex", panorama);
            return sky;
        }

        void Spawn()
        {
            var player = new GameObject("Detective");
            player.transform.SetParent(transform, false);
            player.layer = Physics.IgnoreRaycastLayer;
            player.transform.localPosition = new Vector3(.35f, .025f, -3);
            var body = player.AddComponent<CharacterController>();
            body.height = 1.78f;
            body.radius = .29f;
            body.center = Vector3.up * .89f;
            body.skinWidth = .022f;
            body.stepOffset = .24f;
            body.minMoveDistance = 0;
            var facing = new GameObject("Facing").transform;
            facing.SetParent(player.transform, false);
            var model = Instantiate(Lead, facing, false);
            model.transform.localPosition = Vector3.down * .005f;
            gait = player.AddComponent<StreetGait>();
            gait.Bind(model, Walk, Run, id => System.Array.Find(Wardrobe, m => m.name == id));
            BellTailor.Dress(this, model);

            View = new GameObject("Clockmaker Street camera").AddComponent<Camera>();
            View.transform.SetParent(transform, false);
            View.tag = "MainCamera";
            View.clearFlags = CameraClearFlags.Skybox;
            View.backgroundColor = RenderSettings.fogColor;
            View.fieldOfView = 52;
            View.farClipPlane = 95;
            var data = View.GetUniversalAdditionalCameraData();
            data.SetRenderer(1);
            data.renderPostProcessing = true;
            data.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            data.antialiasingQuality = AntialiasingQuality.Medium;
            Physics.SyncTransforms();
            Walker = player.AddComponent<StreetWalker>();
            Walker.Initialize(facing, View);
            Walker.Step(Vector2.zero, 2, -6, false, 0);
        }

        // Edit-mode captures have no player loop to advance the gait.
        public void Drive(Vector2 direction, float yaw, float dt)
        {
            Walker.Step(direction, yaw, 0, false, dt);
            if (!Application.isPlaying) gait.SampleTravel(dt);
            SampleWorld(dt);
        }

        void Update()
        {
            if (Walker && !Walker.AutoDrive) SampleWorld(Time.deltaTime);
        }

        public void SampleWorld(float dt)
        {
            BellCarriage.Sample(this, dt);
            BellResidents.Sample(this, dt);
            weather?.Sample(dt);
        }

        void LateUpdate() => railings?.Submit();

        void OnGUI()
        {
            if (!Walker || Walker.AutoDrive) return;
            var p = Walker.transform.position;
            string label = p.x < -4 && Mathf.Abs(p.z - 18) < 4 ? "C    Old Town Alleys   /   Study boundary" :
                p.x > 4 && Mathf.Abs(p.z - 34) < 4 ? "B    Castle Market   /   Study boundary" :
                p.x > 2.5f && Mathf.Abs(p.z - 2) < 4 ? "The clockmaker's shop" : null;
            if (label != null) GUI.Box(new Rect((Screen.width - 340) / 2, 18, 340, 30), label);
            if (Time.timeSinceLevelLoad < 9 || Input.GetKey(KeyCode.H))
                GUI.Box(new Rect((Screen.width - 540) / 2, Screen.height - 46, 540, 30),
                    "Clockmaker Street    |    WASD walk    Shift jog    Click to look    Esc release    H help");
        }

        void OnDestroy()
        {
            previousLighting?.Restore();
            foreach (var asset in generated)
            {
#if UNITY_EDITOR
                if (UnityEditor.EditorUtility.IsPersistent(asset)) continue;
#endif
                if (Application.isPlaying) Destroy(asset);
                else DestroyImmediate(asset);
            }
        }

        sealed class PreviousLighting
        {
            readonly Scene scene = SceneManager.GetActiveScene();
            readonly Material skybox = RenderSettings.skybox;
            readonly Light sun = RenderSettings.sun;
            readonly AmbientMode ambientMode = RenderSettings.ambientMode;
            readonly Color sky = RenderSettings.ambientSkyColor;
            readonly Color equator = RenderSettings.ambientEquatorColor;
            readonly Color ground = RenderSettings.ambientGroundColor;
            readonly bool fog = RenderSettings.fog;
            readonly FogMode fogMode = RenderSettings.fogMode;
            readonly float start = RenderSettings.fogStartDistance;
            readonly float end = RenderSettings.fogEndDistance;
            readonly Color fogColor = RenderSettings.fogColor;

            public void Restore()
            {
                if (!scene.IsValid() || !scene.isLoaded || scene != SceneManager.GetActiveScene()) return;
                RenderSettings.skybox = skybox;
                RenderSettings.sun = sun;
                RenderSettings.ambientMode = ambientMode;
                RenderSettings.ambientSkyColor = sky;
                RenderSettings.ambientEquatorColor = equator;
                RenderSettings.ambientGroundColor = ground;
                RenderSettings.fogMode = fogMode;
                RenderSettings.fogStartDistance = start;
                RenderSettings.fogEndDistance = end;
                RenderSettings.fogColor = fogColor;
                RenderSettings.fog = fog;
            }
        }
    }
}
