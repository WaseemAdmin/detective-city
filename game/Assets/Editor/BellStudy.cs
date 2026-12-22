using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    public static class BellStudy
    {
        const string Root = "Assets/StationStreet/";
        const int Width = 1920, Height = 1080;
        const float Step = 1f / 60;

        [MenuItem("Detective City/Play Clockmaker Street")]
        public static void Play()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode ||
                !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Prepare();
            EditorApplication.isPlaying = true;
        }

        // Both entry points construct an unsaved scene without opening a harbour or Web scene.
        public static BellStreet Prepare()
        {
            var model = Load<GameObject>("Lead/Investigator.fbx");
            var clips = AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GetAssetPath(model))
                .OfType<AnimationClip>().ToArray();
            var walk = clips.Single(c => c.name == "walk");
            var run = clips.Single(c => c.name == "run");
            // Play, capture and newly baked Windows scenes all use the same delivery team.
            bool freight = !Environment.GetCommandLineArgs().Contains("-bellArabian");
            var horse = Load<GameObject>(freight ? "BellClyde/Clydesdale.fbx" : "BellHorse/Horse.fbx");
            var idle = freight ? null : AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GetAssetPath(horse))
                .OfType<AnimationClip>().Single(c => c.name == "idle");
            var coat = Load<Material>(freight ? "BellClyde/ClydeCoat.mat" : "BellHorse/HorseCoat.mat");
            var facade = Load<GameObject>("Facade/modular_urban_apartments_facade_1k.fbx");
            var cornice = facade.GetComponentsInChildren<MeshFilter>(true)
                .FirstOrDefault(part => part.name == "cornice_standard_standard_01");
            string[] wardrobe = { "Investigator", "Brass", "Leather", "FootContact" };
            var materials = wardrobe.Select(id => Load<Material>("Materials/" + id + ".mat")).ToArray();
            string[] surfaces = { "cobblestone_floor_02", "stone_floor", "old_stone_wall_02", "damaged_plaster" };
            string[] channels = { "diff", "nor_gl", "arm" };
            var scans = surfaces.SelectMany(id => channels.Select(c =>
                Load<Texture2D>($"Harbour/{id}_{c}_2k.jpg")))
                .Append(Load<Texture2D>("weathered_brown_planks_diff_1k.jpg")).ToArray();

            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var street = new GameObject("The Last Bell - Clockmaker Street").AddComponent<BellStreet>();
            street.Lead = model;
            street.Horse = horse;
            street.HorseIdle = idle;
            street.HorseCoat = coat;
            street.Cornice = cornice;
            street.Walk = walk;
            street.Run = run;
            street.Wardrobe = materials;
            street.Scans = scans;
            street.Dawn = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "misty_dawn_2k.hdr");
            return street;
        }

        static T Load<T>(string path) where T : Object =>
            AssetDatabase.LoadAssetAtPath<T>(Root + path) ?? throw new FileNotFoundException(Root + path);

        public static void Capture()
        {
            if (!Application.isBatchMode || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                throw new InvalidOperationException("Use -batchmode with graphics enabled for BellStudy.Capture.");

            string output = Path.GetFullPath(Path.Combine(Application.dataPath, "../Logs"));
            Directory.CreateDirectory(output);
            Debug.Log($"BELL Unity {Application.unityVersion} GPU={SystemInfo.graphicsDeviceName} " +
                $"VRAM={SystemInfo.graphicsMemorySize} MiB API={SystemInfo.graphicsDeviceType} " +
                $"quality={QualitySettings.names[QualitySettings.GetQualityLevel()]} {Width}x{Height}");
            var street = Prepare();
            street.Create();
            street.Walker.AutoDrive = true;
            var view = street.View;
            if (!street.Walker.transform.IsChildOf(street.transform) || !view.transform.IsChildOf(street.transform))
                throw new InvalidOperationException("Detective or camera outside the study root.");
            Debug.Log($"BELL setup only: LOD groups={street.GetComponentsInChildren<LODGroup>().Length} " +
                $"bias={QualitySettings.lodBias} " +
                $"lightmaps={LightmapSettings.lightmaps.Length} streaming={QualitySettings.streamingMipmapsActive} " +
                $"streamable scans={street.Scans.Count(t => t.streamingMipmaps)}/{street.Scans.Length}. " +
                "LOD, occlusion, baking, streaming and instanced draw evidence require separate profiling.");
            var previous = RenderTexture.active;
            var target = new RenderTexture(Width, Height, 24);
            var image = new Texture2D(Width, Height, TextureFormat.RGB24, false);
            try
            {
                view.targetTexture = target;
                view.aspect = (float)Width / Height;
                for (int i = 0; i < 12; i++) street.Drive(Vector2.zero, 0, Step);
                view.Render();
                Frame("BellStreet");
                Vector3 tower = new(3.7f, 12.4f, 46.3f);
                var point = view.WorldToViewportPoint(tower);
                if (point.z <= 0 || point.x <= 0 || point.x >= 1 || point.y <= 0 || point.y >= 1 ||
                    Physics.Linecast(view.transform.position, tower, Physics.DefaultRaycastLayers,
                        QueryTriggerInteraction.Ignore))
                    throw new InvalidOperationException("Tower sightline obstructed at spawn.");
                HorseFrame();

                // The walker starts at -4 degrees. Cross the curb, turn uphill and return.
                Turn(4);
                WalkTo(3.65f, 2);
                Turn(73);
                Frame("BellShop");
                Turn(-73);
                WalkTo(.35f, 12);
                Frame("BellUphill");
                if (street.Walker.transform.position.y < .32f)
                    throw new InvalidOperationException("No grade detected.");
                Turn(180);
                WalkTo(.35f, -3);
                Frame("BellReturn");
                Turn(-180);
                WalkTo(.35f, 18);
                WalkTo(-8, 18);
                WalkTo(.35f, 18);
                WalkTo(.35f, 34);
                WalkTo(8, 34);
                Debug.Log("BELL smoke passed: shop, grade, return, C and B stubs. " +
                    "Edit-mode captures only. Player performance and interactive input pending.");
            }
            finally
            {
                view.targetTexture = null;
                RenderTexture.active = previous;
                target.Release();
                Object.DestroyImmediate(target);
                Object.DestroyImmediate(image);
            }

            if (Environment.GetCommandLineArgs().Contains("-bellWalk"))
                BellWalk.Record(Prepare(), Path.Combine(output, "BellWalk.mp4"));

            void HorseFrame()
            {
                var horse = BellCarriage.HorseRenderer(street);
                if (!horse || !horse.enabled || !horse.gameObject.activeInHierarchy)
                    throw new InvalidOperationException("No active delivery horse for portrait.");
                var position = view.transform.position;
                var rotation = view.transform.rotation;
                try
                {
                    var focus = horse.bounds.center;
                    focus.y = 1.05f + .075f * Mathf.Max(0, focus.z - 6);
                    view.transform.position = focus + new Vector3(4.43f, .45f, -1.14f);
                    view.transform.LookAt(focus + Vector3.forward * .94f);
                    Debug.Log($"BELL horse portrait model={street.Horse.name} " +
                        $"motion={(street.HorseIdle ? street.HorseIdle.name : "procedural")} centre={focus:F3}");
                    Frame("BellHorse");
                }
                finally { view.transform.SetPositionAndRotation(position, rotation); }
            }

            void Turn(float degrees)
            {
                for (int i = 0; i < 60; i++) street.Drive(Vector2.zero, degrees / 60, Step);
            }

            void WalkTo(float x, float z)
            {
                var actor = street.Walker.transform;
                for (int i = 0; i < 900; i++)
                {
                    Vector3 gap = new Vector3(x, actor.position.y, z) - actor.position;
                    if (gap.sqrMagnitude < .0025f)
                    {
                        Debug.Log($"BELL reached {actor.position:F3}");
                        return;
                    }
                    Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, view.transform.eulerAngles.y, 0))
                        * gap.normalized;
                    street.Drive(new Vector2(local.x, local.z), 0, Step);
                }
                throw new InvalidOperationException($"Route blocked at {actor.position} toward ({x}, {z}).");
            }

            void Frame(string name)
            {
                using var poses = new BellWalk.Poses(street);
                poses.Refresh();
                view.Render();
                RenderTexture.active = target;
                image.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
                image.Apply(false);
                RenderTexture.active = previous;
                var bytes = image.EncodeToPNG();
                if (bytes.Length < 50000)
                    throw new InvalidOperationException("Unexpectedly sparse capture " + name);
                string path = Path.Combine(output, name + ".png");
                File.WriteAllBytes(path, bytes);
                Debug.Log($"BELL {path} bytes={bytes.Length} camera={view.transform.position:F3} " +
                    $"angles={view.transform.eulerAngles:F2} FOV={view.fieldOfView} actor={street.Walker.transform.position:F3}");
            }
        }
    }
}
