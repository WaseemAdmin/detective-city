using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    public sealed class StreetShopSigns : MonoBehaviour
    {
        StreetScene street;
        Material ink;
        Font lettering;

        void OnDestroy()
        {
            if (ink) Destroy(ink);
        }

        public void Build(StreetScene stage)
        {
            street = stage;
            lettering = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            ink = new Material(Resources.Load<Shader>("StreetLettering"));
            HangingSign(-4.32f, "C A F É", "DE LA GARE");
            HangingSign(10, "L I V R E S", "ANCIENS");
            HangingSign(22, "H Ô T E L", "MIRAMAR");
            foreach (int z in new[] { -13, -9, 9, 15, 23, 25 })
                Blinds(z);
            foreach (int z in new[] { -5, -1, 3, 7, 13, 19 })
            {
                string name = z < -3 ? "ATELIER" : z < 9 ? "CAFÉ" : z < 18 ? "LIBRAIRIE" : "HÔTEL";
                Label(new(3.955f, 1.74f, z), 90, name, .145f);
                foreach (float y in new[] { 1.59f, 1.89f })
                    street.Box("Brass", new(3.96f, y, z), new(.024f, .012f, .88f));
            }
        }

        void HangingSign(float z, string title, string subtitle)
        {
            var anchor = new Vector3(3.19f, 2.89f, z);
            street.Box("Iron", anchor + new Vector3(.13f, .51f, 0), new(1.57f, .052f, .059f));
            foreach (float x in new[] { -.41f, .41f })
                street.Box("Brass", anchor + new Vector3(x, .38f, 0), new(.025f, .25f, .025f));
            street.Box("Brass", anchor, new(1.23f, .62f, .076f));
            street.Box("Iron", anchor, new(1.19f, .58f, .086f));
            foreach (int direction in new[] { -1, 1 })
            {
                var face = anchor + Vector3.forward * (.054f * direction);
                float yaw = direction == -1 ? 0 : 180;
                Label(face + Vector3.up * .078f, yaw, title, .183f);
                Label(face - Vector3.up * .128f, yaw, subtitle, .084f);
            }
        }

        void Label(Vector3 location, float yaw, string words, float size)
        {
            var label = new GameObject(words).AddComponent<TextMesh>();
            label.transform.SetParent(street.transform, false);
            label.transform.SetPositionAndRotation(location, Quaternion.Euler(0, yaw, 0));
            label.font = lettering;
            label.anchor = TextAnchor.MiddleCenter;
            label.alignment = TextAlignment.Center;
            label.fontSize = 44;
            label.characterSize = size / 4.4f;
            label.text = words;
            label.fontStyle = FontStyle.Bold;
            var surface = label.GetComponent<MeshRenderer>();
            ink.mainTexture = lettering.material.mainTexture;
            surface.sharedMaterial = ink;
            surface.shadowCastingMode = ShadowCastingMode.Off;
        }

        void Blinds(float z)
        {
            for (int i = 0; i < 13; i++)
            {
                var slat = street.Box("weathered_brown_planks", new(4.056f, 2.43f - i * .122f, z),
                    new(.038f, .105f, 1.68f));
                slat.localRotation = Quaternion.Euler(0, 0, 15);
            }
        }
    }
}
