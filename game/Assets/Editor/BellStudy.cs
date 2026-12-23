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
            string[] wardrobe = { "Investigator", "Brass", "Leather", "FootContact" };
            var materials = wardrobe.Select(id => Load<Material>("Materials/" + id + ".mat")).ToArray();
            string[] surfaces = { "cobblestone_floor_02", "stone_floor", "old_stone_wall_02", "damaged_plaster" };
            string[] channels = { "diff", "nor_gl", "arm" };
            var scans = surfaces.SelectMany(id => channels.Select(c =>
                Load<Texture2D>($"Harbour/{id}_{c}_2k.jpg")))
                .Append(Load<Texture2D>("weathered_brown_planks_diff_1k.jpg"))
                .Concat(new[] { "old_sandstone_02", "weathered_peeling_timber" }
                    .SelectMany(id => channels.Select(c => Load<Texture2D>($"BellScans/{id}_{c}_2k.jpg"))))
                .Concat(new[] { "Bricks096", "Wood080" }.SelectMany(id =>
                    new[] { "Color", "NormalGL" }.Select(c => Load<Texture2D>($"BellScans/{id}_1K-JPG_{c}.jpg"))))
                .ToArray();

            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var street = new GameObject("The Last Bell - Clockmaker Street").AddComponent<BellStreet>();
            street.Lead = model;
            street.Horse = horse;
            street.HorseIdle = idle;
            street.HorseCoat = coat;
            street.Facade = facade.GetComponentsInChildren<MeshFilter>(true);
            street.FacadeMaps = new[] { "objects", "trim_01", "trim_02" }
                .SelectMany(part => new[] { "diff", "nor_gl" }.Select(channel =>
                    Load<Texture2D>($"Facade/textures/modular_urban_apartments_facade_{part}_{channel}_1k.png")))
                .ToArray();
            street.Walk = walk;
            street.Run = run;
            street.Wardrobe = materials;
            BellCastingAssets.Assign(street);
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
                Vector3 tower = new(3.7f + BellStreet.Offset(46), 12.4f, 46.3f);
                var point = view.WorldToViewportPoint(tower);
                if (point.z <= 0 || point.x <= 0 || point.x >= 1 || point.y <= 0 || point.y >= 1 ||
                    Physics.Linecast(view.transform.position, tower, Physics.DefaultRaycastLayers,
                        QueryTriggerInteraction.Ignore))
                    throw new InvalidOperationException("Tower sightline obstructed at spawn.");
                var joints = street.Walker.GetComponentsInChildren<Transform>();
                var head = joints.First(t => t.name == "Head");
                Portrait("BellFace", head.position + new Vector3(.38f,.06f,1.18f),
                    head.position + new Vector3(0,-.035f,.06f), 33);
                var hand = joints.First(t => t.name == "LeftHand");
                var palm = hand.position + Vector3.down * .068f;
                float handSide = Mathf.Sign(hand.position.x - street.Walker.transform.position.x);
                if (Environment.GetCommandLineArgs().Contains("-bellCast"))
                {
                    // Reuse the DC-012 hand camera even when the idle wrist position changes.
                    Vector3 eye = new(-.720f,.905f,-2.535f);
                    Portrait("BellHand", eye, eye + new Vector3(.79f,-.08f,-.39f), 28);
                }
                else Portrait("BellHand", palm + new Vector3(handSide * .79f, .08f, .39f), palm, 28);
                Portrait("BellFacade", new(1.25f, 2.45f, 5.55f), new(-5, 6.52f, 1.65f), 54);
                var horse = BellCarriage.HorseRenderer(street);
                if (!horse || !horse.enabled || !horse.gameObject.activeInHierarchy)
                    throw new InvalidOperationException("No active delivery horse for portrait.");
                float initialZ = horse.transform.position.z;
                HorseFrame("BellHorse");
                Hold(141); // 2.55 s including the 12 settling steps. The apple is changing hands.
                // From uphill, the two faces fall on opposite sides of the apple.
                Portrait("BellStall",new(-.75f,1.88f,8.60f),new(-3.84f,1.22f,6.53f),42);
                Portrait("BellExchange", new(-1.95f, 1.59f, 7.51f), new(-3.81f, 1.28f, 6.53f), 23);
                Hold(51);
                HorseFrame("BellPull");
                Hold(186);
                if (!BellCarriage.IsSettled(street) || (!street.HorseIdle && initialZ - horse.transform.position.z < 1))
                    throw new InvalidOperationException("The delivery did not pull forward and settle.");
                HorseFrame("BellStop");

                // The walker starts at -4 degrees. Cross the curb, turn uphill and return.
                Turn(4);
                WalkTo(3.65f, 2);
                Turn(73);
                Frame("BellShop");
                Turn(-73);
                WalkTo(.35f, 12);
                Frame("BellUphill");
                Portrait("BellBend", new(BellStreet.Offset(12)-1.28f,BellStreet.Height(12)+1.63f,12),
                    new(BellStreet.Offset(26)+.24f,BellStreet.Height(26)+2.55f,26), 55);
                if (street.Walker.transform.position.y < .32f)
                    throw new InvalidOperationException("No grade detected.");
                Turn(180);
                WalkTo(.35f, -3);
                Frame("BellReturn");
                // Face one repeated ground-floor opening at eye level, slightly off-axis for reveal depth.
                Portrait("BellBay", new(-2.25f, 1.62f, -6.84f), new(-3, 1.62f, -10.24f), 58);
                Portrait("BellCourt", new(1.18f, 1.69f, -3.97f), new(0, 4.08f, -10.24f), 68);
                Turn(-180);
                if (!street.HorseIdle) CheckParkedCart(horse);
                WalkTo(.35f, 10);
                WalkTo(.35f, 18);
                WalkTo(-8, 18);
                WalkTo(.35f, 18);
                WalkTo(.35f, 26);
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

            void Hold(int steps)
            {
                for (int i = 0; i < steps; i++) street.Drive(Vector2.zero, 0, Step);
            }

            void HorseFrame(string name)
            {
                var horse = BellCarriage.HorseRenderer(street);
                var focus = horse.bounds.center;
                focus.y = 1.05f + BellStreet.Height(focus.z);
                Debug.Log($"BELL {name} model={street.Horse.name} centre={focus:F3} settled={BellCarriage.IsSettled(street)}");
                Portrait(name, focus + new Vector3(4.65f,.48f,.34f), focus + Vector3.forward*.94f, 52);
            }

            void Portrait(string name, Vector3 eye, Vector3 focus, float fov)
            {
                var position = view.transform.position;
                var rotation = view.transform.rotation;
                float previousFov = view.fieldOfView;
                try
                {
                    view.fieldOfView = fov;
                    view.transform.position = eye;
                    view.transform.LookAt(focus);
                    Frame(name);
                }
                finally
                {
                    view.fieldOfView = previousFov;
                    view.transform.SetPositionAndRotation(position, rotation);
                }
            }

            void Turn(float degrees)
            {
                for (int i = 0; i < 60; i++) street.Drive(Vector2.zero, degrees / 60, Step);
            }

            // Exercise the actual controller after the stills, leaving the film and benchmark untouched.
            void CheckParkedCart(Renderer horseSkin)
            {
                Physics.SyncTransforms();
                var hitch = horseSkin.GetComponentInParent<Rigidbody>();
                if (!hitch || !BellCarriage.IsSettled(street))
                    throw new InvalidOperationException("Missing settled freight team.");
                var player = street.Walker.GetComponent<CharacterController>();
                // Ignore the horse guards on the hitch and the canvas hood above waist height.
                var bed = hitch.GetComponentsInChildren<BoxCollider>()
                    .Where(box => box.enabled && !box.isTrigger && box.transform != hitch.transform &&
                        box.bounds.min.y < player.bounds.center.y && box.bounds.max.y > player.bounds.center.y)
                    .OrderByDescending(box => box.bounds.size.x).FirstOrDefault();
                if (!bed) throw new InvalidOperationException("Missing parked cart collision.");
                var parked = bed.bounds;
                WalkTo(.35f, parked.center.z);
                bool hitSide = false;
                for (int i = 0; i < 60; i++)
                {
                    street.Drive(Vector2.left, 0, Step);
                    hitSide |= (player.collisionFlags & CollisionFlags.Sides) != 0;
                }
                float gap = player.transform.position.x - parked.max.x - player.radius;
                if (!hitSide || Mathf.Abs(gap) > player.skinWidth + .02f ||
                    Vector3.Distance(bed.bounds.center, parked.center) > .001f)
                    throw new InvalidOperationException($"Parked cart contact failed. Side hit={hitSide}, gap={gap:F3} m.");
                WalkTo(.35f, parked.center.z);
                Debug.Log($"BELL parked cart blocked the detective at z={parked.center.z:F3}, gap={gap:F3} m. Lane regained.");
            }

            void WalkTo(float x, float z)
            {
                float targetX = x + BellStreet.Offset(z);
                var actor = street.Walker.transform;
                for (int i = 0; i < 900; i++)
                {
                    Vector3 gap = new Vector3(targetX, actor.position.y, z) - actor.position;
                    if (gap.sqrMagnitude < .0025f)
                    {
                        Debug.Log($"BELL reached {actor.position:F3}");
                        return;
                    }
                    // Follow the curved lane during longitudinal travel. Side trips use the full target.
                    if (x == .35f && Mathf.Abs(gap.z) > 2)
                    {
                        float guide = Mathf.MoveTowards(actor.position.z, z, 2);
                        gap = new Vector3(x + BellStreet.Offset(guide) - actor.position.x, 0, guide - actor.position.z);
                    }
                    Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, view.transform.eulerAngles.y, 0))
                        * gap.normalized;
                    street.Drive(new Vector2(local.x, local.z), 0, Step);
                }
                throw new InvalidOperationException($"Route blocked at {actor.position} toward ({targetX}, {z}).");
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
