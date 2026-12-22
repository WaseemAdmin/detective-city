using UnityEngine;

namespace DetectiveCity
{
    // All decorative pieces are non-blocking. The layout owns the walkable boundaries.
    internal sealed class NeighborhoodScenery
    {
        private static readonly Color Wood = new Color(0.38f, 0.21f, 0.14f);
        private static readonly Color Ink = new Color(0.09f, 0.19f, 0.21f);
        private static readonly Color Cream = new Color(0.96f, 0.87f, 0.67f);
        private static readonly Color Brass = new Color(0.97f, 0.63f, 0.20f);
        private static readonly Color Glass = new Color(0.62f, 0.84f, 0.87f);
        private readonly BlockoutScene world;
        private readonly Transform sceneRoot;
        private Transform drop;

        public NeighborhoodScenery(BlockoutScene world, Transform sceneRoot)
        {
            this.world = world;
            this.sceneRoot = sceneRoot;
        }

        private Transform Piece(string name, Vector3 at, Vector3 size, Color tint, Transform parent = null)
        {
            GameObject part = world.Block(name, at, size, tint);
            part.GetComponent<BoxCollider>().enabled = false;
            if (parent != null)
            {
                part.transform.SetParent(parent, false);
                part.transform.localPosition = at;
            }
            return part.transform;
        }

        public void Furnish()
        {
            // Brass inlays lead north and east without closing off the two routes.
            foreach (float side in new[] { -1f, 1f })
            {
                Piece("North inlay", new Vector3(side, 0.01f, 5), new Vector3(0.07f, 0.02f, 4), Brass);
                Piece("East inlay", new Vector3(6, 0.01f, side), new Vector3(4, 0.02f, 0.07f), Brass);
            }
            Piece("Gallery runner", new Vector3(0, 0.01f, 0), new Vector3(1.9f, 0.02f, 5.9f), new Color(0.43f, 0.18f, 0.16f));
            Piece("Transport box", new Vector3(-3.16f, 0.36f, -1.95f), new Vector3(1, 0.72f, 0.75f), new Color(0.12f, 0.43f, 0.27f));
            Piece("Box handle", new Vector3(-3.16f, 0.8f, -1.95f), new Vector3(0.44f, 0.15f, 0.13f), Ink);
            FurnishCafe();
            FurnishOffice();
        }

        private void FurnishCafe()
        {
            for (int i = -3; i <= 3; i++)
            {
                Transform stripe = Piece("Canvas awning", new Vector3(i * 0.4f, 2.5f, 6.55f),
                    new Vector3(0.4f, 0.065f, 0.9f), i % 2 == 0 ? Cream : new Color(0.69f, 0.22f, 0.14f));
                stripe.localRotation = Quaternion.Euler(-12, 0, 0);
            }
            Piece("Coffee counter", new Vector3(0, 0.5f, 11.4f), new Vector3(4.8f, 1, 0.75f), Wood);
            Piece("Countertop", new Vector3(0, 1.05f, 11.4f), new Vector3(4.9f, 0.12f, 0.82f), Cream);
            for (int i = 0; i < 4; i++)
                Piece("Cup", new Vector3(-1.8f + i * 0.35f, 1.22f, 11.4f), new Vector3(0.21f, 0.24f, 0.21f), Ink);
            Piece("Table", new Vector3(-1.9f, 0.7f, 9), new Vector3(1.25f, 0.16f, 1.1f), Wood);
            Piece("Table cloth", new Vector3(-1.9f, 0.8f, 9), new Vector3(0.56f, 0.05f, 1.13f), Cream);
            foreach (float z in new[] { 8.1f, 9.9f })
                Piece("Stool", new Vector3(-1.9f, 0.25f, z), new Vector3(0.52f, 0.5f, 0.5f), Ink);
        }

