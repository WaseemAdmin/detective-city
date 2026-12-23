using UnityEngine;
using static DetectiveCity.BellTailorCloth;

namespace DetectiveCity
{
    // At the open downhill corner the seller offers a russet for inspection.
    // The customer turns it in the light and hands it back for another look.
    internal sealed class BellResidentsMarket
    {
        readonly BellResidentsActor seller, customer;
        readonly Transform apple;
        readonly Vector3 counter = new(-3.81f,1.28f,6.53f);
        readonly Vector3 sellerMark = BellResidents.Place(-4.36f,6.82f);
        readonly Vector3 customerMark = BellResidents.Place(-3.37f,6.04f);

        internal BellResidentsMarket(BellStreet street, BellTailor wardrobe)
        {
            seller = new BellResidentsActor(street,wardrobe,BellOutfit.Seller,1.01f);
            customer = new BellResidentsActor(street,wardrobe,BellOutfit.Customer,.968f,true);
            var fruit = new GameObject("Russet apple");
            apple = fruit.transform;
            apple.SetParent(street.transform,false);
            var mesh = Russet();
            street.Own(mesh);
            fruit.AddComponent<MeshFilter>().sharedMesh = mesh;
            fruit.AddComponent<MeshRenderer>().sharedMaterial = wardrobe.Fabric;
        }

        static float Ease(float t,float a,float b) => Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,t));

        internal void Serve(float clock)
        {
            float t = Mathf.Repeat(clock,12);
            float offer = Ease(t,.55f,2.05f)-Ease(t,2.98f,4.21f);
            float giveBack = Ease(t,6.15f,7.52f)-Ease(t,8.43f,9.58f);
            float reach = offer+giveBack;
            float hold = Ease(t,2.32f,2.79f)-Ease(t,7.73f,8.18f);
            float study = Ease(t,3,4.5f)-Ease(t,5.5f,6.53f);
            float check = Ease(t,9.75f,10.65f)-Ease(t,11,12);
            float acknowledge = Ease(t,3.34f,3.62f) - Ease(t,3.62f,4.02f);
            seller.Pose(sellerMark,94-4*study,0,clock*2.1f,0,5+reach*11+2*acknowledge);
            customer.Pose(customerMark,-12,0,clock*2.6f,0,3+reach*12);
            var stock = new Vector3(-4.056f,1.226f+.13f*check,6.78f+.13f*check);
            var inspect = new Vector3(-3.65f,1.235f+.202f*study,6.24f+.085f*study);
            seller.Reach(Vector3.Lerp(stock,counter-Vector3.right*.044f,reach),1);
            float ready = Ease(t,.15f,1.17f)-Ease(t,9.14f,10.42f);
            customer.Reach(Vector3.Lerp(inspect,counter+Vector3.right*.044f,reach),ready);
            seller.CupPalm(.80f);
            customer.CupPalm(.88f*ready);
            Vector3 from = seller.Palm + new Vector3(.023f,.041f,0);
            Vector3 to = customer.Palm + new Vector3(-.023f,.039f,0);
            apple.position = Vector3.Lerp(from,to,hold);
            apple.rotation = Quaternion.Euler(12*check,study*116,study*31-12*offer);
            // The giver checks the other person's face as the receiver takes the fruit.
            float offered = Ease(t,1.55f,2.22f)-Ease(t,2.94f,3.75f);
            float returned = Ease(t,6.99f,7.65f)-Ease(t,8.43f,9.31f);
            seller.LookAt(Vector3.Lerp(customer.EyeLevel,apple.position,
                Mathf.Max(reach*(1-offered),check))-Vector3.up*(.14f*acknowledge),.84f);
            customer.LookAt(Vector3.Lerp(seller.EyeLevel,apple.position,
                Mathf.Max(study,reach*(1-returned))),.86f);
        }

        static Mesh Russet()
        {
            var mesh = new BellTailorCloth();
            void Turn(float height, float radius, float v)
            {
                mesh.Row(Fruit,24,v,t => {
                    float a = t*2*Mathf.PI;
                    float r = radius*(1+.045f*Mathf.Cos(5*a));
                    return new Vector3(r*Mathf.Sin(a),height,r*Mathf.Cos(a));
                },_ => default);
            }
            Turn(-.03f,.001f,0);
            Turn(-.035f,.019f,.13f);
            Turn(-.016f,.036f,.28f);
            Turn(.012f,.041f,.55f);
            Turn(.032f,.032f,.74f);
            Turn(.038f,.017f,.87f);
            Turn(.027f,.001f,1);
            mesh.Cord(Boot,default,Vector3.forward,new[] { Vector3.up*.024f,new Vector3(.005f,.055f,0) },
                new[] {.003f,.0017f},5);
            Vector3 a = new(.003f,.043f,0), b = new(.023f,.050f,0);
            Vector3 tip = new(.047f,.044f,.004f);
            foreach (int side in new[]{-1,1})
                mesh.Flap(Moss,default,default,a,b,new(.018f,.045f,side*.010f),tip);
            return mesh.FinishProp("Market fruit");
        }
    }
}
