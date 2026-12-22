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
        public MeshFilter[] Facade;
        public Texture2D[] FacadeMaps;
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

        // Keep longitudinal distances in survey coordinates so both closes stay at their old Z.
        public static float Offset(float z) =>
            3.85f * Mathf.SmoothStep(0, 1, (z - 10) / 17) - 1.65f * Mathf.SmoothStep(0, 1, (z - 27) / 19);

        public static float Height(float z) =>
            .075f * Mathf.Clamp(z - 6, 0, 4) + .11f * Mathf.Clamp(z - 10, 0, 8)
            + .043f * Mathf.Clamp(z - 18, 0, 8) + .102f * Mathf.Clamp(z - 26, 0, 8)
            + .045f * Mathf.Clamp(z - 34, 0, 8) + .075f * Mathf.Clamp(z - 42, 0, 4);

        public static Vector3 Map(Vector3 p) =>
            new(p.x + Offset(p.z), p.y + Height(p.z) - .075f * Mathf.Max(0, p.z - 6), p.z);

        void Awake() => Create();

        public Transform BuildStatic()
        {
            if (StaticRoot) return StaticRoot;
            TerraceIron = BellArchitectureInstances.CreateIron();
            Own(TerraceIron);
            StaticRoot = new GameObject("Clockmaker Street - built fabric").transform;
            StaticRoot.SetParent(transform, false);
            var geometry = new BellGeometry(StaticRoot, generated, true);
            var block = new BellBlock(geometry, Scans, generated);
            block.Build(StaticRoot, Facade, FacadeMaps, generated);
            Facade = null; // The saved scene retains only the selected mesh assets.
            FacadeMaps = null;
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
            BellWeatherLights.ApplyAtmosphere(this, freshBuild || !RenderSettings.skybox);
            RenderSettings.sun = daylight;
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
        public void Drive(Vector2 direction, float yaw, float dt, bool jog = false)
        {
            Walker.Step(direction, yaw, 0, jog, dt);
            if (!Application.isPlaying)
            {
                gait.SampleTravel(dt);
                BellTailor.AfterGait(this, dt);
            }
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
            p.x -= Offset(p.z);
            string label = p.x < -4 && Mathf.Abs(p.z - 18) < 4 ? "C    Old Town Alleys   /   Study boundary" :
                p.x > 4 && Mathf.Abs(p.z - 34) < 4 ? "B    Castle Market   /   Study boundary" :
                p.x > 2.5f && Mathf.Abs(p.z - 2) < 4 ? "The clockmaker's shop" : null;
            if (label != null) GUI.Box(new Rect((Screen.width - 340) / 2, 18, 340, 30), label);
            if (Time.timeSinceLevelLoad < 9 || Input.GetKey(KeyCode.H))
            {
                string help = "Clockmaker Street    |    WASD walk    Shift jog    H help\nClick to look    Esc release";
                if (TryGetComponent(out BellAudio audio) && audio.isActiveAndEnabled)
                    help += audio.Muted ? "    M sound: muted" : "    M sound: on";
                GUI.Box(new Rect((Screen.width - 380) / 2, Screen.height - 62, 380, 46), help);
            }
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
