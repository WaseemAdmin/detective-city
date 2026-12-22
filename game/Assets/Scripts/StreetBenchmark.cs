using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    // Offscreen Windows player test. Use a synchronous one-pixel read to include the
    // cost of completing each GPU frame even when Windows hides the player window.
    [DefaultExecutionOrder(1000)]
    public sealed class StreetBenchmark : MonoBehaviour
    {
        StreetScene stage;
        RenderTexture target;
        Texture2D fence;
        readonly List<double> samples = new(4000);
        double last;
        int ticks;
        float elapsed, cafeTime;
        string output;
        bool measured;
        byte[] arrival;
        StreetGait gait;
        float front, back, restingSeparation;
        bool capturedStride;

        public static void Attach(StreetScene scene)
        {
            if (!Application.isEditor && Array.Exists(Environment.GetCommandLineArgs(), a => a == "-street-test"))
                scene.gameObject.AddComponent<StreetBenchmark>().stage = scene;
        }

        void Start()
        {
            output = Path.GetFullPath(Path.Combine(Application.dataPath, "../Measurements"));
            Directory.CreateDirectory(output);
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            Application.runInBackground = true;
            stage.Walker.AutoDrive = true;
            gait = stage.Walker.GetComponent<StreetGait>();
            int width = Array.Exists(Environment.GetCommandLineArgs(), a => a == "-full-hd") ? 1920 : 1280;
            target = new RenderTexture(width, width * 9 / 16, 24);
            stage.View.enabled = false;
            stage.View.targetTexture = target;
            fence = new Texture2D(1, 1, TextureFormat.RGB24, false);
            Debug.Log($"STREET device={SystemInfo.graphicsDeviceName} VRAM={SystemInfo.graphicsMemorySize} MB " +
                $"target={target.width}x{target.height} API={SystemInfo.graphicsDeviceType}");
        }

        void Update()
        {
            if (ticks < 90) return;
            float dt = Mathf.Min(.08f, Time.unscaledDeltaTime);
            if (measured)
            {
                stage.Walker.Step(Vector2.up, 0, 0, false, dt);
                cafeTime += dt;
                return;
            }

            float step = Mathf.Min(dt, Mathf.Max(0, 5.55f - elapsed));
            float turn = Mathf.Clamp(elapsed + dt - 5.55f, 0, 2) - Mathf.Clamp(elapsed - 5.55f, 0, 2);
            stage.Walker.Step(step > 0 ? Vector2.up * (step / dt) : Vector2.zero,
                turn * 45, 0, false, dt);
            elapsed += dt;
        }

        void LateUpdate()
        {
            stage.View.Render();
            var prior = RenderTexture.active;
            RenderTexture.active = target;
            fence.ReadPixels(new Rect(0, 0, 1, 1), 0, 0, false);
            RenderTexture.active = prior;
            ticks++;
            if (ticks == 60)
            {
                Vector2 stance = gait.Stance();
                Debug.Log($"STREET stance ankles={stance.x:F3} wrists={stance.y:F3}");
                if (stance.x < .15f || stance.x > .26f || stance.y < .4f || stance.y > .56f)
                {
                    Debug.LogError("STREET unexpected detective stance");
                    Quit(false);
                    return;
                }
                restingSeparation = gait.FootSeparation();
                arrival = Capture("Arrival");
                stage.Walker.Step(Vector2.zero, 6, 0, false, 0);
            }
            if (ticks < 90) return;
            if (measured)
            {
                if (!capturedStride && cafeTime > .5f && Mathf.Abs(gait.FootSeparation()) > .46f)
                {
                    Capture("Walking");
                    capturedStride = true;
                }
                if (cafeTime >= 3.1f)
                {
                    var position = stage.Walker.transform.position;
                    Debug.Log("STREET cafe entry " + position);
                    Quit(capturedStride && position.x > 5 && position.y > -.1f && position.y < .2f);
                }
                return;
            }
            if (elapsed < 5.55f)
            {
                front = Mathf.Max(front, gait.FootSeparation());
                back = Mathf.Min(back, gait.FootSeparation());
            }
            double now = Time.realtimeSinceStartupAsDouble;
            if (ticks > 90) samples.Add((now - last) * 1000);
            last = now;
            if (elapsed >= 8.25f) Finish();
        }

        byte[] Capture(string label)
        {
            var original = RenderTexture.active;
            RenderTexture.active = target;
            var image = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0);
            image.Apply();
            byte[] png = image.EncodeToPNG();
            File.WriteAllBytes(Path.Combine(output, label + target.width + ".png"), png);
            Destroy(image);
            RenderTexture.active = original;
            return png;
        }

        void Finish()
        {
            measured = true;
            byte[] turn = Capture("Turn");
            var position = stage.Walker.transform.position;
            Debug.Log($"STREET ankles at rest {restingSeparation:F3}, stride {back:F3} to {front:F3}, stopped {gait.FootSeparation():F3}");
            if (front < .4f || back > -.4f || Mathf.Abs(restingSeparation) > .18f || Mathf.Abs(gait.FootSeparation()) > .18f)
            {
                Debug.LogError("STREET missing alternating footsteps or failed rest pose");
                Quit(false);
                return;
            }
            if (arrival.Length < 50000 || turn.Length < 50000 || Math.Abs(position.z - 1) > .3f ||
                ((ReadOnlySpan<byte>)arrival).SequenceEqual(turn))
            {
                Debug.LogError("STREET invalid frame captures or route " + position);
                Quit(false);
                return;
            }
            double total = 0;
            foreach (double ms in samples) total += ms;
            samples.Sort();
            int count = samples.Count;
            Debug.Log(FormattableString.Invariant($"STREET frames={count} meanFPS={1000 * count / total:F2} meanMS={total / count:F2} p95MS={samples[(int)(count * .95)]:F2} p99MS={samples[(int)(count * .99)]:F2} end={position}"));
        }

        void Quit(bool ok)
        {
            enabled = false;
            Application.Quit(ok ? 0 : 1);
        }
    }
}
