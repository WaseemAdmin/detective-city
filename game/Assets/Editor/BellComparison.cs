using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    // The running game never depends on the comparison. Work in a disposable batch scene.
    public static class BellComparison
    {
        const float Step = 1f/60;
        static readonly Vector3 Sky = new(.45f,.51f,.6f);

        public static void Export() => Stage();

        public static string Stage()
        {
            if (!Application.isBatchMode)
                throw new InvalidOperationException("Use an isolated project with -batchmode and graphics enabled.");
            string root = Path.GetFullPath(Path.Combine(Application.dataPath, "../Builds/Comparison"));
            string destination = Path.Combine(root, Guid.NewGuid().ToString("N"));
            string dir = destination + ".partial";
            Directory.CreateDirectory(dir);
            var street = BellStudy.Prepare();
            street.Create();
            street.Walker.AutoDrive = true;
            Approach(street);
            var camera = street.View;
            camera.aspect = 16f/9;
            var actor = street.Walker.transform;
            var manifest = new Capture { actor = actor.position };
            manifest.shots.Add(new Shot("Shop",camera.transform.position,
                camera.transform.forward,camera.fieldOfView));
            manifest.shots.Add(new Shot("Daniel", actor.position + new Vector3(.53f,1.68f,.76f),
                new Vector3(-.53f,-.074f,-.70f),37));
            manifest.shots.Add(new Shot("Street",new Vector3(-1.6f,1.75f,-.75f),new Vector3(6.4f,-.08f,2.79f),48));
            using var poses = new BellWalk.Poses(street);
            poses.Refresh();
            foreach (var light in street.GetComponentsInChildren<Light>())
                if (light.isActiveAndEnabled && (light.type==LightType.Point || light.type==LightType.Directional))
                    manifest.lights.Add(new Lamp(light));

            Render(dir,"Original",camera,manifest.shots);
            var glb = new BellGlb();
            var palette = new BellMatchMaterials(glb);
            var common = new GameObject("Shared geometry");
            var hidden = new HashSet<Renderer>();
            foreach (var group in street.GetComponentsInChildren<LODGroup>())
            {
                var levels = group.GetLODs();
                for (int i=1; i<levels.Length; i++)
                    foreach (var item in levels[i].renderers) hidden.Add(item);
            }
            foreach (var item in street.GetComponentsInChildren<MeshRenderer>())
            {
                if (!item.enabled || hidden.Contains(item) || item.shadowCastingMode ==
                    UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly) continue;
                if (!item.TryGetComponent<MeshFilter>(out var filter)) continue;
                var mesh = filter.sharedMesh;
                if (!mesh || mesh.vertexCount == 0) continue;
                // Keep the shop and its immediate surroundings, including road sections crossing the crop.
                if (!new Bounds(new Vector3(0,5,4),new Vector3(30,40,43)).Intersects(item.bounds)) continue;
                var materials = item.sharedMaterials;
                for (int i=0; i<mesh.subMeshCount && i<materials.Length; i++)
                {
                    var mat = materials[i];
                    if (!mat || mat.renderQueue >= 2450 || mat.IsKeywordEnabled("_ALPHATEST_ON") ||
                        mat.GetTag("RenderType",false)=="TransparentCutout" ||
                        mat.shader.name.Contains("BellWeatherVeil")) continue;
                    if (mesh.GetIndexCount(i)==0 || mesh.GetTopology(i)!=MeshTopology.Triangles) continue;
                    glb.Add(item,mesh,i,palette.Resolve(mat),mat);
                }
            }
            manifest.triangles = glb.Write(dir,common.transform,out manifest.minimum,out manifest.maximum);
            manifest.materials = palette.Count;
            File.WriteAllText(Path.Combine(dir,"match.json"), JsonUtility.ToJson(manifest,true));

            // Only the neutral copies remain active for the shared camera frames.
            street.gameObject.SetActive(false);
            var eye = new GameObject("Reference").AddComponent<Camera>();
            foreach (var lamp in manifest.lights)
            {
                var light = lamp.Create();
                if (light.type==LightType.Directional) RenderSettings.sun=light;
            }
            RenderSettings.fog=false;
            RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight=new Color(.52f,.56f,.63f);
            eye.aspect=16f/9;
            eye.nearClipPlane=.05f;
            eye.GetUniversalAdditionalCameraData().renderPostProcessing=false;
            eye.clearFlags=CameraClearFlags.SolidColor;
            eye.backgroundColor=new Color(Sky.x,Sky.y,Sky.z);
            Render(dir,"Shared",eye,manifest.shots);
            Directory.Move(dir,destination);
            Debug.Log($"MATCH complete {manifest.triangles} triangles {manifest.materials} materials {destination}");
            return destination;
        }

        static void Approach(BellStreet street)
        {
            for (int i=0;i<12;i++) street.Drive(Vector2.zero,0,Step);
            void Turn(float degrees)
            {
                for (int i=0;i<60;i++) street.Drive(Vector2.zero,degrees/60,Step);
            }
            Turn(4);
            for (int i=0;i<900;i++)
            {
                Vector3 p = street.Walker.transform.position;
                Vector3 gap = new Vector3(3.65f,p.y,2)-p;
                if (gap.sqrMagnitude<.0025f) { Turn(73); return; }
                var dir=Quaternion.Inverse(Quaternion.Euler(0,street.View.transform.eulerAngles.y,0))*gap.normalized;
                street.Drive(new Vector2(dir.x,dir.z),0,Step);
            }
            throw new InvalidOperationException("Unable to reach shop.");
        }

        static void Render(string dir,string prefix,Camera camera,List<Shot> shots)
        {
            var prior=RenderTexture.active;
            var rt=new RenderTexture(1920,1080,24);
            var png=new Texture2D(1920,1080,TextureFormat.RGB24,false);
            try
            {
                camera.targetTexture=rt;
                foreach (var shot in shots)
                {
                    camera.transform.SetPositionAndRotation(shot.position,Quaternion.LookRotation(shot.forward));
                    camera.fieldOfView=shot.vertical;
                    camera.Render(); // Allow the reflection and exposure state to settle at the new view.
                    camera.Render();
                    RenderTexture.active=rt;
                    png.ReadPixels(new Rect(0,0,1920,1080),0,0);
                    File.WriteAllBytes(Path.Combine(dir,prefix+shot.name+".png"),png.EncodeToPNG());
                }
            }
            finally
            {
                camera.targetTexture=null;
                RenderTexture.active=prior;
                rt.Release();
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(png);
            }
        }

        [Serializable] class Capture
        {
            public string coordinates = "Unity metres X right Y up Z forward. GLB (x,y,-z). Unreal centimetres 100*(z,x,y) plus fitted yaw.";
            public string unity = Application.unityVersion;
            public Vector3 actor,minimum,maximum;
            public int triangles,materials;
            public List<Shot> shots=new();
            public List<Lamp> lights=new();
        }

        [Serializable] class Shot
        {
            public string name;
            public Vector3 position,forward;
            public float vertical,horizontal;
            public Shot(string label,Vector3 p,Vector3 axis,float fov)
            {
                name=label; position=p; forward=axis.normalized; vertical=fov;
                horizontal=Camera.VerticalToHorizontalFieldOfView(fov,16f/9);
            }
        }

        [Serializable] class Lamp
        {
            public string type;
            public Vector3 position,forward;
            public Color color;
            public float range,intensity;
            public Lamp(Light light)
            {
                type=light.type.ToString(); color=light.color;
                position=light.transform.position; forward=light.transform.forward;
                range=light.range; intensity=light.intensity;
            }
            public Light Create()
            {
                var light=new GameObject(type).AddComponent<Light>();
                light.type=type=="Directional" ? LightType.Directional : LightType.Point;
                light.transform.SetPositionAndRotation(position,Quaternion.LookRotation(forward));
                light.color=color; light.intensity=intensity; light.range=range;
                if (light.type==LightType.Directional) light.shadows=LightShadows.Soft;
                return light;
            }
        }
    }
}
