using System;
using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class NeighborhoodLayout
    {
        private const float Door = 2.6f;
        private static readonly Rect Hall = Rect.MinMaxRect(-4, -3, 4, 3);
        private static readonly Rect Cafe = Rect.MinMaxRect(-3, 7, 3, 12);
        private static readonly Rect Office = Rect.MinMaxRect(8, -2.5f, 14, 2.5f);
        private static readonly Vector3 Spawn = new Vector3(0, 0.03f, -1.6f);
        private static readonly Color Wall = new Color(0.20f, 0.34f, 0.38f);
        private static readonly Color Passage = new Color(0.35f, 0.40f, 0.44f);

        private readonly BlockoutScene world;
        private readonly NeighborhoodScenery scenery;
        private InvestigationPoint cafeOwner;
        private Transform attendant, caretaker;
        private float routineTime;
        private float cafeTime;
        private readonly List<InvestigationPoint> points = new();

        public CharacterController Player { get; }
        public Camera ViewCamera { get; }
        public IReadOnlyList<(string Label, Vector3 Position)> Signs { get; } = new[]
        {
            ("Exhibition Hall", new Vector3(0, 0.3f, -3.35f)),
            ("Café", new Vector3(0, 0.6f, 5)),
            ("Station Office", new Vector3(6, 0.6f, 0))
        };

        public NeighborhoodLayout(Transform root, Material material)
        {
            world = new BlockoutScene(root, material);
            scenery = new NeighborhoodScenery(world, root);
            BuildLocations();
            scenery.Furnish();
            PlaceInteractions();
            Player = world.CreateDetective(Spawn);
            scenery.DressDetective(Player);
            UpdateRoutines(0);
            ViewCamera = BlockoutScene.SetUpView(new Vector3(4, 17, -8), new Vector3(4, 0, 4), 8.9f);
            ViewCamera.backgroundColor = new Color(0.045f, 0.095f, 0.12f);
        }

        public Vector3 CafeOwnerPosition => cafeOwner.Position;

        public void ReturnToExhibit()
        {
            routineTime = 0;
            cafeTime = 0;
            UpdateRoutines(0);
            Player.enabled = false;
            Player.transform.position = Spawn;
            Player.enabled = true;
        }

        public void UpdateRoutines(float delta)
        {
            routineTime += delta;
            if (Nearby() != cafeOwner)
                cafeTime += delta;
            // Rest at both ends of the shift so players can approach either position.
            float progress = Mathf.SmoothStep(0, 1, Mathf.PingPong(cafeTime / 3f, 2) - 0.5f);
            cafeOwner.Actor.position = Vector3.Lerp(new Vector3(0.85f, 0, 7.65f),
                new Vector3(1.2f, 0, 10.35f), progress);
            attendant.localRotation = Quaternion.Euler(0, 15 + Mathf.Sin(routineTime * 1.5f) * 24, 0);
            caretaker.localRotation = Quaternion.Euler(0, -40 + Mathf.Cos(routineTime) * 22, 0);
            scenery.UpdateDrip(routineTime);
        }

        public string Location
        {
            get
            {
                Vector3 position = Player.transform.position;
                var point = new Vector2(position.x, position.z);
                if (Hall.Contains(point))
                    return "Exhibition Hall · Café north · Office east";
                if (Cafe.Contains(point))
                    return "Café · Exhibition Hall south";
                if (Office.Contains(point))
                    return "Station Office · Exhibition Hall west";
                return "Station passage";
            }
        }

        public InvestigationPoint Nearby()
        {
            InvestigationPoint closest = null;
            float best = 1.65f * 1.65f;
            foreach (InvestigationPoint point in points)
            {
                Vector3 offset = point.Position - Player.transform.position;
                offset.y = 0;
                if (offset.sqrMagnitude >= best)
                    continue;
                // Trace below the wall tops from inside the detective's own capsule.
                Vector3 eye = Player.transform.position + Vector3.up * 0.55f;
                if (Physics.Linecast(eye, eye + offset, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore))
                    continue;
                best = offset.sqrMagnitude;
                closest = point;
            }
            return closest;
        }

        private void BuildLocations()
        {
            Room("Exhibition Hall", Hall, new Color(0.40f, 0.47f, 0.47f), Exit.North | Exit.East);
            Room("Café", Cafe, new Color(0.58f, 0.39f, 0.28f), Exit.South);
            Room("Station Office", Office, new Color(0.32f, 0.44f, 0.51f), Exit.West);

            Floor("Café passage", Rect.MinMaxRect(-Door / 2, 3, Door / 2, 7), Passage);
            WallSegment(-Door / 2, 3, -Door / 2, 7);
            WallSegment(Door / 2, 3, Door / 2, 7);
            Floor("Office passage", Rect.MinMaxRect(4, -Door / 2, 8, Door / 2), Passage);
            WallSegment(4, -Door / 2, 8, -Door / 2);
            WallSegment(4, Door / 2, 8, Door / 2);
        }

        private void PlaceInteractions()
        {
            AddPoint("spill", "empty stand", "", new Vector3(2.25f, 0.86f, -1.1f), new Color(1, 0.76f, 0.18f));
            attendant = AddPoint("attendant", "Exhibit attendant", "watch", new Vector3(-2.1f, 0.7f, 1.5f), new Color(0.3f, 0.72f, 0.57f)).Actor;
            cafeOwner = AddPoint("cafe-owner", "Café owner", "sighting", new Vector3(1.2f, 0.7f, 9.2f), new Color(0.77f, 0.48f, 0.24f));
            AddPoint("transfer", "Transfer slip", "", new Vector3(11.1f, 0.86f, -1.2f), new Color(0.9f, 0.88f, 0.59f));
            AddPoint("watch", "Watch in gray tray", "", new Vector3(12.6f, 0.86f, 1.2f), new Color(0.78f, 0.65f, 0.36f));
            caretaker = AddPoint("caretaker", "Station caretaker", "watch", new Vector3(10.2f, 0.7f, 1.3f), new Color(0.86f, 0.49f, 0.24f)).Actor;
        }

        private InvestigationPoint AddPoint(string id, string title, string topic, Vector3 position, Color color)
        {
            Transform actor = topic.Length == 0
                ? scenery.Evidence(id, position, color)
                : scenery.Witness(id, position, color);
            var point = new InvestigationPoint(id, title, topic, actor);
            points.Add(point);
            return point;
        }

        private void Room(string name, Rect bounds, Color color, Exit exits)
        {
            Floor(name, bounds, color);
            Edge(bounds.xMin, bounds.yMax, bounds.xMax, bounds.yMax, (exits & Exit.North) != 0);
            Edge(bounds.xMin, bounds.yMin, bounds.xMax, bounds.yMin, (exits & Exit.South) != 0);
            Edge(bounds.xMax, bounds.yMin, bounds.xMax, bounds.yMax, (exits & Exit.East) != 0);
            Edge(bounds.xMin, bounds.yMin, bounds.xMin, bounds.yMax, (exits & Exit.West) != 0);
        }

        private void Floor(string name, Rect bounds, Color color) =>
            world.Block(name, new Vector3(bounds.center.x, -0.1f, bounds.center.y), new Vector3(bounds.width, 0.2f, bounds.height), color);

        private void Edge(float x1, float z1, float x2, float z2, bool doorway)
        {
            if (!doorway)
            {
                WallSegment(x1, z1, x2, z2);
                return;
            }

            var start = new Vector2(x1, z1);
            var end = new Vector2(x2, z2);
            Vector2 center = (start + end) * 0.5f;
            Vector2 halfDoor = (end - start).normalized * (Door / 2);
            WallSegment(x1, z1, center.x - halfDoor.x, center.y - halfDoor.y);
            WallSegment(center.x + halfDoor.x, center.y + halfDoor.y, x2, z2);
        }

        private void WallSegment(float x1, float z1, float x2, float z2) =>
            world.Block("Boundary", new Vector3((x1 + x2) / 2, 0.48f, (z1 + z2) / 2),
                new Vector3(Mathf.Max(0.18f, x2 - x1), 0.96f, Mathf.Max(0.18f, z2 - z1)), Wall);

        [Flags]
        private enum Exit { North = 1, East = 2, South = 4, West = 8 }
    }

    internal sealed class InvestigationPoint
    {
        public readonly string Id;
        public readonly string Title;
        public readonly string Topic;
        public readonly Transform Actor;
        public Vector3 Position => Actor.position;
        public bool IsWitness => Topic.Length != 0;

        public InvestigationPoint(string id, string title, string topic, Transform actor)
        {
            Id = id;
            Title = title;
            Topic = topic;
            Actor = actor;
        }
    }
}
