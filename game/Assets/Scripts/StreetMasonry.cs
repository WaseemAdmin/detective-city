using UnityEngine;

namespace DetectiveCity
{
    internal static class StreetMasonry
    {
        public static Material Surface(StreetScene owner, string scan, float width, Color tint, bool road = false)
        {
            var material = new Material(Resources.Load<Shader>("HarbourMasonry")) { name = scan };
            owner.Own(material);
            Texture2D Map(string type) => owner.Scan($"{scan}_{type}_2k");
            material.SetTexture("_BaseMap", Map("diff"));
            material.SetTexture("_BumpMap", Map("nor_gl"));
            material.SetTexture("_OcclusionMap", Map("arm"));
            material.SetColor("_BaseColor", tint);
            material.SetFloat("_Metres", width);
            material.SetFloat("_BumpScale", road ? 1.12f : .88f);
            material.SetFloat("_Smoothness", road ? .93f : .53f);
            material.SetFloat("_Street", road ? 1 : 0);
            return material;
        }
    }
}