        private void FurnishOffice()
        {
            Piece("Office door", new Vector3(8.62f, 1, 1.88f), new Vector3(1.05f, 2, 0.1f), Ink);
            Piece("Frosted glass", new Vector3(8.62f, 1.36f, 1.81f), new Vector3(0.83f, 1, 0.04f), Glass);
            Piece("Nameplate", new Vector3(8.62f, 1.34f, 1.77f), new Vector3(0.7f, 0.18f, 0.05f), Brass);
            for (int i = 0; i < 3; i++)
            {
                float y = 0.26f + 0.53f * i;
                Piece("Archive", new Vector3(13.45f, y, -1.6f), new Vector3(0.75f, 0.5f, 1.15f), Ink);
                Piece("Handle", new Vector3(13.45f, y, -2.19f), new Vector3(0.35f, 0.12f, 0.05f), Brass);
            }
        }

        public Transform Evidence(string id, Vector3 at, Color color)
        {
            Piece("Display", new Vector3(at.x, 0.39f, at.z), new Vector3(1.48f, 0.78f, 1.02f), Wood);
            Transform surface = Piece("Inlay", at - Vector3.up * 0.055f, new Vector3(1.43f, 0.05f, 0.98f), Ink);
            if (id == "spill")
            {
                Piece("Empty cushion", at + Vector3.left * 0.26f, new Vector3(0.55f, 0.13f, 0.42f), Cream);
                Piece("Spill 07", at + Vector3.right * 0.43f, new Vector3(0.36f, 0.1f, 0.58f), color);
                drop = Piece("Drip", at, new Vector3(0.09f, 0.17f, 0.09f), Glass);
            }
            else if (id == "watch")
            {
                Piece("Gray tray", at, new Vector3(1.18f, 0.12f, 0.8f), Color.gray);
                Piece("Pocket watch", at + Vector3.up * 0.13f, new Vector3(0.45f, 0.12f, 0.45f), Brass);
                Piece("Crown", at + new Vector3(0, 0.13f, 0.27f), new Vector3(0.16f, 0.12f, 0.1f), Cream);
            }
            else
            {
                Piece("Transfer slip", at, new Vector3(0.64f, 0.07f, 0.8f), color);
                Piece("Signature", at + new Vector3(0, 0.04f, -0.2f), new Vector3(0.4f, 0.02f, 0.05f), Ink);
            }
            Piece("Evidence marker", at + Vector3.forward * 0.48f, new Vector3(1.4f, 0.08f, 0.06f), Brass);
            return surface;
        }

        public void UpdateDrip(float time) =>
            drop.position = new Vector3(2.05f, 2.4f - Mathf.Repeat(time * 1.6f, 1.4f), -1.1f);

        public Transform Witness(string id, Vector3 at, Color coat)
        {
            Transform actor = new GameObject(id).transform;
            actor.SetParent(sceneRoot);
            actor.position = new Vector3(at.x, 0, at.z);
            Outfit(actor, coat, id == "cafe-owner" ? Cream : Ink);
            return actor;
        }

        public void DressDetective(CharacterController player)
        {
            player.transform.GetChild(0).gameObject.SetActive(false);
            Outfit(player.transform, new Color(0.12f, 0.69f, 0.83f), Ink);
            Piece("Hat brim", new Vector3(0, 1.36f, 0), new Vector3(0.84f, 0.08f, 0.74f), Ink, player.transform);
            Piece("Hat band", new Vector3(0, 1.45f, 0), new Vector3(0.52f, 0.08f, 0.5f), Brass, player.transform);
        }

        private void Outfit(Transform root, Color coat, Color hat)
        {
            Piece("Boots", new Vector3(0, 0.19f, 0), new Vector3(0.43f, 0.38f, 0.32f), Ink, root);
            Piece("Coat", new Vector3(0, 0.64f, 0), new Vector3(0.64f, 0.72f, 0.46f), coat, root);
            Piece("Face", new Vector3(0, 1.17f, 0), new Vector3(0.47f, 0.42f, 0.43f), new Color(0.83f, 0.54f, 0.34f), root);
            Piece("Cap", new Vector3(0, 1.43f, 0), new Vector3(0.54f, 0.17f, 0.49f), hat, root);
            Piece("Badge", new Vector3(0.16f, 0.82f, -0.24f), new Vector3(0.12f, 0.13f, 0.04f), Brass, root);
        }
    }
}
