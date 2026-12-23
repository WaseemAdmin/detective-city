using UnityEngine;

namespace DetectiveCity
{
    // One clock for the player, edit-mode stills and recorded motion.
    public sealed class BellResidents : MonoBehaviour
    {
        BellResidentsActor constable, bookseller, clerk, courier;
        BellResidentsMarket market;
        Transform letter, cloth;
        float time;

        public static void Build(BellStreet street)
        {
            if (street.TryGetComponent<BellResidents>(out _)) return;
            var crowd = street.gameObject.AddComponent<BellResidents>();
            var tailor = street.GetComponent<BellTailor>();
            crowd.constable = new BellResidentsActor(street, tailor, BellOutfit.Constable, 1.035f);
            crowd.bookseller = new BellResidentsActor(street, tailor, BellOutfit.Bookseller, .94f);
            crowd.clerk = new BellResidentsActor(street, tailor, BellOutfit.Clerk, .985f);
            crowd.courier = new BellResidentsActor(street, tailor, BellOutfit.Courier, .955f, true);
            crowd.market = new BellResidentsMarket(street, tailor);
            var paper = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "Unbleached linen" };
            street.Own(paper);
            paper.SetColor("_BaseColor", new Color32(205,185,146,255));
            paper.SetFloat("_Smoothness", .09f);
            crowd.letter = crowd.Prop("Folded letter", paper, new(.166f, .094f, .009f));
            crowd.cloth = crowd.Prop("Bookseller's cloth", paper, new(.025f, .137f, .105f));
            crowd.Advance(0);
        }

        Transform Prop(string label, Material material, Vector3 size)
        {
            var item = GameObject.CreatePrimitive(PrimitiveType.Cube);
            item.name = label;
            item.GetComponent<Collider>().enabled = false;
            item.GetComponent<MeshRenderer>().sharedMaterial = material;
            item.transform.SetParent(transform, false);
            item.transform.localScale = size;
            return item.transform;
        }

        public static void Sample(BellStreet street, float dt)
        {
            if (street.TryGetComponent<BellResidents>(out var crowd))
                crowd.Advance(Mathf.Max(dt, 0));
        }

        internal static float Paving(float z) => .12f + BellStreet.Height(z);
        internal static Vector3 Place(float x, float z) => new(x+BellStreet.Offset(z), Paving(z), z);
        static float Ease(float t, float start, float end) =>
            Mathf.SmoothStep(0, 1, Mathf.InverseLerp(start, end, t));

        void Advance(float dt)
        {
            time = Mathf.Repeat(time + dt, 36);
            float watch = Mathf.Repeat(time, 12);
            float turn = Ease(watch, 2, 3.4f) - Ease(watch, 5.4f, 6.5f);
            constable.Pose(Place(4.03f, 2.98f), -118 - 16*turn, 0, time*2.1f,
                14*Mathf.Sin(1.3f*time) - 30*turn, 1.4f*turn);
            constable.Reach(new Vector3(3.92f, 1.25f, 2.76f), .37f + .4f*turn);
            TendWindow();
            Exchange(dt);
            market.Serve(time);
        }

        void TendWindow()
        {
            float t = Mathf.Repeat(time, 9);
            float work = 1 - Ease(t, 4.5f, 5.6f) + Ease(t, 7.6f, 8.8f);
            bookseller.Pose(Place(-4.015f, -.22f), -90 + 54*(1-work), 0,
                2.6f*time, 12*Mathf.Sin(2.3f*t)*work + 38*(1-work), work*6);
            // The wiping arc stays inside the pane between the two glazing bars.
            var target = new Vector3(-4.496f, 1.435f + .127f*Mathf.Sin(4*t),
                -.025f + .106f*Mathf.Cos(2*t));
            bookseller.Reach(target, work);
            cloth.SetPositionAndRotation(bookseller.Palm - Vector3.right*.017f,
                Quaternion.Euler(13*Mathf.Sin(4*t), 0, 0));
        }

        void Exchange(float dt)
        {
            // The neighbours compare a letter, walk back to their posts, then
            // reverse the handoff on the next meeting. No teleport between loops.
            float t = Mathf.Repeat(time, 18);
            float approach = Ease(t, .3f, 4.55f) - Ease(t, 10, 14.25f);
            float turn = Ease(t, 8.7f, 10) - Ease(t, 15.5f, 17);
            float reach = Ease(t, 4.8f, 5.9f) - Ease(t, 6.8f, 7.85f);
            float nod = Mathf.Sin(5*t) * reach;
            float a = Mathf.Lerp(7.42f,10.63f,approach);
            float b = Mathf.Lerp(14.58f,11.37f,approach);
            float Facing(float z) => Mathf.Atan2(BellStreet.Offset(z+.1f)-BellStreet.Offset(z-.1f),.2f)*Mathf.Rad2Deg;
            clerk.Pose(Place(3.91f, a), Facing(a)+180*turn,
                dt, 2.3f*time, 4*nod, reach*5);
            courier.Pose(Place(3.91f, b), Facing(b)+180+180*turn,
                dt, 2.45f*time, -6*nod, reach*3);
            var meeting = Place(4.06f, 11) + Vector3.up*1.18f;
            clerk.Reach(meeting - Vector3.forward*.039f, reach);
            courier.Reach(meeting + Vector3.forward*.039f, reach);
            float pass = Ease(t, 6.05f, 6.6f);
            if (time >= 18) pass = 1-pass;
            var position = Vector3.Lerp(clerk.Palm, courier.Palm, pass);
            var grip = Quaternion.Slerp(clerk.Grip, courier.Grip, pass);
            letter.SetPositionAndRotation(position, Quaternion.Slerp(grip, Quaternion.Euler(74,0,0), reach));
        }
    }
}
