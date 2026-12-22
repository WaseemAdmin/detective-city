using System;
using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    // Render after the player gait and BellStreet's per-frame instancing submissions.
    [DefaultExecutionOrder(1000)]
    internal sealed class BellPerformanceOffscreen : MonoBehaviour
    {
        private Camera view;
        private RenderTexture target, previousTarget;
        private Texture2D fence;
        private bool previouslyEnabled;
        private Action<double> completed;
        private Action<Exception> failed;

        internal void Begin(Camera camera, Action<double> onCompleted, Action<Exception> onFailed)
        {
            target = new RenderTexture(BellPerformance.Width, BellPerformance.Height, 24)
                { name = "Bell benchmark 1080p", useMipMap = false };
            if (!target.Create()) throw new InvalidOperationException("Could not allocate the Bell benchmark render target.");
            fence = new Texture2D(1, 1, TextureFormat.RGB24, false);

            view = camera;
            previousTarget = camera.targetTexture;
            previouslyEnabled = camera.enabled;
            camera.enabled = false;
            camera.targetTexture = target;
            completed = onCompleted;
            failed = onFailed;
        }

        private void LateUpdate()
        {
            if (completed == null) return;
            try
            {
                if (!target.IsCreated())
                    throw new InvalidOperationException("The offscreen Bell render target was lost.");
                view.Render();
                RenderTexture previous = RenderTexture.active;
                try
                {
                    // ReadPixels synchronizes with rendering. A single pixel keeps the transfer small.
                    RenderTexture.active = target;
                    fence.ReadPixels(new Rect(target.width / 2, target.height / 2, 1, 1), 0, 0, false);
                }
                finally
                {
                    RenderTexture.active = previous;
                }
                completed(Time.realtimeSinceStartupAsDouble);
            }
            catch (Exception error)
            {
                enabled = false;
                failed(error);
            }
        }

        internal void SaveSpawn(string path)
        {
            RenderTexture previous = RenderTexture.active;
            var image = new Texture2D(target.width, target.height, TextureFormat.RGB24, false);
            try
            {
                RenderTexture.active = target;
                image.ReadPixels(new Rect(0, 0, target.width, target.height), 0, 0, false);
                byte[] png = image.EncodeToPNG();
                if (png == null || png.Length == 0) throw new IOException("Could not encode the offscreen spawn image.");
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                using var file = new FileStream(path, FileMode.CreateNew, FileAccess.Write);
                file.Write(png, 0, png.Length);
            }
            finally
            {
                RenderTexture.active = previous;
                Destroy(image);
            }
        }

        private void OnDestroy()
        {
            if (view)
            {
                view.targetTexture = previousTarget;
                view.enabled = previouslyEnabled;
            }
            if (target)
            {
                target.Release();
                Destroy(target);
            }
            if (fence) Destroy(fence);
        }
    }
}
