using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        readonly Material pane;

        void Shopfront(int side, int z, float y, int seed)
        {
            Material paint = seed % 3 == 1 ? wine : pine;
            void Cut(Material m, float x, float h, float at, float depth, float height, float span)
                => g.Box(m, new(side * x, y + h, z + at), new(depth, height, span));

            // Some addresses are private stairs. Split the wider commercial fronts around a recessed entry.
            if (z == 10 && side < 0)
            {
                // A recessed produce shop leaves working space behind the counter.
                foreach (int sign in new[] { -1, 1 })
                {
                    Cut(pine, 4.79f, 3.41f, sign*2, .48f, .65f, 4);
                    Cut(sandstone, 4.73f, 3.82f, sign*2, .69f, .18f, 4);
                    float recess = sign < 0 ? .86f : 0;
                    Cut(iron, 4.956f + recess, 1.54f, sign*2.4f, .095f, 2.85f, 2.72f);
                    for (int board = -6; board <= 6; board++)
                        Cut(boards, 4.883f + recess, 1.54f, sign*2.4f + board*.2f, .08f, 2.83f, .192f);
                    for (int rail = 0; rail < 3; rail++)
                    {
                        float height = sign < 0 && rail == 1 ? 1.9f : .46f + rail*1.07f;
                        Cut(pine, 4.83f + recess, height, sign*2.4f, .11f, .146f, 2.67f);
                    }
                }
            }
            else if (z != 2 && seed % 3 == 0)
            {
                for (int i = -1; i <= 1; i++)
                {
                    if (i == 0) continue;
                    Sash(side, z + i * 2.39f, y + 2.04f, false, .28f, true);
                    for (int bar = -3; bar <= 3; bar++)
                        Cut(iron, 4.55f, 1.43f, i * 2.39f + bar * .18f, .028f, .86f, .029f);
                    Cut(iron, 4.55f, 1.84f, i * 2.39f, .064f, .061f, 1.25f);
                }
                Cut(ashlar, 4.87f, 3.18f, 0, .57f, .24f, 2.27f);
                Cut(ashlar, 4.86f, .25f, 0, .32f, .92f, 8);
            }
            else
            {
                Cut(paint, 4.79f, 3.41f, 0, .48f, .65f, 7.96f);
                Cut(iron, 4.67f, 3.87f, 0, .76f, .12f, 8);
                Cut(paint, 4.57f, 3.75f, 0, .45f, .16f, 7.98f);
                Cut(brass, 4.51f, 3.19f, 0, .1f, .044f, 7.9f);
                Cut(brass, 4.51f, 3.65f, 0, .1f, .028f, 7.9f);
                for (int end = -1; end <= 1; end += 2)
                {
                    float bay = end * 2.36f;
                    bool books = z == 2 && side < 0;
                    Cut(iron, 4.95f, 1.81f, bay, .095f, 2.58f, 2.76f);
                    if (books)
                    {
                        Cut(boards, 4.88f, 1.26f, bay, .05f, 1.12f, 2.68f);
                        Cut(render, 4.88f, 2.46f, bay, .05f, 1.28f, 2.68f);
                        Books(y, z + bay);
                        BookArch(y, z + bay);
                    }
                    else
                    {
                        Cut(seed % 2 == 0 ? warm : glass, 4.88f, 1.91f, bay, .05f, 2.36f, 2.68f);
                        if (seed % 2 == 0) Bottles(side, y, z + bay);
                    }
                    Cut(pane, 4.53f, 1.84f, bay, .009f, 2.39f, 2.74f);
                    Cut(paint, 4.72f, .17f, bay, .57f, .92f, 2.92f);
                    Cut(paint, 4.63f, .64f, bay, .69f, .12f, 2.94f);
                    Cut(brass, 4.34f, .56f, bay, .055f, .045f, 2.88f);
                    for (int j = -1; j <= 1; j++)
                    {
                        Cut(iron, 4.425f, .29f, bay + j * .88f, .05f, .39f, .81f);
                        Cut(paint, 4.394f, .29f, bay + j * .88f, .043f, .30f, .72f);
                    }
                    int subdivisions = books ? 1 : seed % 2 == 0 ? 3 : 4;
                    for (int j = 1; j < subdivisions; j++)
                        Cut(paint, 4.49f, 1.89f, bay - 1.37f + j * 2.74f / subdivisions, .108f, 2.42f, .057f);
                    if (!books) Cut(paint, 4.47f, 2.62f, bay, .14f, .09f, 2.76f);
                    for (int j = -3; !books && j <= 3; j++)
                        Cut(brass, 4.48f, 2.87f, bay + j * .34f, .026f, .41f, .021f);
                    bool byStall = books && end > 0;
                    g.Barrier(new(side * 4.72f, y + 1.45f, z + bay), new(.64f, 3.4f, byStall ? 3.03f : 3.21f), Quaternion.identity);
                    foreach (float column in new[] { end * .91f, end * (byStall ? 3.72f : 3.82f) })
                    {
                        Cut(paint, 4.72f, 1.57f, column, .57f, 3.23f, .286f);
                        Cut(paint, 4.405f, 1.64f, column, .095f, 2.51f, .14f);
                        Cut(brass, 4.35f, 1.65f, column, .022f, 2.4f, .026f);
                        Cut(paint, 4.65f, 3.046f, column, .702f, .21f, .428f);
                        Cut(brass, 4.615f, 2.919f, column, .601f, .05f, .337f);
                    }
                }
            }
            Cut(iron, 4.94f, 1.55f, 0, .15f, 3.1f, 1.64f);
            Cut(paint, 4.84f, 1.44f, 0, .11f, 2.79f, 1.29f);
            Cut(glass, 4.77f, 2.04f, 0, .04f, 1.19f, 1.06f);
            Cut(warm, 4.81f, 2.94f, 0, .16f, .25f, 1.28f);
            for (int s = -1; s <= 1; s += 2)
            {
                Cut(ashlar, 4.72f, 1.49f, s * .733f, .54f, 3.12f, .157f);
                Cut(iron, 4.77f, .785f, s * .276f, .044f, .93f, .489f);
                Cut(paint, 4.74f, .785f, s * .276f, .046f, .84f, .404f);
                Cut(paint, 4.715f, 2.06f, s * .189f, .065f, 1.28f, .041f);
            }
            Cut(brass, 4.679f, 1.19f, .439f, .103f, .21f, .052f);
            g.Box(ashlar, new(side * 4.68f, y - .097f, z), new(.67f, .5f, 1.67f), true);
        }

        void BookArch(float y, float z)
        {
            const float spring = 1.82f, radius = 1.25f;
            Vector3 At(float a, float r) => new(-4.39f, y + spring + r*Mathf.Cos(a), z + r*Mathf.Sin(a));
            for (int i = -10; i <= 10; i++)
            {
                float a = i * Mathf.PI / 21;
                float h = spring + radius * Mathf.Cos(a);
                float width = 2 * radius * Mathf.Sin(Mathf.PI / 42) * Mathf.Cos(a);
                g.Box(pine, new(-4.47f, y + (h+3.12f)/2, z + radius*Mathf.Sin(a)),
                    new(.097f, 3.12f-h, width+.012f));
                g.Box(i == 0 ? frame : sandstone, At(a, radius), new(.29f, i == 0 ? .39f : .213f, .19f),
                    pitch:a * Mathf.Rad2Deg);
                float da = Mathf.PI / 42;
                g.Rod(brass, At(a-da,1.12f), At(a+da,1.12f), .025f, sides:6);
                if (i % 3 == 0) g.Rod(iron, At(a,0), At(a,1.12f), .009f, sides:5);
            }
            g.Box(timber, new(-4.42f,y+spring,z), new(.19f,.085f,2.58f));
            g.Box(wine, new(-4.47f,y+1.24f,z), new(.10f,1.08f,.052f));
            foreach (int s in new[] {-1,1})
            {
                g.Box(sandstone,new(-4.39f,y+1.25f,z+s*radius),new(.29f,1.15f,.21f));
                // Small shaded pendants behind the fanlight leave the plaster visible between the leads.
                Vector3 lamp = new(-4.71f, y+2.55f, z+s*.19f);
                g.Rod(brass, lamp + Vector3.up*.1f, lamp + Vector3.up*.56f, .009f);
                g.Rod(brass, lamp + Vector3.up*.068f, lamp + Vector3.up*.13f, .119f, .035f, 10);
                g.Rod(warm, lamp - Vector3.up*.056f, lamp + Vector3.up*.068f, .046f, .079f, 10);
            }
        }

        void Books(float y, float z)
        {
            Material[] bindings = { wine, pine, slate, frame, iron };
            // Keep the shelves below the transom and leave the central stile clear.
            for (int row = 0; row < 3; row++)
            {
                float h = y + .745f + row * .352f;
                g.Box(pine, new(-4.7f, h, z), new(.29f, .044f, 2.26f));
                for (int j = -12; j <= 12; j++)
                {
                    if (j == 0) continue;
                    float height = .203f + ((j + 12) * 7 + row * 3) % 11 * .008f;
                    float at = z + j * .089f + Mathf.Sign(j) * .012f;
                    g.Box(bindings[(j * 3 + 45 + row) % bindings.Length],
                        new(-4.68f, h + .022f + height / 2, at), new(.198f, height, .082f));
                    g.Box(brass, new(-4.576f, h + height * .81f, at), new(.009f, .017f, .064f), detail:true);
                }
            }
        }

        void Bottles(int side, float y, float z)
        {
            for (int row = 0; row < 2; row++)
            {
                float h = y + .84f + row * .64f;
                g.Box(pine, new(side * 4.72f, h, z), new(.32f, .049f, 2.71f));
                for (int j = -4; j <= 4; j++)
                {
                    var p = new Vector3(side * 4.69f, h + .025f, z + j * .285f);
                    var shoulder = p + Vector3.up * (.21f + .036f * ((j + 5 + row) % 4));
                    var finish = (j + row) % 2 == 0 ? pine : wine;
                    g.Rod(finish, p, shoulder, .079f, detail:true);
                    g.Rod(finish, shoulder, shoulder + Vector3.up * .07f, .079f, .029f, detail:true);
                    g.Rod(brass, shoulder + Vector3.up * .07f, shoulder + Vector3.up * .15f, .031f, detail:true);
                }
            }
        }

        void Signs(Transform root)
        {
            Sign(-1, 2, "B O O K S    &    P R I N T S");
            Sign(-1, 10, "F R U I T E R E R", -2);
            Sign(-1, 26, "W I N E S    &    S P I R I T S");
            Sign(1, 26, "W.   F R A S E R     ·     T A I L O R");
            void Sign(int side, int z, string text, int along = 0)
            {
                var label = new GameObject(text).AddComponent<TextMesh>();
                label.transform.SetParent(root, false);
                float at = z + along;
                float turn = Mathf.Atan(BellGeometry.Front(at + .5f) - BellGeometry.Front(at - .5f));
                label.transform.localPosition = new Vector3(side * 4.50f + BellGeometry.Front(at), Height(z) + 3.535f, at);
                label.transform.localRotation = Quaternion.Euler(0, side * 90 + turn*Mathf.Rad2Deg, 0);
                label.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                label.anchor = TextAnchor.MiddleCenter;
                label.fontSize = 64;
                label.characterSize = .047f;
                label.text = text;
                var renderer = label.GetComponent<MeshRenderer>();
                renderer.sharedMaterial = lettering;
                lettering.mainTexture = label.font.material.mainTexture;
                renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }
    }
}
