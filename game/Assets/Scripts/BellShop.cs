using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // Original DC-007 study. Metres from the pavement threshold, +Z faces the street.
    public sealed class BellShop : MonoBehaviour
    {
        readonly List<Object> owned = new();
        BellGeometry joinery;
        readonly Dictionary<Material, Detail> details = new();
        Material pine, shadow, brass, oak, ivory, warm, flame, glass, lettering, wax;
        Font font;

        public static void Build(Transform parent, Material painted, Material hardwood)
        {
            if (parent.GetComponent<BellShop>()) return;
            var shop = parent.gameObject.AddComponent<BellShop>();
            shop.pine = painted;
            shop.oak = hardwood;
            shop.Assemble();
        }

        void Assemble()
        {
            Finishes();
            joinery = new BellGeometry(transform, owned);
            Entrance();
            Display(-1);
            Display(1);
            ProjectingClock();
            joinery.Finish();
            joinery = null;
            foreach (var pair in details)
            {
                var mesh = pair.Value.MakeMesh(pair.Key.name);
                owned.Add(mesh);
                var part = Child(mesh.name, Vector3.zero);
                part.AddComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = part.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = pair.Key;
                if (pair.Key == glass) renderer.shadowCastingMode = ShadowCastingMode.Off;
            }
            details.Clear();
        }

        GameObject Child(string title, Vector3 at)
        {
            var part = new GameObject(title);
            part.transform.SetParent(transform, false);
            part.transform.localPosition = at;
            return part;
        }

        void OnDestroy()
        {
            foreach (var asset in owned)
            {
                if (Application.isPlaying) Destroy(asset);
                else DestroyImmediate(asset);
            }
        }

        void Finishes()
        {
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            Material Finish(string title, Color32 tint, float gloss, float metal = 0)
            {
                var m = new Material(lit) { name = title };
                owned.Add(m);
                m.SetColor("_BaseColor", tint);
                m.SetFloat("_Smoothness", gloss);
                m.SetFloat("_Metallic", metal);
                return m;
            }

            shadow = Finish("Blackened iron", new(24, 23, 21, 255), .33f, .23f);
            brass = Finish("Rubbed brass", new(212, 151, 73, 255), .61f, .58f);
            ivory = Finish("Enamel", new(255, 230, 180, 255), .32f);
            ivory.EnableKeyword("_EMISSION");
            ivory.SetColor("_EmissionColor", new Color(.074f, .053f, .027f));
            wax = Finish("Sealing wax", new(139, 29, 22, 255), .41f);
            warm = Finish("Lamplit lining", new(87, 50, 28, 255), .18f);
            warm.EnableKeyword("_EMISSION");
            warm.SetTexture("_EmissionMap", LiningFalloff());
            warm.SetColor("_EmissionColor", new Color(.75f, .24f, .05f));
            flame = Finish("Opal gas shade", new(198, 146, 84, 255), .19f);
            flame.EnableKeyword("_EMISSION");
            flame.SetColor("_EmissionColor", new Color(3.60f, 1.63f, .34f));

            glass = Finish("Thin window glass", new(121, 159, 175, 16), .72f);
            glass.SetFloat("_Surface", 1);
            glass.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            glass.SetOverrideTag("RenderType", "Transparent");
            glass.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
            glass.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            glass.SetFloat("_ZWrite", 0);
            glass.renderQueue = (int)RenderQueue.Transparent;
            font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            lettering = new Material(Resources.Load<Shader>("StreetLettering"));
            owned.Add(lettering);
        }

        // Spread the pendant glow across the backing only. A nearby point light
        // clips the lining and the glass bars before it reaches the dial faces.
        Texture2D LiningFalloff()
        {
            const int size = 64;
            var map = new Texture2D(size, size, TextureFormat.RGBA32, true, true)
                { name = "Amber window falloff", wrapMode = TextureWrapMode.Clamp };
            owned.Add(map);
            var pixels = new Color32[size * size];
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                float u = x / (size - 1f), v = y / (size - 1f);
                float across = Mathf.Sin(Mathf.PI * u);
                float rise = Mathf.SmoothStep(.12f, 1, v / .68f);
                float shade = Mathf.SmoothStep(1, .33f, (v - .7f) / .3f);
                float pleat = Mathf.Sin(119*u + 1.3f*Mathf.Sin(31*u) + .45f*v);
                float silk = .85f + .13f*pleat + .02f*Mathf.Cos(150*v);
                float glow = (.05f + .95f * across * across) * rise * shade * silk;
                pixels[y * size + x] = new Color(glow, glow, glow, 1);
            }
            map.SetPixels32(pixels);
            map.Apply(true, true);
            return map;
        }

        void Sign(string words, Vector3 at, float height, float width, float maxHeight = .44f)
        {
            var obj = Child(words, at);
            obj.transform.localRotation = Quaternion.Euler(0, 180, 0);
            var text = obj.AddComponent<TextMesh>();
            text.font = font;
            text.anchor = TextAnchor.MiddleCenter;
            text.alignment = TextAlignment.Center;
            text.fontSize = 64;
            text.characterSize = height / 6.4f;
            text.text = words;
            var r = obj.GetComponent<MeshRenderer>();
            lettering.mainTexture = font.material.mainTexture;
            r.sharedMaterial = lettering;
            r.shadowCastingMode = ShadowCastingMode.Off;
            var bounds = r.localBounds.size;
            float scale = Mathf.Min(width / Mathf.Max(.001f, bounds.x), maxHeight / Mathf.Max(.001f, bounds.y));
            obj.transform.localScale = Vector3.one * Mathf.Min(1, scale);
        }

        void Entrance()
        {
            joinery.Box(pine, new(0, 3.49f, .285f), new(7.94f, .7f, .56f));
            joinery.Box(shadow, new(0, 3.93f, .35f), new(8, .14f, .7f));
            joinery.Box(pine, new(0, 3.82f, .33f), new(7.98f, .13f, .66f));
            joinery.Box(pine, new(0, 3.15f, .315f), new(7.96f, .12f, .63f));
            foreach (float y in new[] { 3.23f, 3.72f })
                joinery.Box(brass, new(0, y, .569f), new(7.86f, .022f, .024f));
            Sign("C L O C K M A K E R", new(1.64f, 3.47f, .58f), .36f, 3.87f);
            Sign("W A T C H E S", new(-2.35f, 3.47f, .58f), .33f, 2.66f);

            joinery.Box(pine, new(0, 1.56f, .06f), new(1.6f, 3.12f, .11f), true);
            joinery.Box(warm, new(0, 1.82f, .125f), new(1.18f, 1.45f, .04f));
            joinery.Box(warm, new(0, 2.88f, .125f), new(1.31f, .35f, .04f));
            Fanlight();
            for (int i = -1; i <= 1; i++)
                joinery.Box(pine, new(i * .3f, 1.82f, .16f), new(.037f, 1.48f, .056f));
            joinery.Box(pine, new(0, 2.15f, .16f), new(1.23f, .045f, .064f));
            joinery.Box(brass, new(0, .07f, .132f), new(1.31f, .12f, .025f));
            joinery.Box(brass, new(.645f, 1.03f, .16f), new(.067f, .39f, .09f));
            PoliceSeal();
            for (int side = -1; side <= 1; side += 2)
            {
                Panel(side * .314f, .56f, .137f, .54f, .72f);
                foreach (float x in new[] { .8f, 3.85f })
                {
                    joinery.Box(pine, new(side * x, 1.56f, .28f), new(.245f, 3.12f, .55f));
                    joinery.Box(shadow, new(side * x, 1.74f, .559f), new(.146f, 2.46f, .021f));
                    joinery.Box(pine, new(side * x, 1.74f, .576f), new(.109f, 2.39f, .029f));
                    joinery.Box(brass, new(side * x, 2.984f, .306f), new(.27f, .039f, .61f));
                    joinery.Box(pine, new(side * x, 3.05f, .317f), new(.296f, .105f, .63f));
                    Pier(side * x);
                }
            }
        }

        void Pier(float x)
        {
            Vector3 p = new(x, 0, .58f);
            Turn(pine, p, Vector3.up, 16, new(.135f, .02f), new(.135f, .24f),
                new(.103f, .29f), new(.121f, .32f), new(.118f, .38f), new(.082f, .445f),
                new(.069f, 2.61f), new(.101f, 2.67f), new(.089f, 2.72f), new(.152f, 2.91f),
                new(.15f, 2.96f), new(0, 2.96f));
            foreach (float h in new[] { .36f, 2.67f, 2.917f })
            {
                float r = h < 1 ? .125f : h < 2.8f ? .105f : .159f;
                Turn(brass, p+Vector3.up*h, Vector3.up, 20,
                    new(r-.015f,-.016f), new(r,0), new(r-.015f,.016f));
            }
            for (int i = -3; i <= 3; i++)
            {
                var ray = new Vector3(Mathf.Sin(i*.4f),0,Mathf.Cos(i*.4f));
                joinery.Rod(oak, p+ray*.081f+Vector3.up*.46f, p+ray*.069f+Vector3.up*2.6f, .012f, sides:6);
            }
            for (int s = -1; s <= 1; s+=2)
            {
                var centre = p + new Vector3(.083f*s,2.834f,.11f);
                var start = centre + Vector3.up*.072f;
                for (int j = 1; j <= 15; j++)
                {
                    var end = centre + new Vector3(s*Mathf.Sin(j*.52f),Mathf.Cos(j*.52f),0)*(.072f-.004f*j);
                    joinery.Rod(brass,start,end,.009f,sides:5);
                    start = end;
                }
            }
        }

        void PoliceSeal()
        {
            // Fold the intact paper strip from the door rail around the recessed jamb.
            joinery.Box(ivory, new(.55f, .985f, .12f), new(.12f, .074f, .012f));
            joinery.Box(ivory, new(.608f, .985f, .163f), new(.008f, .074f, .09f));
            joinery.Box(ivory, new(.642f, .985f, .209f), new(.074f, .074f, .008f));
            joinery.Box(ivory, new(.675f, .985f, .277f), new(.008f, .074f, .14f));
            Turn(wax, new(.55f, .985f, .125f), Vector3.forward, 20,
                new(.036f, 0), new(.033f, .012f), new(.025f, .012f), new(.023f, .008f), new(0, .008f));
            Turn(brass, new(.645f, 1.15f, .203f), Vector3.forward, 16,
                new(.021f, 0), new(.021f, .047f), new(.041f, .06f), new(.034f, .09f), new(0, .098f));
        }

        void Panel(float x, float y, float z, float width, float height)
        {
            joinery.Box(shadow, new(x, y, z), new(width, height, .03f));
            joinery.Box(brass, new(x, y, z + .014f), new(width - .044f, height - .044f, .02f));
            joinery.Box(pine, new(x, y, z + .025f), new(width - .061f, height - .061f, .016f));
        }

        void Display(int side)
        {
            float x = side * 2.325f;
            var barrier = gameObject.AddComponent<BoxCollider>();
            barrier.center = new(x, 1.55f, .305f);
            barrier.size = new(3.29f, 3.1f, .61f);
            joinery.Box(warm, new(x, 1.94f, .043f), new(2.85f, 2.36f, .071f));
            // Set the rear mouldings well behind the glazing to separate the
            // three recesses when looking uphill along the window.
            foreach (float offset in new[] { -1.37f, -.465f, .465f, 1.37f })
                joinery.Box(oak, new(x + offset, 1.96f, .11f), new(.065f, 2.26f, .074f));
            joinery.Box(oak, new(x, 2.58f, .12f), new(2.82f, .09f, .094f));
            joinery.Box(oak, new(x, 2.51f, .103f), new(2.82f, .052f, .058f));
            joinery.Box(pine, new(x, .382f, .259f), new(2.85f, .764f, .51f));
            joinery.Box(shadow, new(x, .08f, .29f), new(2.86f, .16f, .58f));
            joinery.Box(oak, new(x, .795f, .31f), new(2.87f, .09f, .62f));
            joinery.Box(brass, new(x, .768f, .617f), new(2.88f, .024f, .026f));
            for (int i = -1; i <= 1; i++)
            {
                float bay = x + .93f * i;
                Panel(bay, .46f, .524f, .86f, .49f);
                var rose = new Vector3(bay,.46f,.562f);
                Turn(oak,rose,Vector3.forward,24,new(.154f,0),new(.134f,.031f),new(.108f,.02f),new(0,.02f));
                for (int j = 0; j < 12; j++)
                {
                    var ray = Quaternion.AngleAxis(j*30,Vector3.forward) * Vector3.up;
                    Surface(brass).Stroke(rose+ray*.028f+Vector3.forward*.023f,
                        rose+ray*.099f+Vector3.forward*.023f, Vector3.forward, .011f);
                }
                if (i * side > 0) PendulumCase(bay, side < 0 ? 1.96f : 1.78f);
                else Mantel(bay, i == 0 ? .235f : .18f);
            }
            // One outward-facing pane per bay avoids blending both faces of a box.
            Surface(glass).Panel(new(x, 1.97f, .49f), Vector3.right * 1.41f, Vector3.up * 1.13f);
            foreach (float dx in new[] { -.465f, .465f })
                joinery.Box(pine, new(x + dx, 1.97f, .513f), new(.054f, 2.27f, .09f));
            joinery.Box(pine, new(x, 2.58f, .519f), new(2.86f, .067f, .105f));
            // Leaded diamonds sit outside the glass, clear of the ticket and sealed door.
            for (int i = -4; i <= 4; i++)
            {
                var p = new Vector3(x + i*.308f, 2.856f, .535f);
                foreach (int s in new[] {-1,1})
                {
                    var tip = p+Vector3.right*(s*.154f);
                    Surface(shadow).Stroke(p-Vector3.up*.233f,tip,Vector3.forward,.017f);
                    Surface(shadow).Stroke(tip,p+Vector3.up*.233f,Vector3.forward,.017f);
                }
                Turn(brass,p,Vector3.forward,10,new(.031f,0),new(.021f,.018f),new(0,.018f));
            }

            Gaslight(x);
            if (side > 0) RegulatorShelf(x);
            if (side < 0)
            {
                PocketWatch(x + .585f);
                Ticket(x + .93f, 1.89f, "CLOSED", .15f);
                Ticket(x, 1.85f, "No. 17 · Castle Market\nhandbell due at dawn.\nWedge tongue with\nfelt for carriage.", .056f);
            }
        }

        void RegulatorShelf(float x)
        {
            joinery.Box(oak, new(x-.44f,1.58f,.235f),new(1.76f,.04f,.29f));
            joinery.Box(brass,new(x-.44f,1.58f,.384f),new(1.76f,.015f,.013f));
            for (int i = -2; i <= 2; i++)
            {
                float at = x-.44f+i*.32f;
                if (i == 0) continue; // Behind the central mullion.
                float r = Mathf.Abs(i) == 1 ? .109f : .087f;
                var c = new Vector3(at,1.62f+r,.27f);
                joinery.Box(shadow,new(at,1.613f,.245f),new(.235f,.027f,.176f));
                Turn(oak,c,Vector3.forward,20,new(r+.013f,-.098f),new(r+.013f,.016f),new(0,.016f));
                Dial(c+Vector3.forward*.018f,Vector3.forward,r,false);
                Turn(brass,c+Vector3.up*(r+.01f),Vector3.up,12,new(.016f,0),new(.025f,.036f),new(0,.047f));
            }
        }

        void PocketWatch(float x)
        {
            joinery.Box(shadow, new(x,.846f,.385f), new(.14f,.012f,.10f));
            Vector3 c = new(x,.852f,.39f);
            Turn(brass, c, Vector3.up, 24, new(.026f,0), new(.027f,.006f), new(.023f,.009f), new(0,.007f));
            Turn(ivory, c, Vector3.up, 24, new(.022f,.009f), new(0,.009f));
            var hinge = c + new Vector3(0,.031f,-.029f);
            Turn(brass, hinge, Vector3.forward, 24, new(.026f,0), new(.027f,.004f), new(.022f,.005f), new(0,.001f));
            var pivot = c + Vector3.up*.01f;
            Surface(shadow).Stroke(pivot + Vector3.left*.012f, pivot, Vector3.up, .002f);
            Surface(shadow).Stroke(pivot, pivot + Vector3.forward*.019f, Vector3.up, .001f);
        }

        void Ticket(float x, float y, string title, float height)
        {
            joinery.Box(brass, new(x, y, .435f), new(.826f, .294f, .016f));
            joinery.Box(shadow, new(x, y, .446f), new(.797f, .264f, .012f));
            Sign(title, new(x, y, .458f), height, .75f, .238f);
            foreach (float dx in new[] { -.33f, .33f })
                joinery.Box(brass, new(x + dx, (2.58f + y) / 2, .43f), new(.009f, 2.58f - y, .009f));
        }

        void Fanlight()
        {
            foreach (int s in new[] { -1, 1 })
            {
                joinery.Box(pine, new(0, 2.88f+s*.165f, .152f),
                    new(1.34f, .04f, .078f));
                joinery.Box(pine, new(s*.65f, 2.88f, .152f),
                    new(.04f, .29f, .078f));
            }
            var hub = new Vector3(0, 2.735f, .154f);
            var n = Vector3.forward;
            var iron = Surface(shadow);
            var last = hub + Vector3.right*.635f;
            for (int i = 1; i <= 16; i++)
            {
                float a = i * Mathf.PI / 16f;
                var p = hub + new Vector3(.635f*Mathf.Cos(a), .295f*Mathf.Sin(a), 0);
                iron.Stroke(last, p, n, .023f);
                if (i % 2 == 0 && i < 16)
                    iron.Stroke(hub+n*.002f, p+n*.002f, n, .016f);
                last = p;
            }
            Turn(brass, hub, n, 12, new(.051f, 0), new(.039f, .043f),
                new(.024f, .052f), new(0, .055f));
        }

        void Gaslight(float x)
        {
            joinery.Box(brass, new(x, 2.84f, .294f), new(.025f, .55f, .025f));
            var centre = new Vector3(x, 2.36f, .294f);
            Turn(brass, centre, Vector3.up, 16, new(.16f, .132f), new(.07f, .204f), new(.07f, .226f));
            Turn(flame, centre, Vector3.up, 16, new(0, -.147f), new(.095f, -.12f),
                new(.14f, -.055f), new(.143f, .035f), new(.109f, .135f));
            Turn(brass, centre, Vector3.up, 16, new(.137f, .111f), new(.162f, .134f));
        }

        void Mantel(float x, float radius)
        {
            var c = new Vector3(x, .985f + radius, .31f);
            joinery.Box(oak, new(x, .885f, .26f), new(2.86f * radius, .09f, .32f));
            joinery.Box(brass, new(x, .938f, .26f), new(2.55f * radius, .018f, .298f));
            joinery.Box(oak, new(x, (c.y + .94f) * .5f, .25f), new(radius * 2, c.y - .94f, .24f));
            Turn(oak, c, Vector3.forward, 24, new(radius, -.176f), new(radius, .064f), new(0, .064f));
            Dial(c + Vector3.forward * .067f, Vector3.forward, radius * .89f, false);
        }

        void PendulumCase(float x, float dialHeight)
        {
            float height = dialHeight - .84f;
            joinery.Box(oak, new(x, .84f + height / 2, .212f), new(.49f, height, .24f));
            joinery.Box(oak, new(x, .893f, .232f), new(.62f, .106f, .31f));
            joinery.Box(shadow, new(x, 1.237f, .336f), new(.33f, .535f, .018f));
            joinery.Box(brass, new(x, 1.348f, .36f), new(.017f, .399f, .018f));
            Turn(brass, new(x, 1.145f, .369f), Vector3.forward, 24,
                new(.105f, -.008f), new(.095f, .01f), new(0, .026f));
            var head = new Vector3(x, dialHeight, .306f);
            Turn(oak, head, Vector3.forward, 32, new(.278f, -.208f), new(.278f, .059f), new(0, .059f));
            Dial(head + Vector3.forward * .064f, Vector3.forward, .245f, false);
        }

        void ProjectingClock()
        {
            var c = new Vector3(-.8f, 2.87f, 1.055f);
            joinery.Box(shadow, new(-.8f, 3.495f, .601f), new(.16f, .71f, .086f));
            joinery.Box(shadow, new(-.8f, 3.68f, 1.016f), new(.072f, .062f, .92f));
            joinery.Box(brass, new(-.8f, 3.46f, c.z), new(.082f, .40f, .082f));
            joinery.Box(shadow, new(-.8f, 3.447f, .78f), new(.049f, .48f, .049f), pitch: 45);
            for (int i = 0; i < 2; i++)
            {
                var origin = new Vector3(-.8f, 3.546f, .92f + i * .36f);
                Vector3 previous = origin + Vector3.up * .129f;
                for (int j = 1; j <= 20; j++)
                {
                    float a = j * .43f;
                    var next = origin + new Vector3(0, Mathf.Cos(a), Mathf.Sin(a)) * (.129f - j * .005f);
                    var delta = next - previous;
                    joinery.Box(shadow, (previous + next) * .5f, new(.029f, delta.magnitude + .008f, .021f),
                        pitch: Mathf.Atan2(delta.z, delta.y) * Mathf.Rad2Deg);
                    previous = next;
                }
            }
            var guard = gameObject.AddComponent<BoxCollider>();
            guard.center = new(-.8f, 3.06f, 1.05f);
            guard.size = new(.26f, 1.25f, .87f);
            Turn(shadow, c, Vector3.right, 64, new(.418f, -.085f), new(.432f, -.061f),
                new(.432f, .061f), new(.418f, .085f));
            foreach (var normal in new[] { Vector3.right, Vector3.left })
                Dial(c + normal * .084f, normal, .42f, true);
        }

        // Both faces are read from outside. A fixed dawn time carries no case evidence.
        void Dial(Vector3 c, Vector3 n, float r, bool large)
        {
            int sides = large ? 64 : 24;
            Turn(brass, c, n, sides, new(r, 0), new(r, .01f), new(.95f*r, .021f), new(.89f*r, .021f),
                new(.87f*r, .01f));
            Turn(ivory, c, n, sides, new(.88f*r, .012f), new(0, .012f));
            var right = Vector3.Cross(n, Vector3.up);
            Vector3 Radial(float degrees)
            {
                float a = degrees * Mathf.Deg2Rad;
                return Vector3.up * Mathf.Cos(a) + right * Mathf.Sin(a);
            }
            int marks = large ? 60 : 12;
            var ink = Surface(shadow);
            var face = c + n * .014f;
            for (int i = 0; i < marks; i++)
            {
                float a = i * (360f / marks);
                var up = Radial(a);
                bool major = !large || i % 5 == 0;
                ink.Stroke(face + up * (.83f*r), face + up * ((major ? .747f : .795f)*r),
                    n, r * (major ? .025f : .01f));
                if (large && major) Numeral(face + up * (.615f*r), n, up, Radial(a+90), i / 5);
            }
            ink.Stroke(face - Radial(30) * (.15f*r), face + Radial(30) * (.73f*r), n, r * .033f);
            face += n * .001f;
            ink.Stroke(face - Radial(182.5f) * (.1f*r), face + Radial(182.5f) * (.47f*r), n, r * .056f);
            Turn(brass, c, n, 12, new(.068f*r, .013f), new(.068f*r, .025f), new(0, .025f));
        }

        static readonly string[] Hours = { "XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI" };

        void Numeral(Vector3 centre, Vector3 n, Vector3 up, Vector3 right, int hour)
        {
            var ink = Surface(shadow);
            string word = Hours[hour];
            for (int i = 0; i < word.Length; i++)
            {
                var p = centre + right * ((i - (word.Length - 1) * .5f) * .027f);
                var top = p + up * .038f;
                var foot = p - up * .038f;
                var dx = right * .011f;
                if (word[i] == 'I') ink.Stroke(top, foot, n, .007f);
                else
                {
                    var spread = word[i] == 'X' ? dx : Vector3.zero;
                    ink.Stroke(top - dx, foot + spread, n, .006f);
                    ink.Stroke(top + dx, foot - spread, n, .006f);
                }
            }
        }

        Detail Surface(Material m)
        {
            if (!details.TryGetValue(m, out var group)) details[m] = group = new Detail();
            return group;
        }

        // Revolve a radius/axial-distance profile. Zero-radius ends use triangle fans.
        void Turn(Material m, Vector3 centre, Vector3 axis, int count, params Vector2[] profile)
        {
            var surface = Surface(m);
            var rotation = Quaternion.FromToRotation(Vector3.forward, axis);
            Vector3 Ray(int i)
            {
                float a = (i % count) * 2 * Mathf.PI / count;
                return rotation * new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0);
            }
            for (int i = 0; i < count; i++)
            {
                Vector3 u = Ray(i), v = Ray(i+1);
                for (int j = 1; j < profile.Length; j++)
                {
                    Vector2 a = profile[j-1], b = profile[j];
                    Vector3 start = centre + axis * a.y, end = centre + axis * b.y;
                    if (a.x > 0) surface.Triangle(start + u*a.x, start + v*a.x, end + v*b.x);
                    if (b.x > 0) surface.Triangle(start + u*a.x, end + v*b.x, end + u*b.x);
                }
            }
        }

        // The untextured castings, enamel and dial marks share one mesh per finish.
        sealed class Detail
        {
            readonly List<Vector3> points = new();
            readonly List<int> indices = new();

            public void Triangle(Vector3 a, Vector3 b, Vector3 c)
            {
                int i = points.Count;
                points.Add(a); points.Add(b); points.Add(c);
                indices.Add(i); indices.Add(i+1); indices.Add(i+2);
            }

            public void Panel(Vector3 c, Vector3 u, Vector3 v)
            {
                Triangle(c-u-v, c+u-v, c+u+v);
                Triangle(c-u-v, c+u+v, c-u+v);
            }

            public void Stroke(Vector3 a, Vector3 b, Vector3 n, float width)
            {
                Panel((a+b)*.5f, (b-a)*.5f, Vector3.Cross(n, b-a).normalized * (width*.5f));
            }

            public Mesh MakeMesh(string label)
            {
                var mesh = new Mesh { name = "Clockmaker / " + label };
                mesh.SetVertices(points);
                mesh.SetTriangles(indices, 0);
                mesh.RecalculateNormals();
                return mesh;
            }
        }
    }
}
