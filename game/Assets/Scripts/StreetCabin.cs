using UnityEngine;

namespace DetectiveCity
{
    internal static class StreetCabin
    {
        const string Dark = "Enamel", Metal = "Nickel", Glass = "Windscreen";

        public static void Build(StreetCoachwork body, bool saloon)
        {
            float rear = saloon ? -1.75f : -1.12f;
            float length = .54f - rear;
            float mid = rear + length * .5f;
            body.Panel(Dark, new(0,1.777f,mid), new(1.53f,.15f,length+.13f), .074f);
            body.Panel(Dark, new(0,1.834f,mid), new(1.38f,.098f,length-.09f), .048f);
            body.Panel(Dark, new(0,1.182f,mid), new(1.45f,.09f,length+.06f), .032f);
            body.Panel("Upholstery", new(0,1.26f,-.49f), new(1.25f,.29f,.18f), .084f, -11);
            if (saloon) body.Panel("Upholstery", new(0,1.245f,-1.48f), new(1.24f,.27f,.17f), .08f, -10);
            body.Panel(Dark, new(0,1.464f,rear), new(1.42f,.56f,.093f), .04f);
            body.Panel("Window", new(0,1.45f,rear-.05f), new(.98f,.345f,.028f));
            body.Panel(Glass, new(0,1.459f,.55f), new(1.31f,.50f,.012f),.004f,-12);
            foreach (int sign in new[] { -1,1 })
            {
                body.Panel(Dark,new(.67f*sign,1.46f,.56f),new(.079f,.58f,.105f),.027f,-12);
                body.Panel(Metal,new(.638f*sign,1.46f,.589f),new(.021f,.54f,.025f),.009f,-12);
                body.Panel(Dark,new(.67f*sign,1.46f,rear+.088f),new(.096f,.56f,.26f),.046f);
                body.Panel(Dark,new(.69f*sign,1.46f,.472f),new(.062f,.56f,.12f),.018f,-12);
                body.Panel(Metal,new(.713f*sign,1.217f,mid),new(.027f,.023f,length));
                body.Panel(Dark,new(.69f*sign,1.697f,mid),new(.075f,.075f,length),.029f);

                body.Panel(Glass,new(.674f*sign,1.46f,mid+.061f), new(.018f,.505f,length-.21f));
                body.Panel(Metal,new(.69f*sign,1.455f,.254f),new(.024f,.46f,.025f));
                body.Rod(Metal,new(.68f*sign,1.29f,.52f),new(.831f*sign,1.38f,.62f),.013f);
                body.Rod(Metal,new(.831f*sign,1.38f,.62f),new(.831f*sign,1.38f,.659f),.074f,24);

            }

            body.Panel(Dark, new(0,1.212f,.52f),new(1.41f,.078f,.254f),.03f);
            body.Panel(Dark, new(0,1.697f,.51f),new(1.41f,.079f,.12f),.03f);
            var wheel = new Vector3(.318f,1.32f,.22f);
            body.Ring("Tyre",wheel,new Vector3(0,.5f,-.866f),.18f,.016f,.018f);
            body.Rod(Metal,wheel,wheel+new Vector3(0,-.115f,.22f),.022f);
            body.Rod(Metal,wheel-Vector3.right*.17f,wheel+Vector3.right*.17f,.01f);
        }
    }
}
