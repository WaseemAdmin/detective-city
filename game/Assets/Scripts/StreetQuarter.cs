using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetQuarter
    {
        const string Stone = "sandstone_blocks_05", Wood = "weathered_brown_planks";
        readonly StreetScene s;

        public StreetQuarter(StreetScene street) => s = street;

        public void Build()
        {
            for (int row = 0; row < 5; row++)
            {
                float z = -16 + 10 * row;
                Tenement(z, row);
            }
            Gate(34, -1);
            Gate(-27, 1);
            Belfry(new(-10, 0, 36));
            for (int z = -15; z < 29; z += 14) Cable(z);
        }

        void Tenement(float z, int row)
        {
            int floors = row % 3 == 0 ? 4 : row == 1 ? 2 : 3;
            float height = 4.1f + 3.05f * floors;
            s.Box("Masonry", new(-20, height * .5f, z), new(6, height, 10), false, 3.4f);
            if (row == 1 || row == 3)
                s.Box("OchrePlaster", new(-16.988f, (height + 4) * .5f, z), new(.05f, height - 4, 9.99f));
            foreach (float y in new[] { .33f, 3.83f, 4.1f, height-.26f, height })
                s.Box(Stone, new(-16.96f, y, z), new(.46f, y < 1 ? .66f : .19f, 10));
            for (int bay = -1; bay <= 1; bay++)
            {
                float at = z + 3.18f * bay;
                Door(at, bay == 0 ? Wood : (row % 2 == 1 ? "GalleryGreen" : "GalleryRed"));
                for (int floor = 0; floor < floors; floor++)
                {
                    float y = floor * 3.05f + 4.32f;
                    if ((bay == 0 && floor == 0) || (bay != 0 && floor == 1 && row % 2 == 0))
                        StreetGallery.Mount(s, at, y, 2.76f, true);
                    else Window(at, y, (bay + floor + row) % 3 == 0 ? "GalleryRed" : "GalleryGreen");
                }
            }
            for (float h = .55f; h < height; h += .6f)
                s.Box(Stone, new(-16.88f, h, z - 4.85f), new(.36f,.56f,.46f));
        }

        void Window(float z, float y, string paint)
        {
            s.Box("Window", new(-16.93f, y+1.26f,z), new(.18f,1.87f,1.25f));
            foreach (int side in new[] { -1, 1 })
            {
                s.Box(Stone,new(-16.86f,y+1.25f,z+side*.7f),new(.28f,2,.15f));
                s.Box(paint,new(-16.76f,y+1.26f,z+side*1.06f),new(.11f,1.88f,.52f));
                for (int strap = -1; strap <= 1; strap++)
                    s.Box("Iron",new(-16.69f,y+1.25f+.71f*strap,z+side*1.06f),new(.045f,.05f,.47f));
            }
            s.Box("Ivory",new(-16.827f,y+1.28f,z),new(.048f,1.86f,.05f));
            s.Box("Ivory",new(-16.823f,y+1.5f,z),new(.048f,.056f,1.27f));
            foreach (float rise in new[] { .26f, 2.27f })
                s.Box(Stone,new(-16.86f,y+rise,z),new(.57f,.18f,1.79f));
        }

        void Door(float z, string paint)
        {
            s.Box(Wood,new(-16.9f,1.37f,z),new(.25f,2.74f,1.96f));
            for (int side = -1; side <= 1; side += 2)
            {
                float center = z + side * .48f;
                s.Box(paint, new(-16.76f,1.35f,center),new(.12f,2.57f,.91f));
                s.Box(Stone,new(-16.81f,1.29f,z+side*1.09f),new(.42f,2.6f,.29f));
                foreach (float y in new[] { .59f,1.4f,2.21f })
                    s.Box(paint,new(-16.67f,y,center),new(.085f,.68f,.74f));
                s.Box("Brass",new(-16.58f,1.17f,z+side*.135f),new(.08f,.13f,.075f));
            }
            for (int i=0; i<13; i++)
            {
                float a = (i+.5f)*Mathf.PI/13;
                s.Box(Stone,new(-16.8f,2.58f+1.05f*Mathf.Sin(a),z+1.05f*Mathf.Cos(a)),
                    new(.45f,i==6 ? .43f : .29f,.269f)).localRotation = Quaternion.Euler(90-a*Mathf.Rad2Deg,0,0);
            }
        }

        void Gate(float z, int direction)
        {
            const float center = -6;
            for(int i=0;i<21;i++)
            {
                float a = (i+.5f)*Mathf.PI/21;
                var segment = s.Box(Stone,new(center+4.42f*Mathf.Cos(a),4+4.42f*Mathf.Sin(a),z),
                    new(i==10 ? 1.42f : .97f,.714f,3.1f));
                segment.rotation = Quaternion.Euler(0,0,a*Mathf.Rad2Deg);
            }
            // Infill the spandrels just behind the projecting arch stones.
            for (int i = 0; i < 32; i++)
            {
                float dx = (i - 15.5f) * .25f;
                float bottom = 4 + Mathf.Sqrt(4.32f * 4.32f - dx * dx);
                s.Box(Stone, new(center + dx, (bottom + 8.65f) * .5f, z),
                    new(.251f, 8.65f - bottom, 2.96f));
            }
            foreach(int side in new[]{-1,1})
            {
                s.Box("Masonry",new(center+side*10,4.65f,z),new(12,9.3f,3),false,3);
                for (int j=0;j<10;j++)
                    s.Box(Stone,new(center+side*4.49f,.21f+j*.41f,z),new(1.22f,.39f,3.48f));
                foreach(float x in new[]{6.2f,9.3f,12.4f})
                    s.Box("Iron",new(center+side*x,6.2f,z+1.53f*direction),new(.45f,1.83f,.16f));
            }
            s.Box(Stone,new(center,9.07f,z),new(32,1.06f,3.37f),false,3.2f);
            s.Box(Stone,new(center,9.65f,z),new(32,.27f,3.61f));
            for (int i=-10; i<=10; i++)
                s.Box(Stone,new(center+1.5f*i,10.15f,z),new(.95f,.8f,3));
        }

        void Belfry(Vector3 foot)
        {
            s.Box("Masonry",foot+Vector3.up*7,new(5,14,5),false,3.7f);
            foreach (float h in new[] { 11.6f, 14, 14.35f, 18.4f, 18.8f })
                s.Box(Stone,foot+Vector3.up*h,new(5.52f,.33f,5.52f));
            foreach (int x in new[] { -2,2 })
            foreach (int z in new[] { -2,2 })
                s.Box(Stone,foot+new Vector3(x,16.4f,z),new(.92f,4,.92f));
            s.Box(Wood,foot+Vector3.up*17.96f,new(4, .33f, .4f));
            s.Box("Iron",foot+Vector3.up*17.6f,new(.12f, .74f, .12f));
            Finial(foot+Vector3.up*16.78f, new(1.6f,2.05f,1.6f),"Brass");
            Finial(foot+Vector3.up*16.08f, new(2.1f,.58f,2.1f),"Brass");
            Finial(foot+Vector3.up*15.77f, Vector3.one*.42f,"Iron");
            Finial(foot+Vector3.up*18.92f, new(5.05f,6,5.05f),"GalleryGreen");
            s.Box("Brass",foot+Vector3.up*22.3f,new(.13f,1.4f,.13f));
            Finial(foot+Vector3.up*23, Vector3.one*.49f,"Brass");
        }

        void Finial(Vector3 point, Vector3 size, string finish)
        {
            var part = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            part.transform.SetParent(s.transform,false);
            part.GetComponent<Collider>().enabled = false;
            if (finish == "GalleryGreen")
            {
                var dome = part.GetComponent<MeshFilter>().mesh;
                s.Own(dome);
                var v = dome.vertices;
                for (int i = 0; i < v.Length; i++) v[i].y = Mathf.Max(v[i].y, 0);
                dome.vertices = v;
                dome.RecalculateBounds();
            }
            part.transform.position = point;
            part.transform.localScale = size;
            part.GetComponent<Renderer>().sharedMaterial = s.Finish(finish);
        }

        void Cable(float z)
        {
            Vector3 Point(float x) => new(x-6.5f,5.46f+.011f*x*x,z+x*.18f);
            for (int i=-10;i<=10;i++)
            {
                var a=Point(i-.5f);
                var b=Point(i+.5f);
                s.Box("Iron",(a+b)*.5f,new((a-b).magnitude+.015f,.033f,.033f)).rotation =
                    Quaternion.FromToRotation(Vector3.right,b-a);
            }
            var p=Point(0);
            s.Box("Iron",p-Vector3.up*.11f,new(.05f,.26f,.05f));
            s.Box("Iron",p-Vector3.up*.25f,new(.55f,.09f,.55f));
            Finial(p-Vector3.up*.38f,Vector3.one*.32f,"Ivory");
        }
    }
}
