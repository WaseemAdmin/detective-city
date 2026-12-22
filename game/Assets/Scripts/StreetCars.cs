using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetCars
    {
        const string Dark = "Enamel", Metal = "Nickel", Rubber = "Tyre";
        readonly StreetCoachwork body = new();
        readonly string paint;

        StreetCars(string colour) => paint = colour;

        public static void Park(StreetScene street, float x, float z, bool saloon)
        {
            var origin = new Vector3(x, -.14f, z);
            var root = new GameObject(saloon ? "Town saloon" : "Doctor's coupe").transform;
            root.SetParent(street.transform, false);
            root.SetPositionAndRotation(origin, Quaternion.Euler(0, x < -7 || z == -4 ? 180 : 0, 0));
            var car = new StreetCars(saloon ? (x < -7 ? "Enamel" : "Claret") : z < 0 ? "Ochre" : "GalleryGreen");
            car.Build(saloon);
            car.body.Fit(street, root);
            var rail = new GameObject("Window beltline").transform;
            rail.SetParent(root, false);
            rail.localPosition = new Vector3(0, 1.207f, saloon ? -.56f : -.26f);
            PeriodCabin.Mount(rail, street.CabinFittings, street.Finish(car.paint),
                street.Finish(Metal), street.Finish(Rubber), 1.4f, saloon ? 2.32f : 1.72f);
            street.Barrier(origin + Vector3.up * .9f, new(1.99f, 1.87f, 4.22f));
            Contact(street, origin, new(3.3f,6,1), .83f);
            foreach (int side in new[] { -1, 1 })
            foreach (int end in new[] { -1, 1 })
                Contact(street, origin + new Vector3(side*.798f,0,end*1.34f),new(.66f,1.03f,1),.77f);
        }

        void Build(bool saloon)
        {
            body.Panel(Dark, new(0,.42f,0), new(1.22f,.2f,3.88f), .08f);
            body.Panel(paint, new(0,.79f,-.57f), new(1.49f,.81f,2.48f), .16f);
            body.Panel(paint, new(0,.845f,1.16f), new(.99f,.76f,1.34f), .195f);
            body.Panel(Metal, new(0,1.23f,1.16f), new(.022f,.024f,1.33f));
            StreetCabin.Build(body, saloon);
            foreach (int side in new[] { -1, 1 }) Side(side, saloon);
            body.Panel(Metal,new(0,1.14f,1.72f),new(.88f,.026f,.028f));
            body.Panel(Dark,new(0,.434f,2.084f),new(.49f,.146f,.035f));
            for (int i=-2;i<=2;i++)
                body.Panel("Ivory",new(i*.073f,.434f,2.104f),new(.024f,.068f,.006f));
            Grille();
            Wheel(new(0,.86f,-1.89f), Vector3.back);
        }

        void Side(int s, bool saloon)
        {
            body.Panel(Dark, new(.786f*s,.36f,0), new(.38f,.088f,2.25f), .037f);
            body.Panel(Metal, new(.978f*s,.356f,0), new(.022f,.037f,2.25f));
            body.Panel(Metal, new(.743f*s,1.104f,-.55f), new(.025f,.025f,2.25f));
            for (int i=0; i<(saloon ? 2 : 1); i++)
            {
                float z = saloon ? -.062f - i*1.01f : -.26f;
                float width = saloon ? .92f : 1.28f;
                body.Panel(paint, new(.734f*s,.79f,z), new(.044f,.58f,width), .02f);
                body.Panel(Metal, new(.768f*s,1.018f,z-width*.33f), new(.042f,.029f,.145f));
            }
            for (int i=0;i<11;i++)
                body.Panel(Dark, new(.496f*s,.93f,.78f+i*.065f), new(.023f,.25f,.024f), .01f, -8);
            foreach (float axle in new[] { -1.34f, 1.34f })
            {
                Vector3 hub = new(.798f*s,.389f,axle);
                Wheel(hub, Vector3.right*s);
                body.Ring(Dark, hub, Vector3.right, .467f,.042f,.19f,true);
                body.Ring(Dark, hub + s*.172f*Vector3.right,Vector3.right,.453f,.024f,.019f,true);
            }
            var lamp = new Vector3(.605f*s,.91f,1.646f);
            body.Rod(Metal, lamp-Vector3.forward*.15f, lamp,.15f,28);
            body.Rod("Nickel", lamp, lamp+Vector3.forward*.024f,.13f,28);
            for (int i=-5; i<=5; i++)
            {
                float x = i*.021f;
                float y = Mathf.Sqrt(.0156f-x*x);
                body.Rod("Ivory",lamp+new Vector3(x,-y,.025f), lamp+new Vector3(x,y,.025f),.005f,5);
            }
            body.Ring(Metal, lamp+Vector3.forward*.015f,Vector3.forward,.14f,.016f,.019f);
            body.Rod(Metal, lamp, lamp-Vector3.up*.39f,.022f);
        }

        void Wheel(Vector3 hub, Vector3 axis)
        {
            body.Ring(Rubber, hub, axis, .31f,.08f,.098f);
            body.Ring("Ivory", hub+axis*.076f, axis,.292f,.028f,.022f);
            body.Ring(Metal, hub, axis,.235f,.021f,.081f);
            body.Rod(Dark, hub-axis*.065f,hub,.226f,32);
            for (int i=0;i<24;i++)
                body.Rod(Metal,hub+axis*.069f,hub+axis*.04f+
                    Quaternion.AngleAxis(15*i,axis)*Vector3.up*.232f,.006f,5);
            body.Rod(Metal,hub,hub+axis*.106f,.099f,24);
            body.Rod(paint,hub+axis*.105f,hub+axis*.113f,.063f,24);
        }

        void Grille()
        {
            body.Panel(Metal,new(0,.86f,1.824f),new(.873f,.781f,.15f),.071f);
            body.Panel(Rubber,new(0,.86f,1.9f),new(.758f,.67f,.04f));
            for(int i=-11;i<=11;i++)
                body.Panel(Metal,new(i*.031f,.86f,1.923f),new(.012f,.63f,.014f));
            body.Panel("Brass",new(0,1.144f,1.935f),new(.115f,.07f,.028f));
            body.Rod(Metal,new(0,1.22f,1.81f),new(0,1.31f,1.81f),.036f);
            foreach(float z in new[]{-2.025f,2.025f})
            {
                body.Panel(Metal,new(0,.383f,z),new(1.83f,.089f,.11f),.044f);
                foreach(int side in new[]{-1,1})
                    body.Panel(Dark,new(side*.51f,.39f,z*.933f),new(.091f,.083f,.34f));
            }
        }

        static void Contact(StreetScene street, Vector3 ground, Vector3 size, float opacity)
        {
            var quad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            quad.GetComponent<Collider>().enabled = false;
            quad.transform.SetParent(street.transform,false);
            quad.transform.SetPositionAndRotation(ground+Vector3.up*.006f, Quaternion.Euler(90,0,0));
            quad.transform.localScale = size;
            var shadow = quad.GetComponent<MeshRenderer>();
            shadow.sharedMaterial = street.Finish("FootContact");
            shadow.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var tint = new MaterialPropertyBlock();
            tint.SetColor("_BaseColor",new Color(.018f,.014f,.011f,opacity));
            shadow.SetPropertyBlock(tint);
        }
    }
}
