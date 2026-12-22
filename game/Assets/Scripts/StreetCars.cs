using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    internal static class StreetCars
    {
        public static void Park(StreetScene street, float x, float z, bool sedan)
        {
            bool reverse = x < -7 || z == -4;
            Transform car = street.Prop(sedan ? "black-sedan-car" : "beige-hatchback-car",
                new(x, -.14f, z), sedan ? 1.45f : 1.52f, reverse ? 180 : 0);
            var paint = car.GetComponentInChildren<MeshRenderer>();
            var bounds = paint.bounds;
            street.Barrier(bounds.center, bounds.size);
            Color tint = sedan ? new Color(1f, .93f, .81f) :
                z < 0 ? new Color(.47f, .59f, .56f) : z < 20 ? new Color(.82f, .67f, .49f) : Color.white;
            var finish = new MaterialPropertyBlock();
            finish.SetColor("_BaseColor", tint);
            finish.SetFloat("_Smoothness", sedan ? .81f : .69f);
            finish.SetFloat("_Metallic", .21f);
            paint.SetPropertyBlock(finish);
            Contact(street, bounds);
            Plate(street, bounds, reverse ? -1 : 1, sedan);
        }

        static void Contact(StreetScene street, Bounds b)
        {
            var patch = GameObject.CreatePrimitive(PrimitiveType.Quad);
            patch.name = "Chassis occlusion";
            patch.GetComponent<Collider>().enabled = false;
            patch.transform.SetParent(street.transform, false);
            patch.transform.SetPositionAndRotation(new(b.center.x, b.min.y + .006f, b.center.z),
                Quaternion.Euler(90, 0, 0));
            patch.transform.localScale = new(b.size.x * 1.65f, b.size.z * 1.55f, 1);
            var shadow = patch.GetComponent<MeshRenderer>();
            shadow.sharedMaterial = street.Finish("FootContact");
            shadow.shadowCastingMode = ShadowCastingMode.Off;
            var tint = new MaterialPropertyBlock();
            tint.SetColor("_BaseColor", new Color(.018f, .014f, .011f, .92f));
            shadow.SetPropertyBlock(tint);
        }

        static void Plate(StreetScene street, Bounds b, float forward, bool sedan)
        {
            var at = new Vector3(b.center.x, b.min.y + (sedan ? .69f : .6f),
                b.center.z - forward * (b.extents.z - .068f));
            street.Box("Iron", at, new(.5f, .135f, .098f));
            at.z -= forward * .055f;
            street.Box("Ivory", at, new(.46f, .105f, .018f));
            for (int i = 0; i < 6; i++)
            {
                float dx = (i - 2.5f) * .058f + (i < 2 ? -.022f : 0);
                street.Box("Iron", at + new Vector3(dx, 0, -forward * .011f),
                    new(i % 3 == 1 ? .015f : .032f, .066f, .006f));
            }
        }
    }
}
