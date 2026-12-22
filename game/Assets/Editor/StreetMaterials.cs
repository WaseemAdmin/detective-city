using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace DetectiveCity
{
    internal static class StreetMaterials
    {
        const string Folder = "Assets/StationStreet/Materials";
        const string Prefix = "Facade/textures/modular_urban_apartments_facade_";

        public static Material[] Prepare(GameObject[] models)
        {
            if (!AssetDatabase.IsValidFolder(Folder))
                AssetDatabase.CreateFolder("Assets/StationStreet", "Materials");
            var surfaces = new List<Material>();
            var jacket = Open("Investigator", "DetectiveCity/Investigator");
            jacket.SetTexture("_BaseMap", StreetBuild.Load<Texture2D>("Lead/basecolor.jpg"));
            jacket.SetTexture("_BumpMap", StreetBuild.Load<Texture2D>("Lead/normal.jpg"));
            surfaces.Add(jacket);
            surfaces.Add(Open("FootContact", "DetectiveCity/FootContact"));
            foreach (var model in models)
            {
                string key = model.name;
                float shine = key.EndsWith("-car") ? 0.76f : 0.24f;
                surfaces.Add(Lit(key, key + "_diffuse.jpg", key + "_normal.jpg", shine));
            }
            foreach (string part in new[] { "plaster", "objects", "trim_01", "trim_02" })
                surfaces.Add(Lit(part, Prefix + part + "_diff_1k.png", Prefix + part + "_nor_gl_1k.png", .3f));
            foreach (string key in new[] { "worn_asphalt", "concrete_pavement_02", "weathered_brown_planks", "sandstone_blocks_05" })
            {
                var m = Lit(key, key + "_diff_1k.jpg", key + "_nor_gl_1k.jpg",
                    key == "worn_asphalt" ? .54f : .32f);
                surfaces.Add(m);
            }
            surfaces.Add(Lit("Leather", "brown_leather_albedo_1k.jpg", "brown_leather_nor_gl_1k.jpg", .42f));
            surfaces.Add(Plain("Iron", new Color32(52, 59, 58, 255), .52f, .63f));
            surfaces.Add(Plain("Brass", new Color32(202, 146, 75, 255), .52f, .65f));
            surfaces.Add(Plain("Window", new Color32(62, 88, 99, 255), .87f, .42f));
            surfaces.Add(Plain("Canvas", Color.white, .15f, 0));
            surfaces.Add(Plain("Ivory", new Color32(236, 219, 181, 255), .32f, 0));
            var lamp = Plain("Amber", new Color32(255, 208, 135, 255), .3f, 0);
            lamp.EnableKeyword("_EMISSION");
            lamp.SetColor("_EmissionColor", new Color(1, .56f, .22f));
            surfaces.Add(lamp);
            return surfaces.ToArray();
        }

        static Material Open(string name, string shader = "Universal Render Pipeline/Lit")
        {
            string path = Folder + "/" + name + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(Shader.Find(shader)) {name = name};
                AssetDatabase.CreateAsset(m, path);
            }
            EditorUtility.SetDirty(m);
            return m;
        }

        static Material Plain(string name, Color tint, float smooth, float metal)
        {
            var mat = Open(name);
            mat.SetColor("_BaseColor", tint);
            mat.SetFloat("_Smoothness", smooth);
            mat.SetFloat("_Metallic", metal);
            mat.enableInstancing = false;
            return mat;
        }

        static Material Lit(string name, string color, string normal, float smooth)
        {
            var mat = Plain(name, Color.white, smooth, 0);
            mat.SetTexture("_BaseMap", StreetBuild.Load<Texture2D>(color));
            mat.SetTexture("_BumpMap", StreetBuild.Load<Texture2D>(normal));
            mat.EnableKeyword("_NORMALMAP");
            mat.SetFloat("_BumpScale", 0.78f);
            mat.SetFloat("_Cull", 0);
            return mat;
        }

        public static Material Sky()
        {
            var m = Open("Sunset", "Skybox/Panoramic");
            m.SetTexture("_MainTex", StreetBuild.Load<Texture2D>("venice_sunset_2k.hdr"));
            m.SetFloat("_Rotation", 135);
            m.SetFloat("_Exposure", .55f);
            return m;
        }
    }
}
