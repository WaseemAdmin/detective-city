using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    // Staged only in the disposable Windows project. No connection, sign-in or project source required.
    public sealed class ClockMatchPlayer : MonoBehaviour
    {
        [Serializable] public class Frame
        {
            public string name;
            public Vector3 position, forward;
            public float vertical;
        }
        [Serializable] public class Sequence { public Frame[] shots; }
        public string sequence;

        IEnumerator Start()
        {
            var camera = GetComponent<Camera>();
            var shots = JsonUtility.FromJson<Sequence>(sequence).shots;
            var dir = Path.GetFullPath(Path.Combine(Application.dataPath, "../Captures",
                DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fff")));
            Directory.CreateDirectory(dir);
            string info = $"Unity {Application.unityVersion} / {SystemInfo.graphicsDeviceName} / " +
                $"{SystemInfo.graphicsDeviceType} / {QualitySettings.names[QualitySettings.GetQualityLevel()]}";
            File.WriteAllText(Path.Combine(dir, "Device.txt"), info);
            Debug.Log(info);
            camera.aspect = 16f/9;
            var target = new RenderTexture(1920,1080,24);
            var png = new Texture2D(1920,1080,TextureFormat.RGB24,false);
            foreach (var shot in shots)
            {
                camera.transform.SetPositionAndRotation(shot.position, Quaternion.LookRotation(shot.forward));
                camera.fieldOfView = shot.vertical;
                for (int i=0; i<12; i++) yield return null;
                var previous = RenderTexture.active;
                camera.targetTexture = target;
                camera.Render();
                RenderTexture.active = target;
                png.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
                camera.targetTexture = null;
                RenderTexture.active = previous;
                var bytes = png.EncodeToPNG();
                if (bytes.Length < 50000) { Debug.LogError("Sparse capture " + shot.name); Application.Quit(1); yield break; }
                File.WriteAllBytes(Path.Combine(dir, "Unity" + shot.name + ".png"), bytes);
            }
            target.Release();
            Destroy(target);
            Destroy(png);
            Debug.Log("MATCH player completed " + dir);
            Application.Quit();
        }
    }
}
