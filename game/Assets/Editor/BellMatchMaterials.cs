using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Reduce engine-specific surfaces to the same opaque metallic/roughness subset on both sides.
    internal sealed class BellMatchMaterials
    {
        readonly BellGlb file;
        readonly Dictionary<Material,int> materials=new();
        readonly Dictionary<Texture,(Texture2D copy,int id)> textures=new();
        public int Count => materials.Count;
        public BellMatchMaterials(BellGlb output) => file=output;

        public int Resolve(Material source)
        {
            if (materials.TryGetValue(source,out int index)) return index;
            Color color=source.HasProperty("_BaseColor") ? source.GetColor("_BaseColor") : Color.white;
            color=new Color(Mathf.Clamp01(color.r),Mathf.Clamp01(color.g),Mathf.Clamp01(color.b),1);
            float metal=source.HasProperty("_Metallic") ? Mathf.Clamp01(source.GetFloat("_Metallic")) : 0;
            float gloss=source.HasProperty("_Smoothness") ? Mathf.Clamp01(source.GetFloat("_Smoothness")) : .25f;
            var plain=new Material(Shader.Find("Universal Render Pipeline/Lit"));
            plain.name="DC_"+Count.ToString("D3");
            plain.SetColor("_BaseColor",color);
            plain.SetFloat("_Smoothness",gloss);
            plain.SetFloat("_Metallic",metal);
            plain.SetFloat("_Cull",0);
            int texture=-1;
            var map=source.HasProperty("_BaseMap") ? source.GetTexture("_BaseMap") : null;
            if (map is Texture2D)
            {
                if (!textures.TryGetValue(map,out var entry))
                {
                    var png=Copy(map);
                    entry=(png,file.AddImage(png.EncodeToPNG()));
                    textures[map]=entry;
                }
                plain.SetTexture("_BaseMap",entry.copy);
                texture=entry.id;
            }
            index=file.AddMaterial(plain,color.linear,metal,1-gloss,texture);
            materials.Add(source,index);
            return index;
        }

        static Texture2D Copy(Texture map)
        {
            float f=Mathf.Min(1,2048f/Mathf.Max(map.width,map.height));
            int w=Mathf.Max(1,Mathf.RoundToInt(map.width*f)),h=Mathf.Max(1,Mathf.RoundToInt(map.height*f));
            var previous=RenderTexture.active;
            var rt=RenderTexture.GetTemporary(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
            try
            {
                Graphics.Blit(map,rt);
                RenderTexture.active=rt;
                var png=new Texture2D(w,h,TextureFormat.RGB24,true);
                png.ReadPixels(new Rect(0,0,w,h),0,0);
                png.Apply();
                return png;
            }
            finally
            {
                RenderTexture.active=previous;
                RenderTexture.ReleaseTemporary(rt);
            }
        }

        public static Vector2 Project(Vector3 p,Vector3 n,float metres,bool turn)
        {
            var a=new Vector3(Mathf.Abs(n.x),Mathf.Abs(n.y),Mathf.Abs(n.z));
            var uv=a.y>Mathf.Max(a.x,a.z) ? new Vector2(p.x,p.z) :
                new Vector2(a.x>a.z ? p.z : p.x,p.y);
            return (turn ? new Vector2(uv.y,-uv.x) : uv)/Mathf.Max(.05f,metres);
        }
    }
}
