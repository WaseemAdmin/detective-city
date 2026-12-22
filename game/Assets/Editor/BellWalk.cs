using System;
using System.IO;
using UnityEditor;
using UnityEditor.Media;
using UnityEngine;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    // Optional visual sample only. Synchronous readback and encoding are outside the smoke route.
    internal static class BellWalk
    {
        const int Width = 1920, Height = 1080, Rate = 30, Frames = 9 * Rate;

        internal static void Record(BellStreet street, string path)
        {
            street.Create();
            street.Walker.AutoDrive = true;
            var camera = street.View;
            var skin = street.Walker.GetComponentInChildren<SkinnedMeshRenderer>();
            var pose = new GameObject("Sampled detective");
            var mesh = new Mesh();
            var target = new RenderTexture(Width, Height, 24);
            var image = new Texture2D(Width, Height, TextureFormat.RGBA32, false);
            var previous = RenderTexture.active;
            bool wasEnabled = skin.enabled;
            try
            {
                // Edit-mode camera renders can share a single engine tick. Refresh skinning per sample.
                pose.transform.SetParent(skin.transform, false);
                pose.AddComponent<MeshFilter>().sharedMesh = mesh;
                pose.AddComponent<MeshRenderer>().sharedMaterials = skin.sharedMaterials;
                skin.enabled = false;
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
                        float t = i / (float)Rate;
                        float look = -4 + 4 * Ease(t, 0, 1) + 64 * (Ease(t, 2.4f, 4.1f) - Ease(t, 4.5f, 5.9f));
                        float speed = Ease(t, .2f, .6f) * (1 - Ease(t, 3.35f, 3.8f) +
                            Ease(t, 4.85f, 5.4f) - Ease(t, 8.5f, 8.95f));
                        float heading = 17 * (1 - Ease(t, 3.8f, 4.8f)) - 9 * Ease(t, 4.8f, 5.6f);
                        float angle = (heading - look) * Mathf.Deg2Rad;
                        var move = new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)) * speed;
                        street.Drive(move, Mathf.DeltaAngle(yaw, look), 1f / Rate);
                        yaw = look;
                        skin.BakeMesh(mesh);
                        Physics.SyncTransforms();
                        camera.Render();
                        RenderTexture.active = target;
                        image.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
                        image.Apply(false);
                        RenderTexture.active = previous;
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
                skin.enabled = wasEnabled;
                camera.targetTexture = null;
                RenderTexture.active = previous;
                target.Release();
                Object.DestroyImmediate(pose);
                Object.DestroyImmediate(mesh);
                Object.DestroyImmediate(target);
                Object.DestroyImmediate(image);
            }
        }

        static float Ease(float t, float a, float b) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, t));
    }
}
