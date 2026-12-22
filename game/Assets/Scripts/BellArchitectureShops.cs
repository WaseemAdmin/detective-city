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
            if (z != 2 && seed % 3 == 0)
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
                    Cut(books || seed % 2 == 0 ? warm : glass, 4.88f, 1.91f, bay, .05f, 2.36f, 2.68f);
                    if (books) Books(y, z + bay);
                    else if (seed % 2 == 0) Bottles(side, y, z + bay);
                    Cut(pane, 4.53f, 1.84f, bay, .009f, 2.39f, 2.74f);
                    Cut(paint, 4.72f, .17f, bay, .57f, .92f, 2.92f);
                    Cut(paint, 4.63f, .64f, bay, .69f, .12f, 2.94f);
                    Cut(brass, 4.34f, .56f, bay, .055f, .045f, 2.88f);
                    for (int j = -1; j <= 1; j++)
                    {
                        Cut(iron, 4.425f, .29f, bay + j * .88f, .05f, .39f, .81f);
                        Cut(paint, 4.394f, .29f, bay + j * .88f, .043f, .30f, .72f);
                    }
                    int subdivisions = seed % 2 == 0 ? 3 : 4;
                    for (int j = 1; j < subdivisions; j++)
                        Cut(paint, 4.49f, 1.89f, bay - 1.37f + j * 2.74f / subdivisions, .108f, 2.42f, .057f);
                    Cut(paint, 4.47f, 2.62f, bay, .14f, .09f, 2.76f);
                    for (int j = -3; j <= 3; j++)
                        Cut(brass, 4.48f, 2.87f, bay + j * .34f, .026f, .41f, .021f);
                    g.Barrier(new(side * 4.72f, y + 1.45f, z + bay), new(.64f, 3.4f, 3.21f), Quaternion.identity);
                    foreach (float column in new[] { end * .91f, end * 3.82f })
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

        void Books(float y, float z)
        {
            Material[] bindings = { wine, pine, slate, frame, iron };
            for (int row = 0; row < 4; row++)
            {
                float h = y + .745f + row * .459f;
                g.Box(pine, new(-4.72f, h, z), new(.32f, .044f, 2.73f));
                for (int j = -14; j <= 14; j++)
                {
                    float height = .215f + ((j + 14) * 7 + row * 3) % 11 * .016f;
                    float at = z + j * .089f;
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
            Sign(-1, 10, "A P O T H E C A R Y");
            Sign(-1, 26, "W I N E S    &    S P I R I T S");
            Sign(1, 26, "W.   F R A S E R     ·     T A I L O R");
            void Sign(int side, int z, string text)
            {
                var label = new GameObject(text).AddComponent<TextMesh>();
                label.transform.SetParent(root, false);
                label.transform.localPosition = new Vector3(side * 4.51f, Height(z) + 3.535f, z);
                label.transform.localRotation = Quaternion.Euler(0, side * 90, 0);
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
