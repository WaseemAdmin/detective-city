using System;
using System.IO;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.Media;
using UnityEngine;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    // Optional visual sample only. Synchronous readback and encoding are outside the smoke route.
    internal static class BellWalk
    {
        const int Width = 1920, Height = 1080, Rate = 30;
        const int Delivery = 13 * Rate / 2, Frames = Delivery + 9 * Rate;

        internal static void Record(BellStreet street, string path)
        {
            street.Create();
            street.Walker.AutoDrive = true;
            var camera = street.View;
            bool cast = Array.IndexOf(Environment.GetCommandLineArgs(), "-bellCast") >= 0;
            float defaultFov = camera.fieldOfView;
            var horse = BellCarriage.HorseRenderer(street);
            var anchor = horse.transform;
            var centre = anchor.InverseTransformPoint(horse.bounds.center);
            using var poses = new Poses(street);
            var target = new RenderTexture(Width, Height, 24);
            var image = new Texture2D(Width, Height, TextureFormat.RGBA32, false);
            var previous = RenderTexture.active;
            try
            {
                camera.targetTexture = target;
                camera.aspect = (float)Width / Height;
                var track = new VideoTrackAttributes
                {
                    width = Width, height = Height, frameRate = new MediaRational(Rate),
                    includeAlpha = false, bitRateMode = VideoBitrateMode.High
                };
                using (var encoder = new MediaEncoder(path, track))
                {
                    float yaw = camera.transform.eulerAngles.y;
                    for (int i = 0; i < Frames; i++)
                    {
                        float t = (i - Delivery) / (float)Rate;
                        float look = -4 + 4 * Ease(t, 0, 1) + 64 * (Ease(t, 2.4f, 4.1f) - Ease(t, 4.5f, 5.9f));
                        bool jog = t >= 5.9f && t < 7.9f;
                        float speed = Ease(t, .2f, .6f) * (1 - Ease(t, 3.35f, 3.8f));
                        // Symmetric ramps cover 1.705 s at full jog speed, or 6.48 m.
                        if (jog) speed = Ease(t, 5.9f, 6.195f) - Ease(t, 7.605f, 7.9f);
                        float heading = 17 * (1 - Ease(t, 3.8f, 4.8f)) - 9 * Ease(t, 4.8f, 5.6f);
                        float angle = (heading - look) * Mathf.Deg2Rad;
                        var move = new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)) * speed;
                        street.Drive(move, Mathf.DeltaAngle(yaw, look), 1f / Rate, jog);
                        yaw = look;
                        if (i < Delivery)
                        {
                            // The source skin is disabled for recording. Track its moving parent.
                            var focus = anchor.TransformPoint(centre);
                            focus.y = 1.06f;
                            camera.transform.position = focus + new Vector3(4.88f,.58f,.64f);
                            camera.transform.LookAt(focus + Vector3.forward*1.1f);
                        }
                        else if (i == Delivery && !BellCarriage.IsSettled(street))
                            throw new InvalidOperationException("Delivery still moving at start of walk.");
                        if (cast) CastCamera(camera, street.Walker.transform, i, defaultFov);
                        poses.Refresh();
                        camera.Render();
                        RenderTexture.active = target;
                        image.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
                        image.Apply(false);
                        RenderTexture.active = previous;
                        if (cast && (i == 19 || i == 32 || i == 75 || i == 122 || i == 154 || i == 241 || i == 397))
                        {
                            string file = Path.Combine(Path.GetDirectoryName(path), $"Cast{i}.png");
                            File.WriteAllBytes(file, image.EncodeToPNG());
                            Debug.Log($"BELL cast {i} camera={camera.transform.position:F3} angles={camera.transform.eulerAngles:F2} FOV={camera.fieldOfView}");
                        }
                        if (!encoder.AddFrame(image))
                            throw new IOException($"BellWalk encoder rejected frame {i}.");
                    }
                }
                long bytes = new FileInfo(path).Length;
                if (bytes == 0 || street.Walker.transform.position.z < 7)
                    throw new InvalidOperationException("Empty clip or incomplete uphill walk.");
                Debug.Log($"BELL walk complete: {path} {Width}x{Height} {Frames} frames at {Rate} fps, " +
                    $"{bytes} bytes. Scripted Editor sample, no runtime timing.");
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = previous;
                target.Release();
                Object.DestroyImmediate(target);
                Object.DestroyImmediate(image);
            }
        }

        // Several hundred edit-mode frames can share one engine tick. Bake each active skin per sample.
        // Fixed world cameras for the close-ups, then track the controller rather than animated bones.
        static void CastCamera(Camera view, Transform walker, int frame, float defaultFov)
        {
            Vector3 eye, focus;
            if (frame < 60)
            {
                eye = new(.709f,1.684f,-1.733f);
                focus = new(.329f,1.595f,-2.853f);
                view.fieldOfView = 23;
            }
            else if (frame < 141)
            {
                eye = new(-1.44f,1.72f,7.69f);
                focus = new(-3.81f,1.56f,6.53f);
                view.fieldOfView = 28;
            }
            else if (frame < Delivery + 74)
            {
                eye = walker.position + new Vector3(1.54f,1.20f,2.73f);
                focus = walker.position + Vector3.up * .94f;
                view.fieldOfView = 38;
            }
            else
            {
                view.fieldOfView = defaultFov;
                return;
            }
            view.transform.position = eye;
            view.transform.LookAt(focus);
        }

        internal sealed class Poses : IDisposable
        {
            readonly List<(SkinnedMeshRenderer source, MeshRenderer copy, Mesh mesh)> skins = new();

            public Poses(BellStreet street)
            {
                foreach (var skin in street.GetComponentsInChildren<SkinnedMeshRenderer>())
                {
                    if (!skin.enabled || !skin.sharedMesh) continue;
                    var pose = new GameObject("Editor sample") { layer = skin.gameObject.layer };
                    pose.transform.SetParent(skin.transform, false);
                    var mesh = new Mesh { indexFormat = skin.sharedMesh.indexFormat };
                    pose.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var copy = pose.AddComponent<MeshRenderer>();
                    copy.sharedMaterials = skin.sharedMaterials;
                    copy.shadowCastingMode = skin.shadowCastingMode;
                    copy.receiveShadows = skin.receiveShadows;
                    skins.Add((skin, copy, mesh));
                    skin.enabled = false;
                }
            }

            public void Refresh()
            {
                foreach (var item in skins)
                {
                    item.source.BakeMesh(item.mesh);
                    // A newly created mesh has empty bounds at the actor's feet. In a
                    // close-up the feet can be outside the frustum while the face fills it.
                    item.mesh.RecalculateBounds();
                    item.copy.localBounds = item.mesh.bounds;
                }
                Physics.SyncTransforms();
            }

            public void Dispose()
            {
                foreach (var item in skins)
                {
                    item.source.enabled = true;
                    Object.DestroyImmediate(item.copy.gameObject);
                    Object.DestroyImmediate(item.mesh);
                }
            }
        }

        static float Ease(float t, float a, float b) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, t));
    }
}
